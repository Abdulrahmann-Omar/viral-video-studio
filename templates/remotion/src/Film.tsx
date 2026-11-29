import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Easing, continueRender, delayRender, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { fontFamily } from "./fonts";
import TL from "./timeline.json";

// ------------------------------------------------------------------ tokens (see references/editing-style.md)
const INK = "#141a2e";
const INDIGO = "#4f5be6";
const VIOLET = "#6d4fe0";
const CORAL = "#ff5a4d";           // the brand dot
const FIELD = "#f7f7fc";
const DEEP = "#0f1222";            // the one dark field, used once at the peak

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const ease = Easing.bezier(0.45, 0, 0.2, 1);        // camera moves: slower than cuts, cubic in-out
const out = Easing.bezier(0.16, 1, 0.3, 1);         // pops and reveals: fast out, slow in
const prog = (t: number, a: number, b: number, e: (x: number) => number = out) => e(clamp((t - a) / (b - a), 0, 1));
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

type Mode = "h" | "v";

// ------------------------------------------------------------------ background: light field, slow drifting glows
const Field: React.FC<{ t: number; dark?: boolean }> = ({ t, dark }) => (
  <AbsoluteFill style={{ background: dark ? DEEP : FIELD, overflow: "hidden" }}>
    <div style={{ position: "absolute", width: "75%", aspectRatio: "1", left: `${-18 + Math.sin(t / 6) * 3}%`, top: "-35%",
      borderRadius: "50%", background: dark ? "#2a2f7a" : "#c9cdfb", filter: "blur(120px)", opacity: 0.6 }} />
    <div style={{ position: "absolute", width: "65%", aspectRatio: "1", right: `${-20 + Math.cos(t / 7) * 3}%`, bottom: "-35%",
      borderRadius: "50%", background: dark ? "#3b2a7a" : "#dcd2fb", filter: "blur(120px)", opacity: 0.6 }} />
  </AbsoluteFill>
);

// ------------------------------------------------------------------ small pieces
const Dot: React.FC<{ size: number; style?: React.CSSProperties }> = ({ size, style }) => (
  <div style={{ width: size, height: size, borderRadius: "50%", background: `linear-gradient(135deg, ${CORAL}, ${VIOLET})`, ...style }} />
);

const Mark: React.FC<{ size: number; p: number }> = ({ size, p }) => (   // the flow-line mark, drawn on
  <svg width={size} height={size} viewBox="0 0 80 80" fill="none">
    <path d="M10 46 C10 22, 40 22, 40 44 S70 66, 70 38" stroke={VIOLET} strokeWidth="9" strokeLinecap="round"
      strokeDasharray="130" strokeDashoffset={130 * (1 - p)} />
  </svg>
);

const MiniNote: React.FC<{ title: string; tag: string; hue: string; w: number }> = ({ title, tag, hue, w }) => (
  <div style={{ width: w, height: w * 0.68, borderRadius: w * 0.07, background: "#fff", boxShadow: "0 24px 60px rgba(30,30,80,.22)",
    padding: w * 0.07, boxSizing: "border-box", fontFamily }}>
    <div style={{ height: w * 0.05, width: "38%", borderRadius: 99, background: hue }} />
    <div style={{ fontSize: w * 0.085, fontWeight: 600, color: INK, marginTop: w * 0.05, letterSpacing: "-0.02em" }}>{title}</div>
    {[0.9, 0.72, 0.5].map((x, i) => (
      <div key={i} style={{ height: w * 0.028, width: `${x * 100}%`, borderRadius: 99, background: "#e6e7f2", marginTop: w * 0.035 }} />
    ))}
    <div style={{ marginTop: w * 0.05, display: "inline-block", padding: `${w * 0.012}px ${w * 0.04}px`, borderRadius: 99,
      background: hue + "22", color: hue, fontSize: w * 0.05, fontWeight: 500 }}>{tag}</div>
  </div>
);

// ------------------------------------------------------------------ 0-3 s: the hook
const Hook: React.FC<{ t: number; mode: Mode }> = ({ t, mode }) => {
  const H = TL.hook, v = mode === "v";
  const n = Math.floor(prog(t, H.typeStart, H.typeEnd, (x) => x) * H.text.length);
  const shown = H.text.slice(0, n);
  const typing = t >= H.typeStart && t < H.typeEnd;
  const blink = t < H.typeStart ? Math.floor(t / 0.18) % 2 === 0 : true;
  const toChip = prog(t, H.chip, H.chip + 0.4, ease);
  const fs = lerp(v ? 88 : 104, v ? 46 : 46, toChip);
  const y = lerp(0.5, v ? 0.2 : 0.2, toChip);
  const cw = v ? 330 : 400;
  const hit = prog(t, 2.7, 3.0, Easing.in(Easing.quad));
  return (
    <AbsoluteFill style={{ transform: `scale(${1 + hit * 0.03})` }}>
      <div style={{ position: "absolute", left: "8%", right: "8%", top: `${y * 100}%`, transform: "translateY(-50%)", textAlign: "center",
        fontFamily, fontWeight: 600, fontSize: fs, letterSpacing: "-0.02em", color: INK, lineHeight: 1.12 }}>
        <span style={{ display: "inline-block", padding: toChip > 0 ? `${fs * 0.34}px ${fs * 0.7}px` : 0, borderRadius: 999,
          background: `rgba(255,255,255,${toChip})`, boxShadow: `0 10px 40px rgba(40,40,110,${0.14 * toChip})` }}>
          {shown}
          {toChip < 0.5 && <span style={{ display: "inline-block", width: fs * 0.2, height: fs * 0.2, borderRadius: "50%", background: CORAL,
            marginLeft: shown ? fs * 0.06 : 0, opacity: typing || blink ? 1 : 0.2, transform: `scale(${t < 0.3 ? prog(t, 0.05, 0.3) : 1})` }} />}
        </span>
      </div>
      {H.cards.map((c, i) => {
        const p = prog(t, c.t, c.t + 0.55, Easing.bezier(0.2, 1.2, 0.3, 1));
        const spread = (i - 1) * (v ? cw * 0.62 : cw + 60);
        const x = (v ? 540 : 960) + spread * p - cw / 2;
        const top = lerp((v ? 0.2 : 0.2) * (v ? 1920 : 1080), (v ? 0.5 : 0.56) * (v ? 1920 : 1080), p) - (cw * 0.68) / 2 + (v ? Math.abs(i - 1) * 50 : 0) * p;
        return (
          <div key={i} style={{ position: "absolute", left: x, top, opacity: clamp(p * 2, 0, 1), zIndex: 3 - Math.abs(i - 1),
            transform: `rotate(${(i - 1) * 7 * p}deg) scale(${lerp(0.5, 1, p) * (1 + hit * 0.06)})` }}>
            <MiniNote title={c.title} tag={c.tag} hue={[INDIGO, VIOLET, CORAL][i]} w={cw} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 3-5.5 s: kinetic title, word by word, key word in accent
const Title: React.FC<{ t: number; mode: Mode }> = ({ t, mode }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", fontFamily, fontWeight: 600, color: INK,
    fontSize: mode === "v" ? 150 : 132, letterSpacing: "-0.02em", textAlign: "center", padding: "0 6%" }}>
    {TL.title.lines.map((ln, li) => {
      if (t < ln.t || t > ln.out) return null;
      const fade = 1 - prog(t, ln.out - 0.12, ln.out, (x) => x);
      return (
        <div key={li} style={{ position: "absolute", opacity: fade, lineHeight: 1.08 }}>
          {ln.words.map((w, i) => {
            const p = prog(t, ln.t + i * 0.075, ln.t + i * 0.075 + 0.3);
            return <span key={i} style={{ display: "inline-block", marginRight: "0.26em", opacity: p, transform: `translateY(${(1 - p) * 14}px)`,
              color: (ln.key as string[]).includes(w) ? VIOLET : INK }}>{w}</span>;
          })}
        </div>
      );
    })}
  </AbsoluteFill>
);

// ------------------------------------------------------------------ the app mock (design space 1280 x 720)
const Window: React.FC<{ t: number }> = ({ t }) => {
  const P = TL.product;
  const typed = Math.floor(prog(t, P.typing.t0, P.typing.t1, (x) => x) * P.prompt.length);
  const pressed = t >= P.clicks[1].t && t < P.clicks[1].t + 0.12;
  const working = t >= P.clicks[1].t + 0.12 && t < P.working[1];
  const count = Math.round(72 * prog(t, P.counter[0], P.counter[1], Easing.out(Easing.cubic)));
  const focus = t >= P.clicks[0].t;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: 1280, height: 720, borderRadius: 30, background: "rgba(255,255,255,.92)",
      boxShadow: "0 40px 120px rgba(35,35,110,.28), 0 0 0 1px rgba(255,255,255,.8) inset", fontFamily, color: INK, overflow: "hidden" }}>
      <div style={{ height: 56, borderBottom: "1px solid #ececf6", display: "flex", alignItems: "center", padding: "0 24px", gap: 10 }}>
        {["#ff6a5f", "#ffc03a", "#2ccf6f"].map((c) => <div key={c} style={{ width: 13, height: 13, borderRadius: "50%", background: c }} />)}
        <div style={{ marginLeft: 18, fontSize: 18, fontWeight: 500, color: "#6b6f86" }}>Design review · Monday</div>
      </div>
      <div style={{ position: "absolute", left: 0, top: 56, bottom: 0, width: 220, background: "#f6f6fb", padding: 20, boxSizing: "border-box" }}>
        {["Design review", "Sprint planning", "Customer call", "1:1 with Sam"].map((m, i) => (
          <div key={m} style={{ padding: "12px 14px", borderRadius: 12, marginBottom: 6, fontSize: 17, fontWeight: i === 0 ? 600 : 400,
            background: i === 0 ? "#fff" : "transparent", boxShadow: i === 0 ? "0 4px 14px rgba(40,40,110,.08)" : "none", color: i === 0 ? INK : "#6b6f86" }}>{m}</div>
        ))}
      </div>
      {/* the prompt bar */}
      <div style={{ position: "absolute", left: 260, top: 76, width: 920, height: 56, borderRadius: 16, background: "#fff", boxSizing: "border-box",
        border: `2px solid ${focus ? INDIGO : "#e4e5f1"}`, boxShadow: focus ? `0 0 0 6px ${INDIGO}22` : "none", display: "flex", alignItems: "center",
        padding: "0 18px", fontSize: 22, fontWeight: 500 }}>
        <span style={{ color: typed ? INK : "#a3a6bd" }}>{typed ? P.prompt.slice(0, typed) : "Ask Kettle…"}</span>
        {focus && t < P.typing.t1 + 0.3 && <span style={{ width: 2, height: 28, background: INDIGO, marginLeft: 2, opacity: Math.floor(t / 0.4) % 2 ? 0 : 1 }} />}
        <div style={{ marginLeft: "auto", padding: "10px 24px", borderRadius: 12, fontSize: 19, fontWeight: 600, color: "#fff",
          background: `linear-gradient(135deg, ${INDIGO}, ${VIOLET})`, transform: `scale(${pressed ? 0.95 : 1})`,
          boxShadow: pressed ? "none" : `0 8px 20px ${VIOLET}55` }}>{working ? "Working…" : "Summarize"}</div>
      </div>
      {working && <div style={{ position: "absolute", left: 260, top: 138, width: 920 * prog(t, P.working[0], P.working[1], (x) => x), height: 3, background: INDIGO, borderRadius: 3 }} />}
      {/* notes */}
      <div style={{ position: "absolute", left: 260, top: 160, width: 470, height: 310, borderRadius: 22, background: "#fff",
        boxShadow: "0 10px 30px rgba(40,40,110,.08)", padding: 26, boxSizing: "border-box" }}>
        <div style={{ fontSize: 24, fontWeight: 600, letterSpacing: "-0.01em" }}>Summary</div>
        {["Nav goes to a bottom bar on phones", "Ship the new onboarding on the 14th", "Cut the settings page to one screen"].map((b, i) => {
          const p = prog(t, P.bullets[i], P.bullets[i] + 0.3);
          return (
            <div key={b} style={{ display: "flex", alignItems: "center", gap: 12, marginTop: 20, fontSize: 19, opacity: p, transform: `translateY(${(1 - p) * 10}px)` }}>
              <div style={{ width: 24, height: 24, borderRadius: "50%", background: `${INDIGO}1f`, color: INDIGO, fontSize: 15, display: "grid", placeItems: "center", fontWeight: 600 }}>✓</div>
              <span>{b}</span>
            </div>
          );
        })}
      </div>
      {/* tasks */}
      {[["Redesign the nav", "Maya · Fri"], ["Write the release note", "Sam · Mon"], ["Review the new empty states", "Lee · Tue"]].map(([a, b], i) => {
        const p = prog(t, P.tasks[i], P.tasks[i] + 0.45, Easing.bezier(0.2, 1.15, 0.3, 1));
        return (
          <div key={a} style={{ position: "absolute", left: 760, top: 160 + i * 108, width: 420, height: 92, borderRadius: 20, background: "#fff", boxSizing: "border-box",
            boxShadow: "0 10px 30px rgba(40,40,110,.08)", padding: "20px 24px", opacity: p, transform: `translateX(${(1 - p) * 60}px) scale(${lerp(0.94, 1, p)})` }}>
            <div style={{ fontSize: 21, fontWeight: 600 }}>{a}</div>
            <div style={{ fontSize: 16, color: VIOLET, fontWeight: 500, marginTop: 6 }}>{b}</div>
          </div>
        );
      })}
      {/* the counter */}
      <div style={{ position: "absolute", left: 260, top: 500, padding: "16px 26px", borderRadius: 18, background: `${INDIGO}12`, opacity: prog(t, P.counter[0] - 0.1, P.counter[0] + 0.2) }}>
        <div style={{ fontSize: 15, color: "#6b6f86", fontWeight: 500 }}>Time saved</div>
        <div style={{ fontSize: 40, fontWeight: 600, letterSpacing: "-0.02em", fontVariantNumeric: "tabular-nums" }}>
          {Math.floor(count / 60)}h {String(count % 60).padStart(2, "0")}m
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ camera + cursor
type K = { t: number; x: number; y: number; s: number };
function camAt(t: number): K {
  const ks = TL.product.camera as K[];
  if (t <= ks[0].t) return ks[0];
  if (t >= ks[ks.length - 1].t) return ks[ks.length - 1];
  for (let i = 0; i < ks.length - 1; i++) {
    const a = ks[i], b = ks[i + 1];
    if (t >= a.t && t <= b.t) { const p = ease((t - a.t) / (b.t - a.t)); return { t, x: lerp(a.x, b.x, p), y: lerp(a.y, b.y, p), s: lerp(a.s, b.s, p) }; }
  }
  return ks[0];
}
function smoothCam(t: number): K {                 // a short Gaussian average: the camera eases through keyframes instead of snapping
  let x = 0, y = 0, s = 0, w = 0;
  for (let i = -6; i <= 6; i++) {
    const dt = i * 0.05, g = Math.exp(-(dt * dt) / (2 * 0.12 * 0.12)), c = camAt(t + dt);
    x += c.x * g; y += c.y * g; s += c.s * g; w += g;
  }
  return { t, x: x / w, y: y / w, s: s / w };
}
function cursorAt(t: number) {
  const ks = TL.product.cursor;
  if (t <= ks[0].t) return ks[0];
  if (t >= ks[ks.length - 1].t) return ks[ks.length - 1];
  for (let i = 0; i < ks.length - 1; i++) {
    const a = ks[i], b = ks[i + 1];
    if (t >= a.t && t <= b.t) { const p = ease((t - a.t) / (b.t - a.t)); return { x: lerp(a.x, b.x, p), y: lerp(a.y, b.y, p) }; }
  }
  return ks[0];
}

const Product: React.FC<{ t: number; mode: Mode }> = ({ t, mode }) => {
  const { width: W, height: Hh } = useVideoConfig();
  const P = TL.product, v = mode === "v";
  const c = smoothCam(t);
  const base = v ? 0.8 : 1.18;
  const k = base * (v ? 1 + (c.s - 1) * 0.55 : c.s);      // vertical zooms less: the frame is already narrow
  const enter = prog(t, P.windowIn[0], P.windowIn[1]);
  const exit = prog(t, 10.82, 11.0, (x) => x);
  const cur = cursorAt(t);
  const press = P.clicks.some((cl) => t >= cl.t && t < cl.t + 0.12);
  const wx = W / 2 - k * c.x, wy = Hh / 2 - k * c.y;
  return (
    <AbsoluteFill style={{ perspective: 2400, opacity: enter * (1 - exit) }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1280, height: 720, transformOrigin: "0 0",
        transform: `translate(${wx}px, ${wy + (1 - enter) * 50}px) scale(${k * lerp(0.94, 1, enter)}) rotateX(${(1 - enter) * 9}deg)` }}>
        <Window t={t} />
        {P.clicks.map((cl, i) => {              // click ring: 0.6x to 1.6x, 300 ms, fading
          const p = prog(t, cl.t, cl.t + 0.3, (x) => x);
          if (p <= 0 || p >= 1) return null;
          return <div key={i} style={{ position: "absolute", left: cl.x - 22, top: cl.y - 22, width: 44, height: 44, borderRadius: "50%",
            border: `3px solid ${VIOLET}`, opacity: 1 - p, transform: `scale(${lerp(0.6, 1.6, p)})` }} />;
        })}
        <svg width="30" height="30" viewBox="0 0 26 26" style={{ position: "absolute", left: cur.x - 3, top: cur.y - 2, filter: "drop-shadow(0 3px 5px rgba(0,0,0,.3))",
          transform: `scale(${press ? 0.86 : 1})`, transformOrigin: "3px 3px" }}>
          <path d="M3 2.5 L3 21 L8 16.4 L11.4 24 L14.6 22.6 L11.3 15.2 L18 15.2 Z" fill="#111" stroke="#fff" strokeWidth="1.6" strokeLinejoin="round" />
        </svg>
      </div>
      {/* callouts: 2-6 words, in empty space near the action, never over it. Pop in 250 ms, leave in 150 ms */}
      {P.callouts.map((co, i) => {
        if (t < co.t0 || t > co.t1) return null;
        const pin = prog(t, co.t0, co.t0 + 0.25), pout = 1 - prog(t, co.t1 - 0.15, co.t1, (x) => x);
        return (
          <div key={i} style={{ position: "absolute", left: 0, right: 0, top: v ? Hh * 0.72 : Hh - 150, display: "flex", justifyContent: "center", opacity: pin * pout }}>
            <div style={{ transform: `translateY(${(1 - pin) * 6}px) scale(${lerp(0.92, 1, pin)})`, padding: v ? "24px 52px" : "18px 40px", borderRadius: 999, background: "#fff",
              boxShadow: "0 14px 44px rgba(40,40,110,.2)", fontFamily, fontWeight: 600, fontSize: v ? 58 : 44, color: INK, letterSpacing: "-0.01em" }}>
              <span style={{ color: VIOLET, marginRight: 14 }}>✦</span>{co.text}
            </div>
          </div>
        );
      })}
      {t >= P.speedChip[0] && t <= P.speedChip[1] && (
        <div style={{ position: "absolute", right: v ? 60 : 120, top: v ? 150 : 90, padding: "12px 26px", borderRadius: 999, background: INK, color: "#fff", fontFamily,
          fontWeight: 600, fontSize: v ? 44 : 34, opacity: prog(t, P.speedChip[0], P.speedChip[0] + 0.12) }}>4×</div>
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 11-14 s: peak montage, hard cuts on the beat, the one dark field
const Montage: React.FC<{ t: number; mode: Mode }> = ({ t, mode }) => {
  const M = TL.montage, v = mode === "v";
  const i = clamp(Math.floor((t - M.start) / M.beat), 0, M.words.length - 1);
  const local = (t - M.start - i * M.beat) / M.beat;
  const hue = [INDIGO, VIOLET, CORAL, "#2ccf9a", "#ffb02e", INDIGO][i];
  return (
    <AbsoluteFill style={{ background: DEEP, justifyContent: "center", alignItems: "center", overflow: "hidden" }}>
      <div style={{ position: "absolute", width: v ? 900 : 1100, height: v ? 900 : 1100, borderRadius: "50%", background: hue, filter: "blur(150px)", opacity: 0.5,
        transform: `translate(${(i % 2 ? 1 : -1) * 120}px, ${(i % 3 - 1) * 80}px) scale(${1 + local * 0.12})` }} />
      <div style={{ transform: `scale(${1 + local * 0.08}) rotate(${(i % 2 ? 1 : -1) * 2}deg)`, fontFamily, fontWeight: 600, color: "#fff",
        fontSize: v ? 250 : 270, letterSpacing: "-0.03em" }}>
        {M.words[i]}<span style={{ color: hue }}>.</span>
      </div>
      <div style={{ position: "absolute", bottom: v ? 420 : 110, display: "flex", gap: 14 }}>
        {M.words.map((_, j) => <div key={j} style={{ width: 54, height: 8, borderRadius: 4, background: j <= i ? hue : "rgba(255,255,255,.2)" }} />)}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ 14-18 s: logo motion and end card
function useWidth(text: string, font: string) {            // measure the wordmark once, so the dot knows where its place is
  const ref = useRef<HTMLSpanElement>(null);
  const [h] = useState(() => delayRender("measure wordmark"));
  const [w, setW] = useState(0);
  useLayoutEffect(() => { if (ref.current) { setW(ref.current.getBoundingClientRect().width); continueRender(h); } }, [h, text, font]);
  return { ref, w };
}

const End: React.FC<{ t: number; mode: Mode }> = ({ t, mode }) => {
  const E = TL.end, v = mode === "v";
  const { width: W, height: Hh } = useVideoConfig();
  const fs = v ? 190 : 170;
  const word = TL.brand.name;
  const { ref, w: lw } = useWidth(word, "600");
  const dotD = fs * 0.2, gap = fs * 0.06, markS = fs * 0.62;
  const total = lw + gap + dotD + fs * 0.18 + markS;
  const left = (W - total) / 2, cy = v ? Hh * 0.42 : Hh * 0.44;
  const dotFinalX = left + lw + gap + dotD / 2;

  const grow = prog(t, E.dotGrow[0], E.dotGrow[1]);
  const shrink = prog(t, E.dotShrink[0], E.dotShrink[1], ease);
  const slide = prog(t, E.dotSlide[0], E.dotSlide[1], ease);
  const R = lerp(lerp(0, Math.hypot(W, Hh) * 0.62, grow), dotD / 2, shrink);       // mask radius: grows over the UI, then shrinks to the dot
  const dotX = lerp(W / 2, dotFinalX, slide), dotY = lerp(Hh / 2, cy + fs * 0.34, slide);
  const reveal = prog(t, E.letters[0], E.letters[1]);                                 // letters wiped in right to left
  const markP = prog(t, E.mark[0], E.mark[1], ease);
  const tag = prog(t, E.tagline, E.tagline + 0.35), cta = prog(t, E.cta, E.cta + 0.35);
  const showUI = shrink < 1;
  return (
    <AbsoluteFill>
      <Field t={t} />
      {showUI && (
        <AbsoluteFill style={{ clipPath: `circle(${R}px at ${W / 2}px ${Hh / 2}px)`, opacity: 1 - shrink }}>
          <AbsoluteFill style={{ background: "#eceaff" }} />
          <div style={{ position: "absolute", left: W / 2 - 640 * 0.8, top: Hh / 2 - 360 * 0.8, width: 1280, height: 720, transformOrigin: "0 0", transform: "scale(0.8)" }}><Window t={10.9} /></div>
        </AbsoluteFill>
      )}
      <span ref={ref} style={{ position: "absolute", visibility: "hidden", fontFamily, fontWeight: 600, fontSize: fs, letterSpacing: "-0.03em" }}>{word}</span>
      <div style={{ position: "absolute", left, top: cy - fs * 0.62, height: fs * 1.24, width: lw, overflow: "hidden", display: "flex", alignItems: "center",
        clipPath: `inset(0 0 0 ${(1 - reveal) * 100}%)`, filter: `blur(${(1 - reveal) * 6}px)`, opacity: reveal > 0 ? 1 : 0 }}>
        <span style={{ fontFamily, fontWeight: 600, fontSize: fs, letterSpacing: "-0.03em", color: INK, lineHeight: 1 }}>{word}</span>
      </div>
      {t >= E.dotShrink[0] && <Dot size={dotD} style={{ position: "absolute", left: dotX - dotD / 2, top: dotY - dotD / 2, opacity: shrink }} />}
      <div style={{ position: "absolute", left: left + lw + gap + dotD + fs * 0.18, top: cy + fs * 0.34 - markS * 0.92, opacity: markP > 0.03 ? 1 : 0 }}>
        <Mark size={markS} p={markP} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: cy + fs * 0.78, textAlign: "center", fontFamily, fontWeight: 500, fontSize: v ? 60 : 50, color: INK,
        opacity: tag, transform: `translateY(${(1 - tag) * 10}px)` }}>{TL.brand.tagline}</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: cy + fs * 0.78 + (v ? 110 : 90), textAlign: "center", fontFamily, fontWeight: 500, fontSize: v ? 44 : 38,
        color: VIOLET, opacity: cta, transform: `translateY(${(1 - cta) * 10}px)` }}>{TL.brand.cta}</div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ the film
export const Film: React.FC<{ mode: Mode }> = ({ mode }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const t = f / fps;
  if (t >= TL.montage.start && t < TL.end.start) return <Montage t={t} mode={mode} />;
  if (t >= TL.end.start) return <End t={t} mode={mode} />;
  return (
    <AbsoluteFill>
      <Field t={t} />
      {t < TL.title.start && <Hook t={t} mode={mode} />}
      {t >= TL.title.start && t < TL.title.end && <Title t={t} mode={mode} />}
      {t >= TL.title.end - 0.3 && <Product t={t} mode={mode} />}
    </AbsoluteFill>
  );
};
