// Injected before the page loads: a visible cursor that follows the scripted mouse,
// and a ripple on every press. pointer-events:none, so it never changes what is clicked.
(() => {
  const css = `
    #rec-cursor{position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;
      transform:translate(-200px,-200px);will-change:transform;filter:drop-shadow(0 2px 3px rgba(0,0,0,.35))}
    #rec-cursor svg{display:block}
    .rec-ripple{position:fixed;z-index:2147483646;pointer-events:none;width:34px;height:34px;margin:-17px 0 0 -17px;
      border-radius:50%;border:2.5px solid rgba(91,76,224,.9);background:rgba(91,76,224,.18);
      animation:rec-ripple .55s ease-out forwards}
    @keyframes rec-ripple{from{transform:scale(.3);opacity:1}to{transform:scale(1.5);opacity:0}}
    #rec-cursor.down svg{transform:scale(.86);transform-origin:3px 3px}`;
  const arrow = `<svg width="26" height="26" viewBox="0 0 26 26"><path d="M3 2.5 L3 21 L8 16.4 L11.4 24 L14.6 22.6 L11.3 15.2 L18 15.2 Z"
    fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
  function mount() {
    if (document.getElementById('rec-cursor')) return;
    const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
    const c = document.createElement('div'); c.id = 'rec-cursor'; c.innerHTML = arrow; document.body.appendChild(c);
    const move = e => { c.style.transform = `translate(${e.clientX - 3}px,${e.clientY - 2}px)`; };
    window.addEventListener('mousemove', move, true);
    window.addEventListener('pointermove', move, true);
    window.addEventListener('mousedown', e => {
      move(e); c.classList.add('down');
      const r = document.createElement('div'); r.className = 'rec-ripple';
      r.style.left = e.clientX + 'px'; r.style.top = e.clientY + 'px';
      document.body.appendChild(r); setTimeout(() => r.remove(), 600);
    }, true);
    window.addEventListener('mouseup', () => c.classList.remove('down'), true);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
