"""Write the 3-second hook as two HyperFrames compositions: hook/index.html (1920x1080) and hook-v/index.html (1080x1920).

    python make.py
    npx hyperframes render hook   -o ../remotion/public/hook.mp4
    npx hyperframes render hook-v -o ../remotion/public/hook_v.mp4

The hook (references/editing-style.md section 8): the brand dot blinks as a text cursor (0.0-0.6 s), the request types itself
(0.6-1.7 s), the request lifts into a chip (1.75-2.15 s), three finished cards fan out of it (2.05-2.75 s), everything drifts
toward the camera and a soft flash lands on 3.0 s, where the riser ends on the hit.
Edit the CONFIG block; nothing else needs to change. Fonts: IBM Plex Sans from node_modules/@fontsource (SIL OFL).
"""
import shutil
from pathlib import Path

HERE = Path(__file__).parent

# ---- CONFIG ---------------------------------------------------------------------------------------------------------
TEXT = "Summarize Monday's design review"      # what the user types: 6-9 words, something a real user would type
CHIP = "Design review · Monday"                  # the chip the request becomes
CARDS = [("Summary", "5 points", "#4f5be6"), ("Tasks", "4 owners", "#6d4fe0"), ("Recap", "ready to send", "#ff5a4d")]
INK, VIOLET, DOT = "#141a2e", "#6d4fe0", "#ff5a4d"
# ---------------------------------------------------------------------------------------------------------------------


def page(w, h, vertical):
    fs = 64 if vertical else 76                  # request type size
    cw = 340 if vertical else 360                # card width
    gap = 40 if vertical else 70
    chip_y = 0.30 if vertical else 0.26          # where the request settles (fraction of height)
    post_y = 0.56 if vertical else 0.63
    words = TEXT.split(" ")
    text_html = (" ".join(words[:3]) + "\n" + " ".join(words[3:])) if vertical else TEXT
    chars = []
    for ch in text_html:
        chars.append("<br>" if ch == "\n" else f'<span class="ch">{"&nbsp;" if ch == " " else ch}</span><span class="cr"></span>')
    n = sum(1 for c in text_html if c != "\n")

    def card(i, title, tag, hue):
        left = w / 2 - cw / 2 + (i - 1) * ((cw * 0.62) if vertical else (cw + gap))
        top = h * post_y - cw * 0.34 + (abs(i - 1) * 60 if vertical else 0)
        return (f'<div class="card clip" data-start="0" data-duration="3" id="p{i}" style="left:{left}px;top:{top}px;width:{cw}px;'
                f'height:{cw * 0.68}px;z-index:{3 - abs(i - 1)}"><i style="background:{hue}"></i><h3>{title}</h3><u></u><u></u><u></u>'
                f'<span style="color:{hue};background:{hue}22">{tag}</span></div>')
    cards = "".join(card(i, *c) for i, c in enumerate(CARDS))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={w}, height={h}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<style>
  @font-face {{ font-family:"IBM Plex Sans"; font-weight:500; src:url("fonts/plex-500.woff2") format("woff2"); }}
  @font-face {{ font-family:"IBM Plex Sans"; font-weight:600; src:url("fonts/plex-600.woff2") format("woff2"); }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:{w}px; height:{h}px; overflow:hidden; background:#f7f7fc; }}
  #root {{ position:relative; width:100%; height:100%; font-family:"IBM Plex Sans", sans-serif; }}
  .glow {{ position:absolute; border-radius:50%; filter:blur(90px); opacity:.55; }}
  #g1 {{ width:{w*0.7}px; height:{w*0.7}px; left:{-w*0.18}px; top:{-h*0.25}px; background:#c9cdfb; }}
  #g2 {{ width:{w*0.6}px; height:{w*0.6}px; right:{-w*0.2}px; bottom:{-h*0.2}px; background:#dcd2fb; }}
  #req {{ position:absolute; left:0; right:0; top:{h*0.5 - fs*0.7}px; text-align:center; font-size:{fs}px; font-weight:600;
          letter-spacing:-0.02em; color:{INK}; line-height:1.15; transform-origin:50% 50%; }}
  .ch {{ opacity:0; }}
  #box {{ display:inline-block; text-align:left; }}
  .cr {{ visibility:hidden; display:inline-block; position:relative; width:0; height:0; }}
  .cr::after {{ content:""; position:absolute; left:{fs*0.08}px; bottom:{-fs*0.02}px; width:{fs*0.27}px; height:{fs*0.27}px; border-radius:50%; background:{DOT}; }}
  #chip {{ position:absolute; left:50%; top:{h*chip_y}px; transform:translate(-50%,-50%); opacity:0;
           padding:{fs*0.28}px {fs*0.5}px; border-radius:999px; background:#fff; box-shadow:0 10px 40px rgba(40,40,110,.14);
           font-size:{fs*0.5}px; font-weight:500; color:{INK}; white-space:nowrap; }}
  #chip b {{ color:{VIOLET}; font-weight:600; }}
  .card {{ position:absolute; border-radius:{cw*0.07}px; background:#fff; box-shadow:0 24px 60px rgba(30,30,80,.25); opacity:0; padding:{cw*0.07}px; }}
  .card i {{ display:block; height:{cw*0.05}px; width:38%; border-radius:99px; }}
  .card h3 {{ font-size:{cw*0.085}px; font-weight:600; color:{INK}; margin-top:{cw*0.05}px; letter-spacing:-0.02em; }}
  .card u {{ display:block; height:{cw*0.028}px; border-radius:99px; background:#e6e7f2; margin-top:{cw*0.035}px; width:80%; }}
  .card span {{ display:inline-block; margin-top:{cw*0.05}px; padding:{cw*0.012}px {cw*0.04}px; border-radius:99px; font-size:{cw*0.05}px; font-weight:500; }}
  #flash {{ position:absolute; inset:0; background:#fff; opacity:0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="hook" data-start="0" data-duration="3" data-width="{w}" data-height="{h}">
  <div class="glow clip" id="g1" data-start="0" data-duration="3"></div>
  <div class="glow clip" id="g2" data-start="0" data-duration="3"></div>
  <div id="req" class="clip" data-start="0" data-duration="3"><span id="box"><span class="cr" id="cr0"></span>{''.join(chars)}</span></div>
  <div id="chip" class="clip" data-start="0" data-duration="3"><b>✦</b>&nbsp; {CHIP}</div>
  {cards}
  <div id="flash" class="clip" data-start="0" data-duration="3"></div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  // 0.00-0.55: the brand dot blinks alone, as a cursor
  tl.set("#cr0", {{ visibility: "visible" }}, 0);
  tl.fromTo("#cr0", {{ scale: 0.2, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)" }}, 0.05);
  tl.to("#cr0", {{ opacity: 0.25, duration: 0.12 }}, 0.36).to("#cr0", {{ opacity: 1, duration: 0.1 }}, 0.48);
  // 0.55-1.65: the request types in, {n} letters
  const chars = document.querySelectorAll(".ch"), carets = document.querySelectorAll(".cr");
  chars.forEach((c, i) => {{ const t = 0.55 + i * (1.1 / chars.length);
    tl.set(c, {{ opacity: 1 }}, t); tl.set(carets[i], {{ visibility: "hidden" }}, t); tl.set(carets[i + 1], {{ visibility: "visible" }}, t); }});
  // 1.75-2.15: the request lifts and shrinks into a chip
  tl.to("#req", {{ y: {-(0.5 - chip_y) * h}, scale: 0.55, opacity: 0, duration: 0.4, ease: "power3.inOut" }}, 1.75);
  tl.fromTo("#chip", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "power3.out" }}, 1.95);
  // 2.05-2.75: three finished cards fan out of it
  [["#p0", -9], ["#p1", 0], ["#p2", 9]].forEach(([s, r], i) => {{
    tl.fromTo(s, {{ opacity: 0, y: -{h*0.18}, scale: 0.5, rotation: 0 }},
                 {{ opacity: 1, y: 0, scale: 1, rotation: r, duration: 0.55, ease: "back.out(1.4)" }}, 2.05 + i * 0.09);
  }});
  // 2.70-3.00: everything drifts toward the camera, then a soft flash lands on 3.0 s
  tl.to(["#p0", "#p1", "#p2"], {{ scale: 1.08, duration: 0.3, ease: "power2.in" }}, 2.7);
  tl.to("#flash", {{ opacity: 0.85, duration: 0.12, ease: "power2.in" }}, 2.88);
  tl.to(["#g1", "#g2"], {{ x: 30, duration: 3, ease: "none" }}, 0);
  window.__timelines["hook"] = tl;
  tl.seek(0);
</script>
</body>
</html>
"""


def main():
    fonts = HERE.parent / "remotion" / "node_modules" / "@fontsource" / "ibm-plex-sans" / "files"
    for name, (w, h, v) in (("hook", (1920, 1080, False)), ("hook-v", (1080, 1920, True))):
        d = HERE / name                           # one root composition per folder, so the vertical hook has its own
        (d / "fonts").mkdir(parents=True, exist_ok=True)
        for wt in (500, 600):
            shutil.copy(fonts / f"ibm-plex-sans-latin-{wt}-normal.woff2", d / "fonts" / f"plex-{wt}.woff2")
        (d / "index.html").write_text(page(w, h, v), encoding="utf-8")
        (d / "meta.json").write_text(f'{{"id": "{name}", "name": "{name}"}}', encoding="utf-8")
        shutil.copy(HERE / "hyperframes.json", d / "hyperframes.json")
    print("wrote hook/index.html and hook-v/index.html")


if __name__ == "__main__":
    main()
