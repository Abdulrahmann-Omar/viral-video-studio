"""Record a web app's whole walkthrough as lossless raw footage, scripted with Playwright, with a click log.

    python scripts/director.py --url file:///C:/path/app.html --flow flow.json --take 1 --name full-demo
    python scripts/director.py --url http://localhost:3000 --flow flow.json --take 2 --browser chrome --format jpeg

Writes (never overwrites: it refuses if the take exists):
    raw-footage/<date>_<name>_take<N>.mkv          lossless H.264 4:4:4, 60 fps constant frame rate
    raw-footage/<date>_<name>_take<N>_clicks.json  every click (t, x, y in video pixels) + every action

How it records: a headless browser lays the page out at CSS_W x CSS_H CSS px at DPR, which is exactly the screen's native
pixel size (for a 1920x1200 laptop at 125 % scaling: 1536x960 at 1.25). The DevTools screencast pushes a lossless PNG of
every new frame with its timestamp; frames are placed on a 60 fps grid by timestamp and piped into ffmpeg. The mouse is
real (Playwright input events), so hovers, presses and drags behave as for a person; scripts/cursor.js draws it on the page
(the cursor is a character: keep it in the edit and enlarge it 1.5-2x on zoom-ins).
Why not Playwright's own recorder (VP9, 25 fps) or OBS (ties up the machine)? See references/recording.md.

flow.json is a list of steps; selectors are Playwright selectors:
    {"do": "section", "name": "1 Prompt"}                       chapter marker (shows in the click log)
    {"do": "pause", "s": 1.2}
    {"do": "hover", "sel": "#card", "label": "Card", "hold": 0.5}
    {"do": "click", "sel": "#go", "label": "Continue", "hold": 0.6}   one click, once: never click the same control twice in a row
    {"do": "type", "text": "...", "label": "Prompt", "cps": 17}       human rhythm (jittered 0.6-1.5x), small pauses on gaps
    {"do": "key", "key": "Enter", "label": "Send"}
    {"do": "wheel", "dy": -60, "ticks": 7, "label": "Zoom in"}
    {"do": "drag", "sel": ".node", "dx": -30, "dy": -40, "label": "Drag the node"}
    {"do": "until", "js": "window.done === true", "label": "wait for it", "timeout": 60}
    {"do": "move", "x": 800, "y": 400}
"""
import argparse
import asyncio
import base64
import json
import math
import queue
import random
import shutil
import subprocess
import sys
import threading
import time
from datetime import date
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path.cwd()
RAW = ROOT / "raw-footage"
random.seed(7)  # the same jitter every take, so takes are comparable
FFMPEG = shutil.which("ffmpeg")


class Sink:
    """Puts timestamped screencast frames on a fixed fps grid and pipes them into ffmpeg."""

    def __init__(self, out: Path, fps: int, fmt: str):
        self.fps = fps
        self.proc = subprocess.Popen(
            [FFMPEG, "-hide_banner", "-loglevel", "error", "-f", "image2pipe", "-c:v", "png" if fmt == "png" else "mjpeg",
             "-framerate", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0",
             "-pix_fmt", "yuv444p", "-color_range", "pc", "-r", str(fps), str(out)], stdin=subprocess.PIPE)
        self.q: queue.Queue = queue.Queue(maxsize=600)
        self.t0, self.n, self.last, self.got = None, 0, None, 0
        self.thread = threading.Thread(target=self._pump, daemon=True)
        self.thread.start()

    def _pump(self):
        while (item := self.q.get()) is not None:
            self.proc.stdin.write(item)

    def frame(self, ts: float, png: bytes):
        self.got += 1
        if self.t0 is None:
            self.t0, self.last = ts, png
            return
        while self.t0 + self.n / self.fps < ts:        # hold the previous frame until this one's time
            self.q.put(self.last)
            self.n += 1
        self.last = png

    def close(self, ts_end: float):
        if self.last is not None:
            while self.t0 + self.n / self.fps <= ts_end:
                self.q.put(self.last)
                self.n += 1
        self.q.put(None)
        self.thread.join()
        self.proc.stdin.close()
        self.proc.wait()

    def vt(self, wall: float) -> float:
        return round(wall - (self.t0 or wall), 3)


class Director:
    def __init__(self, page, sink: Sink, css_w: int, css_h: int, dpr: float):
        self.page, self.sink, self.dpr = page, sink, dpr
        self.x, self.y = css_w / 2, css_h / 2
        self.events, self.chapter = [], ""

    def log(self, kind, **kw):
        e = {"t": self.sink.vt(time.time()), "type": kind, "chapter": self.chapter, **kw}
        self.events.append(e)
        return e

    async def move(self, x, y, dur=None):
        """Eased, slightly curved mouse path at 60 steps a second."""
        dist = math.hypot(x - self.x, y - self.y)
        dur = dur or min(0.95, 0.28 + dist / 1900)
        steps = max(2, int(dur * 60))
        sx, sy = self.x, self.y
        bend = random.uniform(-0.08, 0.08) * dist
        nx, ny = (-(y - sy) / dist, (x - sx) / dist) if dist else (0, 0)
        t_start = time.perf_counter()
        for i in range(1, steps + 1):
            e = (p := i / steps) * p * (3 - 2 * p)         # smoothstep
            arc = math.sin(math.pi * e) * bend
            await self.page.mouse.move(sx + (x - sx) * e + nx * arc, sy + (y - sy) * e + ny * arc)
            lag = t_start + i / 60 - time.perf_counter()
            if lag > 0:
                await asyncio.sleep(lag)
        self.x, self.y = x, y

    async def box(self, sel):
        loc = self.page.locator(sel).first
        await loc.wait_for(state="visible", timeout=20000)
        return await loc.bounding_box()

    async def hover(self, sel, label=None, hold=0.5):
        b = await self.box(sel)
        x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
        await self.move(x, y)
        self.log("hover", x=round(x * self.dpr), y=round(y * self.dpr), target=label or sel)
        await asyncio.sleep(hold)

    async def click(self, sel, label, hold=0.6, dx=0.5, dy=0.5):
        b = await self.box(sel)
        x, y = b["x"] + b["width"] * dx, b["y"] + b["height"] * dy
        await self.move(x, y)
        await asyncio.sleep(0.18)                          # the cursor arrives, then presses: the viewer sees it land
        self.log("click", x=round(x * self.dpr), y=round(y * self.dpr), css_x=round(x), css_y=round(y), target=label)
        await self.page.mouse.down()
        await asyncio.sleep(0.09)
        await self.page.mouse.up()
        await asyncio.sleep(hold)

    async def type(self, text, label, cps=17):
        self.log("type", text=text, target=label)
        for ch in text:
            await self.page.keyboard.type(ch)
            await asyncio.sleep(1 / cps * random.uniform(0.6, 1.5) + (0.12 if ch in " ,." and random.random() < .3 else 0))

    async def key(self, k, label):
        self.log("key", key=k, target=label)
        await self.page.keyboard.press(k)

    async def wheel(self, dy, label, ticks=6):
        self.log("scroll", x=round(self.x * self.dpr), y=round(self.y * self.dpr), delta=dy * ticks, target=label)
        for _ in range(ticks):
            await self.page.mouse.wheel(0, dy)
            await asyncio.sleep(1 / 30)

    async def drag(self, sel, ddx, ddy, label, start=(0.5, 0.12)):
        b = await self.box(sel)
        x, y = b["x"] + b["width"] * start[0], b["y"] + b["height"] * start[1]
        await self.move(x, y)
        self.log("drag", x=round(x * self.dpr), y=round(y * self.dpr), to_x=round((x + ddx) * self.dpr), to_y=round((y + ddy) * self.dpr), target=label)
        await self.page.mouse.down()
        await asyncio.sleep(0.12)
        await self.move(x + ddx, y + ddy, dur=0.8)
        await asyncio.sleep(0.1)
        await self.page.mouse.up()

    async def until(self, js, label, timeout=40):
        t = time.time()
        self.log("wait", until=label)
        await self.page.wait_for_function(js, timeout=timeout * 1000, polling=100)
        self.events[-1]["took"] = round(time.time() - t, 2)

    async def run(self, steps):
        for s in steps:
            k = s["do"]
            if k == "section":
                self.chapter = s["name"]; self.log("chapter", title=s["name"]); print(f"  {self.sink.vt(time.time()):7.2f}s  {s['name']}", flush=True)
            elif k == "pause":
                await asyncio.sleep(s["s"])
            elif k == "hover":
                await self.hover(s["sel"], s.get("label"), s.get("hold", 0.5))
            elif k == "click":
                await self.click(s["sel"], s["label"], s.get("hold", 0.6), s.get("dx", 0.5), s.get("dy", 0.5))
            elif k == "type":
                await self.type(s["text"], s.get("label", "text"), s.get("cps", 17))
            elif k == "key":
                await self.key(s["key"], s.get("label", s["key"]))
            elif k == "wheel":
                await self.wheel(s["dy"], s.get("label", "scroll"), s.get("ticks", 6))
            elif k == "drag":
                await self.drag(s["sel"], s["dx"], s["dy"], s.get("label", "drag"), tuple(s.get("start", (0.5, 0.12))))
            elif k == "until":
                await self.until(s["js"], s.get("label", s["js"]), s.get("timeout", 40))
            elif k == "move":
                await self.move(s["x"], s["y"])
            else:
                raise ValueError(f"unknown step: {k}")


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True); ap.add_argument("--flow", required=True)
    ap.add_argument("--take", type=int, required=True); ap.add_argument("--name", default="full-demo")
    ap.add_argument("--css", default="1536x960", help="layout size in CSS px"); ap.add_argument("--dpr", type=float, default=1.25)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--browser", default="msedge", help="msedge | chrome (installed, no download)")
    ap.add_argument("--format", choices=["png", "jpeg"], default="png", help="png = lossless frames; jpeg = quality 100, faster")
    a = ap.parse_args()
    css_w, css_h = map(int, a.css.split("x"))
    vid_w, vid_h = round(css_w * a.dpr), round(css_h * a.dpr)
    stem = f"{date.today().isoformat()}_{a.name}_take{a.take}"
    video, clicks = RAW / f"{stem}.mkv", RAW / f"{stem}_clicks.json"
    if video.exists() or clicks.exists():
        sys.exit(f"{stem} already exists; raw takes are never overwritten. Use another --take.")
    RAW.mkdir(exist_ok=True)
    steps = json.loads(Path(a.flow).read_text(encoding="utf-8"))
    sink, status = Sink(video, a.fps, a.format), "complete"
    async with async_playwright() as pw:
        # A real device scale (not Playwright's emulated one): only then does the screencast deliver device pixels.
        # The headless window has 25 x 92 px of insets.
        browser = await pw.chromium.launch(channel=a.browser, headless=True, args=[
            f"--force-device-scale-factor={a.dpr}", f"--window-size={css_w + 25},{css_h + 92}"])
        ctx = await browser.new_context(no_viewport=True, accept_downloads=True)
        await ctx.add_init_script(path=str(Path(__file__).with_name("cursor.js")))
        page = await ctx.new_page()
        await page.goto(a.url, wait_until="load")
        await page.evaluate("document.fonts.ready.then(() => true)")
        inner = await page.evaluate("[innerWidth, innerHeight, devicePixelRatio]")
        if inner != [css_w, css_h, a.dpr]:
            sys.exit(f"page is {inner}, expected {[css_w, css_h, a.dpr]}; nothing recorded")
        await page.mouse.move(css_w / 2, css_h / 2)
        await asyncio.sleep(0.8)
        cdp = await ctx.new_cdp_session(page)

        def on_frame(ev):
            asyncio.ensure_future(cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]}))
            sink.frame(ev["metadata"]["timestamp"], base64.b64decode(ev["data"]))

        cdp.on("Page.screencastFrame", on_frame)
        shot = {"format": a.format, **({"quality": 100} if a.format == "jpeg" else {}), "maxWidth": vid_w, "maxHeight": vid_h, "everyNthFrame": 1}
        await cdp.send("Page.startScreencast", shot)
        while sink.t0 is None:
            await page.mouse.move(css_w / 2 + 1, css_h / 2)       # force a first frame
            await asyncio.sleep(0.05)
        d = Director(page, sink, css_w, css_h, a.dpr)
        d.log("start", page=a.url)
        wall0 = time.time()
        try:
            await d.run(steps)
        except Exception as e:                                    # keep partial takes, with the reason
            status = f"partial: {type(e).__name__}: {str(e).splitlines()[0][:200]}"
            d.log("error", message=status)
            print("  !!", status, flush=True)
            await asyncio.sleep(1.0)
        end = time.time()
        await cdp.send("Page.stopScreencast")
        await browser.close()
    sink.close(end)
    clicks.write_text(json.dumps({
        "video": video.name, "status": status, "frame_format": a.format, "width": vid_w, "height": vid_h, "fps": a.fps,
        "css_viewport": [css_w, css_h], "device_scale_factor": a.dpr,
        "note": "t = seconds into the video; x, y = video pixels (CSS px x dpr). 'clicks' is the click log; 'events' has every action.",
        "frames_captured": sink.got, "frames_written": sink.n, "wall_seconds": round(end - wall0, 2),
        "clicks": [e for e in d.events if e["type"] == "click"], "events": d.events,
    }, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{status}: {video.name}  {sink.n / a.fps:.1f}s  ({sink.got} screencast frames -> {sink.n} at {a.fps} fps)")


if __name__ == "__main__":
    asyncio.run(main())
