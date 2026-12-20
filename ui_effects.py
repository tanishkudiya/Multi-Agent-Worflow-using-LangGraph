"""
ui_effects.py - extra animation and polish layer for the AI Travel Booking app.

Usage in your app file, right after `components.html(_loader, height=0)`:

    from ui_effects import apply_effects
    apply_effects()

It only adds CSS and JS on top of your existing design (same colours and fonts),
so nothing in your agent logic changes.
"""
import json
import streamlit as st
import streamlit.components.v1 as components

EXTRA_CSS = """
@property --ang { syntax:'<angle>'; inherits:false; initial-value:0deg; }

@keyframes rise   { from{opacity:0; transform:translateY(22px)} to{opacity:1; transform:none} }
@keyframes pop    { 0%{opacity:0; transform:scale(.4)} 70%{transform:scale(1.12)} 100%{opacity:1; transform:scale(1)} }
@keyframes spin   { to{ --ang:360deg } }
@keyframes shine  { to{ background-position:-200% 0 } }
@keyframes sheen  { from{transform:translateX(-140%) skewX(-18deg)} to{transform:translateX(420%) skewX(-18deg)} }
@keyframes drift  { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(-50px,34px) scale(1.18)} }
@keyframes meshmove { 0%{background-position:0% 0%,100% 0%,50% 100%,0 0} 100%{background-position:100% 100%,0% 100%,60% 0%,0 0} }
@keyframes ctaflow { to{ background-position:-200% 0 } }
@keyframes ctapulse { 0%,100%{box-shadow:0 12px 28px -14px rgba(15,93,140,.8), 0 0 0 0 rgba(15,93,140,.35)} 50%{box-shadow:0 16px 34px -14px rgba(15,93,140,.9), 0 0 0 10px rgba(15,93,140,0)} }
@keyframes sweep  { 0%{left:-60%} 60%,100%{left:140%} }
@keyframes growline { from{transform:translateY(-50%) scaleX(0)} to{transform:translateY(-50%) scaleX(1)} }
@keyframes railfloat { 0%,100%{transform:rotate(90deg) translateX(0)} 50%{transform:rotate(90deg) translateX(-3px)} }
@keyframes livepulse { 0%{box-shadow:0 0 0 0 rgba(31,157,116,.55)} 100%{box-shadow:0 0 0 10px rgba(31,157,116,0)} }
@keyframes stamp  { 0%{opacity:0; transform:rotate(-14deg) scale(2.4)} 60%{opacity:1; transform:rotate(-14deg) scale(.92)} 100%{opacity:.92; transform:rotate(-14deg) scale(1)} }
@keyframes scan   { from{left:0} to{left:calc(100% - 3px)} }
@keyframes shake  { 0%,100%{transform:translateX(0)} 20%{transform:translateX(-7px)} 40%{transform:translateX(6px)} 60%{transform:translateX(-4px)} 80%{transform:translateX(3px)} }
@keyframes ripple { to{ transform:scale(2.6); opacity:0 } }
@keyframes burst  { 0%{opacity:1; transform:translate(0,0) rotate(0) scale(.5)} 100%{opacity:0; transform:translate(var(--tx),var(--ty)) rotate(var(--r)) scale(1.2)} }
@keyframes sbflow { from{background-position:0 0} to{background-position:0 100%} }

::selection { background: var(--horizon); color: var(--ink); }

/* ── Living page background ── */
.stApp {
    background:
        radial-gradient(600px 420px at 10% 8%,  rgba(15,93,140,.11), transparent 62%),
        radial-gradient(520px 400px at 92% 30%, rgba(242,165,65,.15), transparent 62%),
        radial-gradient(640px 520px at 40% 96%, rgba(31,157,116,.10), transparent 62%),
        var(--paper) !important;
    background-size: 150% 150%, 150% 150%, 150% 150%, auto !important;
    background-attachment: fixed !important;
    animation: meshmove 24s ease-in-out infinite alternate;
}

/* soft cursor glow (created by the script) */
#fx-cursor { position:fixed; left:0; top:0; width:300px; height:300px; border-radius:50%; pointer-events:none; z-index:30;
    background: radial-gradient(circle, rgba(242,165,65,.18), rgba(15,93,140,.07) 45%, transparent 70%); mix-blend-mode:multiply; will-change:transform; }
@media (pointer: coarse) { #fx-cursor { display:none; } }

/* scrollbar */
*::-webkit-scrollbar { width:10px; height:10px; }
*::-webkit-scrollbar-thumb { background: linear-gradient(180deg, var(--aegean), var(--horizon)); border-radius:10px; border:2px solid transparent; background-clip:padding-box; }
*::-webkit-scrollbar-track { background: transparent; }

/* ── Hero ── */
.hero { box-shadow: 0 44px 80px -44px rgba(11,31,51,.65); animation: rise .9s cubic-bezier(.2,.7,.2,1) backwards; }
.hero::after { content:""; position:absolute; top:0; bottom:0; left:0; width:26%; z-index:1; pointer-events:none;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.10), transparent); animation: sheen 8s ease-in-out infinite 1.6s; }
.hero-body::before { content:""; position:absolute; right:-300px; top:-30px; width:280px; height:280px; border-radius:50%; pointer-events:none;
    background: radial-gradient(circle, rgba(242,165,65,.5), transparent 70%); filter:blur(10px); animation: drift 10s ease-in-out infinite; }
.hero .hero-brand { animation: rise .8s .15s cubic-bezier(.2,.7,.2,1) backwards; }
.hero .hero-title { animation: rise .8s .30s cubic-bezier(.2,.7,.2,1) backwards, shine 7s linear infinite;
    background: linear-gradient(100deg, #fff 30%, #ffd9a0 50%, #fff 70%); background-size:200% 100%;
    -webkit-background-clip:text; background-clip:text; -webkit-text-fill-color:transparent; color:transparent; }
.hero .hero-stop { animation: rise .8s .45s cubic-bezier(.2,.7,.2,1) backwards; }
.hero .hero-sub  { animation: rise .8s .60s cubic-bezier(.2,.7,.2,1) backwards; }

/* ── Composer: rotating gradient border + pointer spotlight ── */
.st-key-composer {
    border: 1px solid transparent !important;
    background:
        radial-gradient(420px circle at var(--mx,50%) var(--my,0%), rgba(15,93,140,.07), transparent 60%) padding-box,
        linear-gradient(var(--card), var(--card)) padding-box,
        conic-gradient(from var(--ang), var(--aegean), var(--horizon), var(--lagoon), var(--aegean)) border-box !important;
    animation: rise .9s .25s cubic-bezier(.2,.7,.2,1) backwards, spin 9s linear infinite;
    transition: box-shadow .4s ease, transform .4s ease;
}
.st-key-composer:hover { box-shadow: 0 38px 74px -30px rgba(15,93,140,.55); transform: translateY(-3px); }
.composer-title { animation: rise .7s .5s backwards; }
.composer-hint  { animation: rise .7s .6s backwards; }
.stTextArea [data-baseweb="textarea"] { transition: border-color .25s, box-shadow .25s, transform .25s, background .25s; }
.stTextArea [data-baseweb="textarea"]:focus-within { transform: translateY(-1px); background:#fff !important; }

/* shared button polish */
div[data-testid="stButton"] > button, div[data-testid="stDownloadButton"] > button { position:relative; overflow:hidden; }
div[data-testid="stButton"] > button:active { transform: scale(.96) !important; }
.fx-rip { position:absolute; border-radius:50%; background: rgba(15,93,140,.28); transform:scale(0); animation: ripple .65s ease-out; pointer-events:none; }
div.st-key-cta .fx-rip, div[data-testid="stDownloadButton"] .fx-rip { background: rgba(255,255,255,.5); }

/* quick chips pop in one after another */
.st-key-composer [data-testid="stColumn"] { animation: pop .55s cubic-bezier(.2,.8,.3,1.2) backwards; }
.st-key-composer [data-testid="stColumn"]:nth-child(1) { animation-delay:.75s; }
.st-key-composer [data-testid="stColumn"]:nth-child(2) { animation-delay:.85s; }
.st-key-composer [data-testid="stColumn"]:nth-child(3) { animation-delay:.95s; }
.st-key-composer [data-testid="stColumn"]:nth-child(4) { animation-delay:1.05s; }

/* CTA: flowing gradient, sweep, pulse and a plane that slides in on hover */
div.st-key-cta div[data-testid="stButton"] > button {
    background: linear-gradient(110deg, var(--aegean), #1479b5, var(--aegean)) !important; background-size:200% 100% !important;
    animation: ctaflow 5s linear infinite, ctapulse 2.8s ease-in-out infinite;
}
div.st-key-cta div[data-testid="stButton"] > button:hover {
    background: linear-gradient(110deg, var(--aegean-d), var(--aegean), var(--aegean-d)) !important; background-size:200% 100% !important;
}
div.st-key-cta div[data-testid="stButton"] > button::before { content:""; position:absolute; top:0; bottom:0; left:-60%; width:40%; pointer-events:none;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.38), transparent); transform: skewX(-20deg); animation: sweep 3.4s ease-in-out infinite; }
div.st-key-cta div[data-testid="stButton"] > button::after { content:"✈"; position:absolute; right:-34px; top:50%; transform:translateY(-50%); transition: right .4s cubic-bezier(.2,.7,.2,1); }
div.st-key-cta div[data-testid="stButton"] > button:hover::after { right:24px; }

/* ── Section headings ── */
.sec-head { animation: rise .7s backwards; }
.sec-title::after { content:""; display:block; height:3px; width:42px; margin-top:.45rem; border-radius:3px;
    background: linear-gradient(90deg, var(--aegean), var(--horizon)); transition: width .5s cubic-bezier(.2,.7,.2,1); }
.sec-head:hover .sec-title::after { width:110px; }

/* ── Destination tiles: 3D tilt (script) + glare ── */
.dest { transition: box-shadow .3s ease; will-change: transform; }
.dest:hover { box-shadow: 0 26px 44px -22px rgba(11,31,51,.7); border-color: var(--horizon); }
.dest::before { content:""; position:absolute; inset:0; z-index:1; pointer-events:none; opacity:0; transition: opacity .3s;
    background: radial-gradient(190px circle at var(--gx,50%) var(--gy,50%), rgba(255,255,255,.30), transparent 62%); }
.dest:hover::before { opacity:1; }
.dest:hover img { filter: saturate(1.2) contrast(1.05); }
.dest-name { transform: translateY(5px); transition: transform .35s cubic-bezier(.2,.7,.2,1); }
.dest:hover .dest-name { transform: translateY(-3px); }

/* ── How it works ── */
.how-item { position:relative; }
.how-item::before { content:""; position:absolute; top:-2px; left:0; width:100%; height:2px; transform:scaleX(0); transform-origin:left;
    background: linear-gradient(90deg, var(--aegean), var(--horizon)); transition: transform .7s cubic-bezier(.2,.7,.2,1); }
.how-item:hover::before { transform: scaleX(1); }
.fx-on .how-item.reveal.in:hover { transform: translateY(-5px); }
.how-num { display:inline-grid; place-items:center; width:32px; height:32px; border-radius:50%; background: var(--aegean-t); transition: background .3s, color .3s, transform .6s cubic-bezier(.2,.7,.2,1); }
.how-item:hover .how-num { background: var(--aegean); color:#fff; transform: rotate(360deg) scale(1.12); }
.fx-on .reveal.in.done { transition-delay: 0ms !important; }

/* ── Progress rail ── */
.rail-step { transition: color .3s; }
.rail-step.done .rail-dot { animation: pop .55s cubic-bezier(.2,.8,.3,1.2); }
.rail-step.done::after { transform-origin:left center; animation: growline .9s ease-out; }
.rail-step.active .rail-dot { background: var(--aegean-t); }
.rail-plane { animation: railfloat 1.8s ease-in-out infinite; filter: drop-shadow(0 4px 5px rgba(11,31,51,.3)); }

/* ── Agent output ── */
[data-testid="stStatusWidget"], [data-testid="stExpander"] { animation: rise .6s cubic-bezier(.2,.7,.2,1) backwards; transition: box-shadow .3s, transform .3s, border-color .3s; }
[data-testid="stStatusWidget"] { border-left: 4px solid var(--aegean) !important; }
[data-testid="stStatusWidget"]:hover, [data-testid="stExpander"]:hover { box-shadow: 0 16px 32px -22px rgba(11,31,51,.5); border-color: var(--aegean) !important; }
[data-testid="stExpander"] summary { transition: background .2s, padding-left .25s; }
[data-testid="stExpander"] summary:hover { background: var(--aegean-t) !important; padding-left: 1.1rem; }

/* ── Photo strip ── */
.stay { transition: box-shadow .3s ease; will-change: transform; }
.stay:hover { box-shadow: 0 22px 36px -20px rgba(11,31,51,.7); }
.stay::before { content:""; position:absolute; inset:0; z-index:1; pointer-events:none; opacity:0; transition: opacity .3s;
    background: radial-gradient(150px circle at var(--gx,50%) var(--gy,50%), rgba(255,255,255,.28), transparent 62%); }
.stay:hover::before { opacity:1; }
.stay-cap { transform: translateY(6px); transition: transform .35s cubic-bezier(.2,.7,.2,1); }
.stay:hover .stay-cap { transform: translateY(-2px); }

/* ── Run summary ── */
.summary { animation: rise .7s backwards; overflow:hidden; }
.summary-item { transition: background .3s; }
.summary-item:hover { background: var(--aegean-t); }
.summary-val.ok::before { content:""; display:inline-block; width:.45em; height:.45em; border-radius:50%; background: var(--lagoon); margin-right:.45rem; vertical-align:middle; animation: livepulse 1.6s ease-out infinite; }

/* ── Boarding pass ── */
.st-key-pass { transition: box-shadow .4s ease; }
.st-key-pass:hover { box-shadow: 0 44px 80px -38px rgba(11,31,51,.6); }
.pass-head { position:relative; overflow:hidden; }
.pass-head::after { content:""; position:absolute; top:0; bottom:0; left:0; width:22%; pointer-events:none;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.12), transparent); animation: sheen 6s ease-in-out infinite 1s; }
.pass-head::before { content:"READY TO BOOK"; position:absolute; right:210px; top:50%; margin-top:-18px; padding:.2rem .7rem; border:2px solid var(--horizon);
    border-radius:6px; color: var(--horizon); font-family: var(--display); font-weight:700; font-size:.78rem; letter-spacing:.12em; opacity:.92;
    transform: rotate(-14deg); animation: stamp .7s 1.1s cubic-bezier(.2,.8,.3,1) backwards; }
@media (max-width: 1000px) { .pass-head::before { display:none; } }
.pass-ref-val { animation: livepulse 2.4s ease-out infinite; border-radius:6px; padding:0 .3rem; }
.pass-field { animation: rise .6s backwards; }
.pass-field:nth-child(1) { animation-delay:.3s; } .pass-field:nth-child(2) { animation-delay:.42s; } .pass-field:nth-child(3) { animation-delay:.54s; }
.barcode { position:relative; overflow:hidden; }
.barcode::after { content:""; position:absolute; top:0; bottom:0; left:0; width:3px; background:#e5484d; box-shadow:0 0 10px #e5484d; animation: scan 2.2s ease-in-out infinite alternate; }

/* ── Download + save bar ── */
div[data-testid="stDownloadButton"] > button { transition: transform .2s, box-shadow .2s, background .2s; }
div[data-testid="stDownloadButton"] > button:hover { transform: translateY(-2px); box-shadow: 0 16px 28px -16px rgba(11,31,51,.75); }
.save-bar { border-left: 4px solid var(--lagoon); animation: rise .6s .2s backwards; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0b1f33, #123350 55%, #0b1f33) !important; background-size:100% 220%; animation: sbflow 14s ease-in-out infinite alternate; }
.sb-brand { background: linear-gradient(90deg, #fff 30%, var(--horizon) 50%, #fff 70%); background-size:200% 100%; -webkit-background-clip:text; background-clip:text;
    -webkit-text-fill-color:transparent; color:transparent; animation: shine 6s linear infinite; }
.sb-item { transition: padding-left .25s, color .25s, border-color .25s; animation: rise .5s backwards; }
.sb-item:hover { padding-left:.6rem; color:#fff; border-bottom-color: var(--horizon); }

/* alerts and bursts */
.stAlert { animation: shake .5s; }
.fx-burst { position:fixed; left:50%; top:45%; font-size:1.7rem; z-index:60; pointer-events:none; animation: burst 1.9s cubic-bezier(.15,.8,.3,1) forwards; }

@media (prefers-reduced-motion: reduce) {
    .hero .hero-title, .sb-brand { -webkit-text-fill-color: currentColor; background:none; color:#fff; }
    #fx-cursor, .fx-burst { display:none !important; }
}
"""

EXTRA_JS = r"""
(function () {
  var doc = document, win = window;
  var reduce = !!(win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var fine = !!(win.matchMedia && win.matchMedia('(pointer: fine)').matches);

  /* cursor glow + composer spotlight */
  var tx = 0, ty = 0, x = 0, y = 0, glow = null;
  if (fine && !reduce) {
    glow = doc.createElement('div'); glow.id = 'fx-cursor'; doc.body.appendChild(glow);
    (function loop() {
      x += (tx - x) * 0.12; y += (ty - y) * 0.12;
      glow.style.transform = 'translate3d(' + (x - 150) + 'px,' + (y - 150) + 'px,0)';
      win.requestAnimationFrame(loop);
    })();
  }
  doc.addEventListener('mousemove', function (e) {
    tx = e.clientX; ty = e.clientY;
    var c = doc.querySelector('.st-key-composer');
    if (c) { var r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); }
  }, { passive: true });

  /* button ripple */
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('div[data-testid="stButton"] > button, div[data-testid="stDownloadButton"] > button');
    if (!b) return;
    var r = b.getBoundingClientRect(), d = Math.max(r.width, r.height), s = doc.createElement('span');
    s.className = 'fx-rip'; s.style.width = s.style.height = d + 'px';
    s.style.left = (e.clientX - r.left - d / 2) + 'px'; s.style.top = (e.clientY - r.top - d / 2) + 'px';
    b.appendChild(s); setTimeout(function () { if (s.parentNode) s.remove(); }, 700);
  }, true);

  /* 3D tilt */
  function tilt(el, max) {
    if (reduce || el.getAttribute('data-tilt')) return;
    el.setAttribute('data-tilt', '1');
    el.addEventListener('mouseenter', function () { el.style.transition = 'transform .12s ease-out, opacity .7s ease, box-shadow .3s ease'; });
    el.addEventListener('mousemove', function (e) {
      var r = el.getBoundingClientRect(), px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
      el.style.transform = 'perspective(700px) rotateX(' + ((0.5 - py) * max) + 'deg) rotateY(' + ((px - 0.5) * max * 1.6) + 'deg) translateY(-4px)';
      el.style.setProperty('--gx', (px * 100) + '%'); el.style.setProperty('--gy', (py * 100) + '%');
    });
    el.addEventListener('mouseleave', function () { el.style.transform = ''; el.style.transition = ''; });
  }

  /* count-up numbers in the run summary */
  function count(el) {
    if (el.getAttribute('data-cnt')) return; el.setAttribute('data-cnt', '1');
    var n = parseInt(el.textContent, 10); if (isNaN(n) || n <= 0 || reduce) return;
    var t0 = null;
    (function step(t) { if (!t0) t0 = t; var p = Math.min(1, (t - t0) / 1000);
      el.textContent = Math.round(n * (1 - Math.pow(1 - p, 3))); if (p < 1) win.requestAnimationFrame(step); })(performance.now());
  }

  /* emoji burst when the plan is ready */
  function burst() {
    if (reduce) return;
    var em = ['✈️', '🌴', '☀️', '🧳', '🗺️', '⭐'];
    for (var i = 0; i < 28; i++) {
      var s = doc.createElement('span'); s.className = 'fx-burst'; s.textContent = em[i % em.length];
      var a = Math.random() * Math.PI * 2, d = 160 + Math.random() * 320;
      s.style.setProperty('--tx', Math.cos(a) * d + 'px'); s.style.setProperty('--ty', (Math.sin(a) * d - 80) + 'px');
      s.style.setProperty('--r', (Math.random() * 540 - 270) + 'deg'); s.style.animationDelay = (Math.random() * 0.25) + 's';
      doc.body.appendChild(s); (function (n) { setTimeout(function () { n.remove(); }, 2500); })(s);
    }
  }

  /* after a reveal finishes, drop its stagger delay so hover effects react instantly */
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { var t = e.target; setTimeout(function () { t.classList.add('done'); }, 1400); io.unobserve(t); } });
  }, { threshold: 0.1 });

  function scan() {
    doc.querySelectorAll('.reveal:not([data-d2])').forEach(function (el) { el.setAttribute('data-d2', '1'); io.observe(el); });
    doc.querySelectorAll('.dest').forEach(function (el) { tilt(el, 12); });
    doc.querySelectorAll('.stay').forEach(function (el) { tilt(el, 8); });
    doc.querySelectorAll('.summary-val:not(.ok)').forEach(count);
    var sm = doc.querySelector('.summary');
    if (sm && !sm.getAttribute('data-burst')) { sm.setAttribute('data-burst', '1'); burst(); }
  }
  var pending = false;
  new MutationObserver(function () {
    if (pending) return; pending = true;
    win.requestAnimationFrame(function () { pending = false; scan(); });
  }).observe(doc.body, { childList: true, subtree: true });
  scan();

  /* typewriter placeholder in the trip box */
  var PH = ['Plan a 7-day Japan trip under ₹2 lakhs…', 'Paris for 5 days with flights from Ahmedabad…',
            'Dubai weekend trip for 2 travellers…', 'Bali backpacking, 10 days, budget ₹1 lakh…'];
  var pi = 0, ci = 0, dir = 1, hold = 0;
  if (!reduce) setInterval(function () {
    var ta = doc.querySelector('.st-key-composer textarea');
    if (!ta || ta.value || doc.activeElement === ta) return;
    if (hold > 0) { hold--; return; }
    var s = PH[pi]; ci += dir;
    if (ci >= s.length) { ci = s.length; dir = -1; hold = 30; }
    else if (ci <= 0) { ci = 0; dir = 1; pi = (pi + 1) % PH.length; hold = 6; }
    ta.setAttribute('placeholder', s.slice(0, ci) + (ci < s.length ? '▍' : ''));
  }, 55);
})();
"""


def apply_effects() -> None:
    """Inject the extra CSS and the interaction script into the Streamlit page."""
    st.markdown(f"<style>{EXTRA_CSS}</style>", unsafe_allow_html=True)
    loader = (
        "<script>(function(){try{var p=window.parent;if(p.__fxExtraV1)return;"
        "var s=p.document.createElement('script');s.textContent=" + json.dumps(EXTRA_JS).replace("</", "<\\/") + ";"
        "p.document.head.appendChild(s);p.__fxExtraV1=true;}catch(e){}})();</script>"
    )
    components.html(loader, height=0)