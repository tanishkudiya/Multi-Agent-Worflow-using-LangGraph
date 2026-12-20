import os
import re
import json
import html
import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
from langchain_core.messages import HumanMessage
from main import app

try:  # make sure TAVILY_API_KEY from .env is available for the photo galleries
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

st.set_page_config(
    page_title="AI Travel Booking System",
    page_icon="✈️",
    layout="wide",
)

# ─────────────────────────────────────────────────────────────────────────────
# Design system
#   Ink #0b1f33 · Aegean #0f5d8c · Horizon #f2a541 · Paper #f3f6f9
#   Card #ffffff · Line #dbe3eb · Slate #5b6b7c · Lagoon #1f9d74
# Type: Sora (headings) + Figtree (body)
# Needs Streamlit >= 1.39 (st.container(key=...)).
# Keep .streamlit/config.toml next to this file for the light theme.
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;600;700&family=Figtree:wght@400;500;600;700&display=swap');

:root {
    --ink:#0b1f33; --ink2:#16314d; --aegean:#0f5d8c; --aegean-d:#0a4a70; --aegean-t:#eaf3f9;
    --horizon:#f2a541; --paper:#f3f6f9; --card:#ffffff; --line:#dbe3eb; --line2:#c9d4df;
    --slate:#5b6b7c; --soft:#8a98a8; --lagoon:#1f9d74;
    --display:'Sora', 'Figtree', sans-serif; --body:'Figtree', sans-serif;
}

html, body, .stApp, .stMarkdown, button, input, textarea, label { font-family: var(--body); }
.stApp { background: var(--paper); color: var(--ink); }
:where(.stMarkdown) p, :where(.stMarkdown) li { color: var(--ink); }
.block-container { max-width: 1120px; padding-top: 1.4rem; padding-bottom: 4rem; }

#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display:none !important; }
header[data-testid="stHeader"] { background: transparent !important; }
:focus-visible { outline: 2px solid var(--aegean) !important; outline-offset: 2px; }

/* The zero-height iframe that loads the scroll effects must not take space */
div[data-testid="stElementContainer"]:has(> iframe[height="0"]),
div[data-testid="element-container"]:has(> iframe[height="0"]) {
    position:absolute !important; width:0 !important; height:0 !important; overflow:hidden !important; margin:0 !important;
}

/* ══ Scroll effects (elements are created by the injected script) ══ */
#fx-flight { position:fixed; inset:0; pointer-events:none; z-index:40; }
#fx-bar { position:absolute; top:0; left:0; height:3px; width:0; background: linear-gradient(90deg, var(--aegean), var(--horizon)); }
#fx-svg { position:absolute; inset:0; width:100%; height:100%; overflow:visible; }
#fx-bg { fill:none; stroke:rgba(15,93,140,0.28); stroke-width:2; stroke-dasharray:3 9; stroke-linecap:round; }
#fx-trail { fill:none; stroke:var(--aegean); stroke-width:2.5; stroke-linecap:round; opacity:.55; }
#fx-plane { position:absolute; left:0; top:0; width:34px; height:34px; margin:-17px 0 0 -17px; color:var(--aegean);
    filter: drop-shadow(0 6px 8px rgba(11,31,51,0.28)); will-change: transform; }
#fx-plane svg { width:100%; height:100%; display:block; }
@media (max-width: 900px) { #fx-svg, #fx-plane { display:none; } }

.fx-on .reveal { opacity:0; transform: translateY(26px);
    transition: opacity .7s ease var(--d,0ms), transform .7s cubic-bezier(.2,.7,.2,1) var(--d,0ms); }
.fx-on .reveal.in { opacity:1; transform:none; }
.fx-on .st-key-pass { opacity:0; transform: translateY(34px) scale(.985);
    transition: opacity .8s ease, transform .8s cubic-bezier(.2,.7,.2,1); }
.fx-on .st-key-pass.in { opacity:1; transform:none; }

/* ── Hero: crossfading destinations ── */
.hero { position:relative; overflow:hidden; border-radius:24px; min-height:420px; background: var(--ink); }
.hero-bg { position:absolute; inset:-8% 0; z-index:0; will-change: transform; }
.hero-bg img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:0;
    animation-name:hslide; animation-iteration-count:infinite; animation-timing-function:linear; }
.hero::before {
    content:""; position:absolute; inset:0; z-index:1;
    background: linear-gradient(90deg, rgba(11,31,51,0.94) 0%, rgba(11,31,51,0.72) 48%, rgba(11,31,51,0.1) 100%);
}
.hero-body { position:relative; z-index:2; padding: 3.6rem 3.4rem 8rem; max-width: 680px; }
.hero .hero-brand { font-family: var(--display); font-weight:600; font-size:.95rem; color:#c9d6e3; margin-bottom: 1.6rem; display:flex; align-items:center; gap:.5rem; }
.hero .hero-title { font-family: var(--display); font-weight:700; color:#fff; font-size: clamp(2rem, 4.4vw, 3.3rem); line-height:1.1; letter-spacing:-0.025em; margin:0 0 .9rem; }
.hero .hero-stop { font-family: var(--display); font-weight:600; font-size: clamp(1.1rem, 2vw, 1.45rem); color:#c9d6e3; margin: 0 0 1.1rem; }
.hero .rotor { display:inline-block; position:relative; height:1.5em; min-width:6.5em; vertical-align:bottom; }
.hero .rotor b { position:absolute; left:.2em; top:0; opacity:0; color: var(--horizon); font-weight:700;
    animation-name:hword; animation-iteration-count:infinite; animation-timing-function:ease; }
.hero .hero-sub { color:#c9d6e3; font-size:1.06rem; line-height:1.65; max-width: 500px; margin:0; }

/* ── Composer ── */
.st-key-composer {
    position: relative; z-index: 5;
    background: var(--card); border: 1px solid var(--line); border-radius: 20px;
    padding: 1.7rem 1.8rem 1.8rem; margin: -5.5rem 1.6rem 0;
    box-shadow: 0 28px 60px -30px rgba(11,31,51,0.45);
}
.composer-title { font-family: var(--display); font-weight:600; font-size:1.3rem; color: var(--ink); margin:0 0 .2rem; }
.composer-hint  { color: var(--slate); font-size:.95rem; margin:0 0 1rem; }

.stTextArea [data-baseweb="textarea"], .stTextArea [data-baseweb="base-input"] {
    background:#f7f9fb !important; border:1px solid var(--line) !important; border-radius:12px !important;
}
.stTextArea [data-baseweb="textarea"]:focus-within { border-color: var(--aegean) !important; box-shadow: 0 0 0 3px rgba(15,93,140,0.15) !important; }
.stTextArea textarea {
    background: transparent !important; color: var(--ink) !important; font-size:1rem !important;
    padding:.9rem 1rem !important; resize:none !important; -webkit-text-fill-color: var(--ink) !important;
}
.stTextArea textarea::placeholder { color:#8a98a8 !important; -webkit-text-fill-color:#8a98a8 !important; }

div[data-testid="stButton"] > button {
    background: var(--card) !important; color: var(--slate) !important;
    border: 1px solid var(--line) !important; border-radius: 999px !important;
    font-size:.86rem !important; font-weight:500 !important; padding:.35rem .9rem !important;
    width:100% !important; transition: background .15s, color .15s, border-color .15s, transform .15s;
}
div[data-testid="stButton"] > button:hover { background: var(--aegean-t) !important; color: var(--aegean) !important; border-color: var(--aegean) !important; transform: translateY(-1px); }

div.st-key-cta div[data-testid="stButton"] > button {
    background: var(--aegean) !important; color:#fff !important; border:1px solid var(--aegean) !important;
    border-radius: 12px !important; padding: .9rem 1.5rem !important; font-size:1.05rem !important; font-weight:600 !important;
    box-shadow: 0 12px 28px -14px rgba(15,93,140,0.8) !important;
}
div.st-key-cta div[data-testid="stButton"] > button:hover { background: var(--aegean-d) !important; border-color: var(--aegean-d) !important; color:#fff !important; transform: translateY(-2px); }

/* ── Section headings ── */
.sec-head { margin: 2.6rem 0 1rem; }
.sec-head.tight { margin: 1.6rem 0 .6rem; }
.sec-title { font-family: var(--display); font-weight:600; font-size:1.4rem; color: var(--ink); letter-spacing:-0.01em; }
.sec-sub { color: var(--slate); font-size:.95rem; margin-top:.2rem; }

/* ── Destination tiles ── */
.dest { position:relative; height:140px; border-radius:14px; overflow:hidden; border:1px solid var(--line); background: var(--ink); cursor:pointer; }
.dest img { width:100%; height:100%; object-fit:cover; display:block; transition: transform .6s ease; }
.dest:hover img { transform: scale(1.09); }
.dest::after { content:""; position:absolute; inset:0; background: linear-gradient(180deg, transparent 40%, rgba(11,31,51,0.88) 100%); }
.dest-name { position:absolute; z-index:2; left:12px; right:12px; bottom:10px; font-family: var(--display); font-weight:600; font-size:1rem; color:#fff; }
.dest-name small { display:block; font-family: var(--body); font-weight:500; font-size:.78rem; color:#d7e2ec; }

/* ── How it works ── */
.how { display:grid; grid-template-columns: repeat(4, 1fr); gap: 1.4rem; margin-top:.4rem; }
.how-item { border-top: 2px solid var(--line2); padding-top: .9rem; }
.how-num { font-family: var(--display); font-weight:700; color: var(--aegean); font-size:.95rem; }
.how-name { font-family: var(--display); font-weight:600; color: var(--ink); margin:.25rem 0 .2rem; font-size:1.02rem; }
.how-text { color: var(--slate); font-size:.92rem; line-height:1.55; }

/* ── Progress rail with a plane that moves along it ── */
.rail { position:relative; display:grid; grid-template-columns: repeat(4, 1fr); margin: .6rem 0 1.4rem; padding-top:1.7rem; }
.rail-plane { position:absolute; top:0; width:22px; height:22px; color: var(--aegean); transform: rotate(90deg);
    left: min(calc(var(--p, 0) * 100%), calc(100% - 22px)); transition: left 1s cubic-bezier(.2,.7,.2,1); }
.rail-step { position:relative; display:flex; align-items:center; gap:.65rem; color: var(--soft); font-weight:600; font-size:.95rem; padding-right: .6rem; }
.rail-step::after { content:""; position:absolute; top:50%; left:calc(28px + .65rem + 4.6rem); right:.4rem; height:2px; background: var(--line); transform: translateY(-50%); }
.rail-step:last-of-type::after { display:none; }
.rail-step.done::after { background: var(--aegean); }
.rail-dot { flex:none; width:28px; height:28px; border-radius:50%; display:grid; place-items:center; font-size:.8rem; background: var(--card); border:2px solid var(--line2); z-index:1; }
.rail-step.done { color: var(--ink); }
.rail-step.done .rail-dot { background: var(--lagoon); border-color: var(--lagoon); color:#fff; }
.rail-step.active { color: var(--ink); }
.rail-step.active .rail-dot { border-color: var(--aegean); color: var(--aegean); animation: pulse 1.4s ease-in-out infinite; }

/* ── Agent output ── */
[data-testid="stStatusWidget"], [data-testid="stExpander"] {
    background: var(--card) !important; border:1px solid var(--line) !important; border-radius:14px !important; margin-bottom:.7rem;
}
[data-testid="stExpander"] details, [data-testid="stExpander"] summary { background: transparent !important; }
[data-testid="stExpander"] summary p { font-weight:600; color: var(--ink) !important; }
[data-testid="stExpander"] *, [data-testid="stStatusWidget"] * { color: var(--ink); }
[data-testid="stExpander"] a, [data-testid="stStatusWidget"] a { color: var(--aegean) !important; }
[data-testid="stExpander"] hr { border-color: var(--line) !important; }

/* ── Photo filmstrip (hotels and sights) ── */
.film { display:flex; gap:14px; overflow-x:auto; padding:4px 2px 14px; scroll-snap-type:x proximity; cursor:grab; scrollbar-width:thin; margin-bottom:.4rem; }
.film.drag { cursor:grabbing; scroll-snap-type:none; }
.stay { flex:none; width:270px; height:188px; position:relative; border-radius:14px; overflow:hidden; scroll-snap-align:start; background: var(--ink); border:1px solid var(--line); }
.stay img { width:100%; height:100%; object-fit:cover; display:block; transition: transform .6s ease; -webkit-user-drag:none; user-select:none; }
.stay:hover img { transform: scale(1.08); }
.stay::after { content:""; position:absolute; inset:0; background: linear-gradient(180deg, transparent 45%, rgba(11,31,51,0.9) 100%); pointer-events:none; }
.stay-cap { position:absolute; z-index:2; left:12px; right:12px; bottom:10px; color:#fff; font-size:.85rem; font-weight:600; line-height:1.3;
    display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
.photo-note { color: var(--soft); font-size:.8rem; margin: 0 0 .6rem; }

/* ── Run summary ── */
.summary { display:flex; background: var(--card); border:1px solid var(--line); border-radius:14px; margin: 1.6rem 0 .4rem; }
.summary-item { flex:1; padding: 1rem 1.4rem; }
.summary-item + .summary-item { border-left: 1px solid var(--line); }
.summary-val { font-family: var(--display); font-weight:700; font-size:1.5rem; color: var(--ink); line-height:1.2; }
.summary-val.ok { color: var(--lagoon); }
.summary-lbl { color: var(--slate); font-size:.86rem; margin-top:.1rem; }

/* ── Boarding pass ── */
.st-key-pass {
    background: var(--card); border:1px solid var(--line); border-radius: 20px; overflow:hidden; gap: 0 !important;
    box-shadow: 0 34px 70px -38px rgba(11,31,51,0.5);
}
.pass-head { background: var(--ink); border-top: 5px solid var(--horizon); padding: 1.5rem 2rem 1.6rem; display:flex; justify-content:space-between; align-items:flex-start; gap:1.5rem; }
.pass-label { color:#9fb3c8; font-size:.82rem; margin-bottom:.35rem; }
.pass-route { font-family: var(--display); font-weight:600; color:#fff; font-size:1.3rem; line-height:1.35; max-width: 720px; }
.pass-ref { text-align:right; flex:none; }
.pass-ref-val { font-family: var(--display); font-weight:600; color: var(--horizon); font-size:1rem; }
.pass-fields { display:flex; gap:2.6rem; flex-wrap:wrap; padding: 1.1rem 2rem; background:#fff; border-bottom: 2px dashed var(--line2); position:relative; }
.pass-fields::before, .pass-fields::after { content:""; position:absolute; bottom:-12px; width:22px; height:22px; border-radius:50%; background: var(--paper); border:1px solid var(--line); }
.pass-fields::before { left:-12px; } .pass-fields::after { right:-12px; }
.pass-field span { display:block; font-size:.8rem; color: var(--slate); }
.pass-field b { font-size:1rem; color: var(--ink); font-weight:600; }

.st-key-passbody { padding: 1.8rem 2rem 1.2rem; }
.st-key-passbody [data-testid="stMarkdownContainer"] { max-width: 860px; }
.st-key-passbody .stMarkdown p, .st-key-passbody .stMarkdown li, .st-key-passbody .stMarkdown td, .st-key-passbody .stMarkdown th { color:#26384b !important; line-height:1.75; }
.st-key-passbody .stMarkdown h1, .st-key-passbody .stMarkdown h2, .st-key-passbody .stMarkdown h3, .st-key-passbody .stMarkdown h4 { color: var(--ink) !important; font-family: var(--display); letter-spacing:-0.01em; }
.st-key-passbody .stMarkdown a { color: var(--aegean) !important; }
.st-key-passbody .stMarkdown table { border-collapse:collapse; width:100%; }
.st-key-passbody .stMarkdown th { text-align:left; background:#f3f6f9; }
.st-key-passbody .stMarkdown th, .st-key-passbody .stMarkdown td { border-bottom:1px solid var(--line); padding:.55rem .7rem; }

.pass-foot { display:flex; align-items:center; justify-content:space-between; gap:1.5rem; padding: 1rem 2rem 1.3rem; background:#f7f9fb; border-top:1px solid var(--line); }
.pass-note { color: var(--slate); font-size:.86rem; max-width: 560px; line-height:1.5; }
.barcode { flex:none; width:170px; height:34px; opacity:.85;
    background: repeating-linear-gradient(90deg, var(--ink) 0 2px, transparent 2px 5px, var(--ink) 5px 6px, transparent 6px 9px, var(--ink) 9px 12px, transparent 12px 14px); }

/* ── Save bar + download ── */
.save-bar { background: var(--card); border:1px solid var(--line); border-radius:12px; padding:.8rem 1.1rem; color: var(--slate); font-size:.9rem; }
.save-bar code { background: var(--aegean-t) !important; color: var(--aegean-d) !important; padding:.1em .45em; border-radius:6px; }
div[data-testid="stDownloadButton"] > button { background: var(--ink) !important; color:#fff !important; border:1px solid var(--ink) !important; border-radius:12px !important; font-weight:600 !important; }
div[data-testid="stDownloadButton"] > button:hover { background: var(--ink2) !important; border-color: var(--ink2) !important; }
div[data-testid="stDownloadButton"] > button * { color:#fff !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] { background: var(--ink) !important; border-right: none !important; }
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span, section[data-testid="stSidebar"] label { color:#c9d6e3 !important; }
section[data-testid="stSidebar"] hr { border-color:#27415c !important; }
.sb-brand { font-family: var(--display); font-weight:700; font-size:1.25rem; color:#fff; margin:.3rem 0 .15rem; }
.sb-tag { color:#9fb3c8; font-size:.88rem; line-height:1.5; margin-bottom:.4rem; }
.sb-title { font-family: var(--display); color:#fff; font-weight:600; font-size:.92rem; margin: 1.6rem 0 .55rem; }
.sb-item { color:#c9d6e3; font-size:.88rem; padding:.45rem 0; border-bottom:1px solid #1d3550; }
.sb-item small { display:block; color:#7f94a9; font-size:.78rem; }
.sb-empty { color:#7f94a9; font-size:.86rem; line-height:1.5; }
.stTextInput [data-baseweb="input"], .stTextInput [data-baseweb="base-input"] { background: var(--ink2) !important; border:1px solid #2c4966 !important; border-radius:10px !important; }
.stTextInput input { background: transparent !important; color:#fff !important; -webkit-text-fill-color:#fff !important; }
.stTextInput [data-baseweb="input"]:focus-within { border-color: var(--horizon) !important; }
.st-key-composer .stTextInput [data-baseweb="input"], .st-key-composer .stTextInput [data-baseweb="base-input"] { background:#f7f9fb !important; border:1px solid var(--line) !important; }
.st-key-composer .stTextInput input { color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important; }

.stAlert { border-radius:12px !important; }

@keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(15,93,140,0.4);} 50% { box-shadow: 0 0 0 7px rgba(15,93,140,0);} }

@media (max-width: 760px) {
    .hero-body { padding: 2.2rem 1.4rem 7rem; }
    .st-key-composer { margin: -5rem .4rem 0; padding: 1.2rem; }
    .rail, .how { grid-template-columns: repeat(2, 1fr); row-gap: 1rem; }
    .rail-step::after { display:none; }
    .summary { flex-direction:column; }
    .summary-item + .summary-item { border-left:none; border-top:1px solid var(--line); }
    .pass-head, .pass-foot { flex-direction:column; align-items:flex-start; }
    .pass-ref { text-align:left; }
    .stay { width:220px; height:158px; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation:none !important; transition:none !important; }
    .hero-bg img:first-child, .hero .rotor b:first-child { opacity:1 !important; }
}
</style>
""", unsafe_allow_html=True)

# ── Scroll effects ────────────────────────────────────────────────────────────
# Streamlit cannot run scripts inside st.markdown, so a tiny zero-height component
# injects this script into the page. It adds: a plane that flies up as you scroll,
# a scroll progress bar, hero parallax, reveal-on-scroll, click-to-pick destination
# tiles, drag-to-scroll photo strips and a fallback for broken photos.
FX_JS = r"""
(function () {
  var doc = document, win = window;
  var old = doc.getElementById('fx-flight'); if (old) old.remove();
  var reduce = !!(win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (!reduce) doc.documentElement.classList.add('fx-on');

  var PLANE = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>';
  var wrap = doc.createElement('div');
  wrap.id = 'fx-flight';
  wrap.innerHTML = '<div id="fx-bar"></div><svg id="fx-svg"><path id="fx-bg"/><path id="fx-trail"/></svg><div id="fx-plane">' + PLANE + '</div>';
  doc.body.appendChild(wrap);

  var svg = doc.getElementById('fx-svg'), bgPath = doc.getElementById('fx-bg'), trail = doc.getElementById('fx-trail');
  var plane = doc.getElementById('fx-plane'), bar = doc.getElementById('fx-bar');
  var len = 1;

  function layout() {
    var W = win.innerWidth, H = win.innerHeight;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    var d = 'M' + (W - 46) + ' ' + (H - 40) + ' C ' + (W - 190) + ' ' + (H * 0.72) + ', ' + (W - 10) + ' ' + (H * 0.38) + ', ' + (W - 60) + ' 70';
    bgPath.setAttribute('d', d); trail.setAttribute('d', d);
    len = trail.getTotalLength() || 1;
    trail.style.strokeDasharray = len;
  }

  function scroller() {
    var sel = ['[data-testid="stMain"]', 'section.main', '[data-testid="stAppViewContainer"]'];
    for (var i = 0; i < sel.length; i++) {
      var el = doc.querySelector(sel[i]);
      if (el && el.scrollHeight > el.clientHeight + 2) return el;
    }
    return doc.scrollingElement || doc.documentElement;
  }

  function update() {
    var s = scroller();
    var max = Math.max(1, s.scrollHeight - s.clientHeight);
    var top = s.scrollTop || 0;
    var p = Math.min(1, Math.max(0, top / max));
    bar.style.width = (p * 100) + '%';
    if (!reduce) {
      var a = len * p, b = Math.min(len, a + 3), a2 = Math.max(0, b - 3);
      var pt = trail.getPointAtLength(a);
      var p1 = trail.getPointAtLength(a2), p2 = trail.getPointAtLength(b);
      var ang = Math.atan2(p2.y - p1.y, p2.x - p1.x) * 180 / Math.PI;
      plane.style.transform = 'translate(' + pt.x + 'px,' + pt.y + 'px) rotate(' + (ang + 90) + 'deg) scale(' + (0.85 + 0.35 * p) + ')';
      trail.style.strokeDashoffset = len * (1 - p);
      var hb = doc.querySelector('.hero-bg');
      if (hb) hb.style.transform = 'translate3d(0,' + Math.min(top * 0.2, 28) + 'px,0)';
    }
  }

  var ticking = false;
  function req() { if (!ticking) { ticking = true; win.requestAnimationFrame(function () { ticking = false; update(); }); } }
  doc.addEventListener('scroll', req, true);
  win.addEventListener('resize', function () { layout(); req(); });
  layout(); update();

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: 0.1 });

  function scan() {
    doc.querySelectorAll('.reveal:not(.in), .st-key-pass:not(.in)').forEach(function (el) {
      if (el.getAttribute('data-fx')) return;
      el.setAttribute('data-fx', '1'); io.observe(el);
    });
    doc.querySelectorAll('.stay img').forEach(function (img) {
      if (img.getAttribute('data-err')) return;
      img.setAttribute('data-err', '1');
      var hide = function () { var t = img.closest('.stay'); if (t) t.style.display = 'none'; };
      img.addEventListener('error', hide);
      if (img.complete && img.naturalWidth === 0) hide();
    });
    doc.querySelectorAll('.dest').forEach(function (d) {
      if (d.getAttribute('data-click')) return;
      d.setAttribute('data-click', '1');
      d.addEventListener('click', function () {
        var col = d.closest('[data-testid="stColumn"]') || d.closest('[data-testid="column"]');
        var b = col && col.querySelector('button');
        if (b) b.click();
      });
    });
    doc.querySelectorAll('.film').forEach(function (f) {
      if (f.getAttribute('data-drag')) return;
      f.setAttribute('data-drag', '1');
      var down = false, x0 = 0, sl = 0;
      f.addEventListener('mousedown', function (e) { down = true; x0 = e.pageX; sl = f.scrollLeft; f.classList.add('drag'); });
      win.addEventListener('mouseup', function () { down = false; f.classList.remove('drag'); });
      f.addEventListener('mousemove', function (e) { if (!down) return; e.preventDefault(); f.scrollLeft = sl - (e.pageX - x0); });
    });
    req();
  }

  var pending = false;
  new MutationObserver(function () {
    if (pending) return; pending = true;
    win.requestAnimationFrame(function () { pending = false; scan(); });
  }).observe(doc.body, { childList: true, subtree: true });
  scan();
})();
"""

_loader = (
    "<script>(function(){try{var p=window.parent;if(p.__fxTravelLoaded)return;"
    "var s=p.document.createElement('script');s.textContent=" + json.dumps(FX_JS).replace("</", "<\\/") + ";"
    "p.document.head.appendChild(s);p.__fxTravelLoaded=true;}catch(e){}})();</script>"
)
components.html(_loader, height=0)
from ui_effects import apply_effects
apply_effects()

# ── Data ──────────────────────────────────────────────────────────────────────
DESTINATIONS = [
    ("Tokyo",   "Japan",    "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=500&q=75"),
    ("Paris",   "France",   "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=500&q=75"),
    ("Bangkok", "Thailand", "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=500&q=75"),
    ("Rome",    "Italy",    "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=500&q=75"),
    ("Dubai",   "UAE",      "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=500&q=75"),
]
BUILDER_DESTINATIONS = ["Tokyo", "Paris", "Bangkok", "Rome", "Dubai", "Bali", "Singapore", "London",
                        "Istanbul", "Maldives", "Goa", "Jaipur", "Manali", "Kerala"]
KNOWN_PLACES = ["Tokyo", "Kyoto", "Osaka", "Japan", "Paris", "France", "Bangkok", "Phuket", "Thailand", "Rome",
                "Italy", "Dubai", "Abu Dhabi", "UAE", "Bali", "Singapore", "Maldives", "London", "New York",
                "Istanbul", "Goa", "Jaipur", "Udaipur", "Manali", "Shimla", "Kashmir", "Kerala", "Switzerland",
                "Seoul", "Hong Kong", "Sydney", "Vietnam", "Barcelona", "Amsterdam", "Prague", "Cape Town"]

# ── State helpers ─────────────────────────────────────────────────────────────
if "user_query" not in st.session_state:
    st.session_state.user_query = ""


def set_query(text: str):
    st.session_state.user_query = text


def fmt_budget(x: int) -> str:
    if x < 100000:
        return f"₹{x:,}"
    lakhs = x / 100000
    return f"₹{lakhs:g} lakh" + ("s" if lakhs > 1 else "")


def build_query():
    s = st.session_state
    pax = int(s.b_pax)
    st.session_state.user_query = (
        f"Plan a complete {s.b_days}-day {s.b_dest} trip for {pax} traveller{'s' if pax > 1 else ''} "
        f"including flights from {s.b_from}, hotels and sightseeing under {fmt_budget(int(s.b_budget))}"
    )


def detect_destination(text: str):
    low = text.lower()
    hits = [(low.find(p.lower()), p) for p in KNOWN_PLACES if p.lower() in low]
    return min(hits)[1] if hits else None


@st.cache_data(show_spinner=False, ttl=3600)
def fetch_images(query: str, limit: int = 8):
    """Image search through Tavily. Returns [(url, caption)]; empty if the key or package is missing."""
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        return []
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=key)
        try:
            res = client.search(query=query, search_depth="basic", max_results=3,
                                include_images=True, include_image_descriptions=True)
        except TypeError:
            res = client.search(query=query, search_depth="basic", max_results=3, include_images=True)
    except Exception:
        return []
    out = []
    for im in res.get("images", []):
        if isinstance(im, dict):
            url, cap = im.get("url"), (im.get("description") or "")
        else:
            url, cap = im, ""
        if url and str(url).startswith("http"):
            out.append((url, cap.strip()))
    return out[:limit]


def render_gallery(title: str, sub: str, imgs, fallback_caption: str):
    if not imgs:
        return
    tiles = "".join(
        f'<div class="stay reveal" style="--d:{min(i, 6) * 70}ms">'
        f'<img src="{html.escape(u)}" alt="{html.escape(c or fallback_caption)}" loading="lazy" referrerpolicy="no-referrer"/>'
        f'<div class="stay-cap">{html.escape((c or fallback_caption)[:90])}</div></div>'
        for i, (u, c) in enumerate(imgs)
    )
    st.markdown(
        f"<div class='sec-head tight'><div class='sec-title'>{html.escape(title)}</div>"
        f"<div class='sec-sub'>{html.escape(sub)}</div></div>"
        f"<div class='film'>{tiles}</div>"
        "<div class='photo-note'>Photos come from a web search and are only for inspiration.</div>",
        unsafe_allow_html=True,
    )


SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "travel_plans")


def recent_plans(limit: int = 4):
    if not os.path.isdir(SAVE_DIR):
        return []
    files = sorted((f for f in os.listdir(SAVE_DIR) if f.endswith(".md")), reverse=True)[:limit]
    out = []
    for f in files:
        try:
            stamp = datetime.strptime(f.replace("travel_plan_", "").replace(".md", ""), "%Y%m%d_%H%M%S")
            out.append((f, stamp.strftime("%d %b %Y, %H:%M")))
        except ValueError:
            out.append((f, ""))
    return out


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<div class='sb-brand'>AI Travel Planner</div>"
        "<div class='sb-tag'>Flights, hotels and a day-by-day itinerary from a single request.</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    thread_id = st.text_input(
        "User ID", value="Tanishk Udiya",
        help="Your session ID. It keeps your travel history across requests.",
    )
    celebrate = st.toggle("Celebrate when the plan is ready", value=True)

    st.markdown("<div class='sb-title'>Recent plans</div>", unsafe_allow_html=True)
    plans = recent_plans()
    if plans:
        for fname, when in plans:
            st.markdown(f"<div class='sb-item'>{html.escape(fname)}<small>{when}</small></div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='sb-empty'>Plans you generate are saved here.</div>", unsafe_allow_html=True)

    st.markdown("<div class='sb-title'>Built with</div>", unsafe_allow_html=True)
    for tech in ["LangGraph", "Groq, LLaMA 3.3 70B", "PostgreSQL", "Tavily Search", "AviationStack"]:
        st.markdown(f"<div class='sb-item'>{tech}</div>", unsafe_allow_html=True)

# ── Hero: destinations crossfade while "Next stop" changes ───────────────────
N = len(DESTINATIONS)
STEP = 5
TOTAL = N * STEP
PCT = 100.0 / N


def _p(x: float) -> str:
    return ("%.2f" % x).rstrip("0").rstrip(".")


hero_kf = (
    "@keyframes hslide{0%{opacity:0;transform:scale(1.1)}" + _p(PCT * 0.2) + "%{opacity:1}" + _p(PCT) +
    "%{opacity:1}" + _p(PCT * 1.2) + "%{opacity:0;transform:scale(1)}100%{opacity:0}}"
    "@keyframes hword{0%{opacity:0;transform:translateY(10px)}" + _p(PCT * 0.15) + "%{opacity:1;transform:none}" +
    _p(PCT * 0.9) + "%{opacity:1;transform:none}" + _p(PCT * 1.1) + "%{opacity:0;transform:translateY(-10px)}100%{opacity:0}}"
)
hero_imgs = "".join(
    f'<img src="{img.replace("w=500&q=75", "w=1600&q=80")}" alt="" '
    f'style="animation-duration:{TOTAL}s;animation-delay:{i * STEP}s"/>'
    for i, (_, _, img) in enumerate(DESTINATIONS)
)
hero_words = "".join(
    f'<b style="animation-duration:{TOTAL}s;animation-delay:{i * STEP}s">{html.escape(c)}</b>'
    for i, (c, _, _) in enumerate(DESTINATIONS)
)
st.markdown(f"""
<style>{hero_kf}</style>
<div class="hero">
    <div class="hero-bg">{hero_imgs}</div>
    <div class="hero-body">
        <div class="hero-brand">✈️&nbsp; AI Travel Planner</div>
        <div class="hero-title">Plan the whole trip in one request.</div>
        <div class="hero-stop">Next stop: <span class="rotor">{hero_words}</span></div>
        <p class="hero-sub">Describe where you want to go. Four AI agents compare flights, shortlist hotels and write your day-by-day itinerary.</p>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Composer ──────────────────────────────────────────────────────────────────
QUICK = ["7-day Japan under ₹2L", "Paris trip for 5 days", "Dubai weekend trip", "Bali backpacking 10 days"]

with st.container(key="composer"):
    st.markdown(
        "<p class='composer-title'>Where to next?</p>"
        "<p class='composer-hint'>Say where you're going, for how long and your budget, or start from an idea below.</p>",
        unsafe_allow_html=True,
    )

    st.text_area(
        "Trip description",
        key="user_query",
        placeholder="e.g. Plan a complete 7-day Japan trip including flights, hotels and sightseeing under ₹2 lakhs",
        height=110,
        label_visibility="collapsed",
    )

    qcols = st.columns(len(QUICK), gap="small")
    for qc, label in zip(qcols, QUICK):
        with qc:
            st.button(label, key=f"q_{label}", on_click=set_query, args=(label,))

    with st.expander("Prefer controls? Build your request"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.selectbox("Destination", BUILDER_DESTINATIONS, key="b_dest")
        with c2:
            st.text_input("Flying from", value="Ahmedabad", key="b_from")
        with c3:
            st.number_input("Travellers", min_value=1, max_value=10, value=2, step=1, key="b_pax")
        c4, c5 = st.columns(2)
        with c4:
            st.slider("Days", 2, 21, 5, key="b_days")
        with c5:
            st.select_slider("Budget", options=[50000, 75000, 100000, 150000, 200000, 300000, 500000],
                             value=150000, format_func=fmt_budget, key="b_budget")
        st.button("Write my request", key="b_go", on_click=build_query)

    st.markdown("<div style='height:.7rem'></div>", unsafe_allow_html=True)
    with st.container(key="cta"):
        generate = st.button("Generate travel plan", use_container_width=True)

user_query = st.session_state.user_query

# ── Destinations ──────────────────────────────────────────────────────────────
st.markdown(
    "<div class='sec-head'><div class='sec-title'>Popular from Ahmedabad</div>"
    "<div class='sec-sub'>Click a destination to fill in a 5-day trip with a ₹1.5 lakh budget.</div></div>",
    unsafe_allow_html=True,
)

dcols = st.columns(5, gap="small")
for i, (col, (city, country, img)) in enumerate(zip(dcols, DESTINATIONS)):
    with col:
        st.markdown(f"""
        <div class="dest reveal" style="--d:{i * 80}ms">
            <img src="{img}" alt="{html.escape(city)}" />
            <div class="dest-name">{html.escape(city)}<small>{html.escape(country)}</small></div>
        </div>
        """, unsafe_allow_html=True)
        st.button(
            f"Plan {city}", key=f"dest_{city}", on_click=set_query,
            args=(f"Plan a complete 5-day {city} trip including flights from Ahmedabad, hotels and sightseeing under ₹1.5 lakhs",),
        )

# ── Agent pipeline ────────────────────────────────────────────────────────────
AGENT_META = {
    "flight_agent":    "Flight agent",
    "hotel_agent":     "Hotel agent",
    "itinerary_agent": "Itinerary agent",
    "final_agent":     "Final agent",
}
STEPS = [("flight_agent", "Flights"), ("hotel_agent", "Hotels"),
         ("itinerary_agent", "Itinerary"), ("final_agent", "Final plan")]
HOW = [
    ("Flights",    "Compares routes and fares from your home airport."),
    ("Hotels",     "Shortlists stays that fit your budget and area."),
    ("Itinerary",  "Plans each day around what is worth seeing."),
    ("Final plan", "Combines everything into one plan you can download."),
]
PLANE_SVG = ('<svg class="rail-plane" viewBox="0 0 24 24" fill="currentColor"><path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 '
             '2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>')


def render_steps(done: set) -> str:
    out, active_set = [f'<div class="rail" style="--p:{len(done) / len(STEPS)}">{PLANE_SVG}'], False
    for i, (key, label) in enumerate(STEPS, start=1):
        if key in done:
            cls, mark = "done", "✓"
        elif not active_set:
            cls, mark, active_set = "active", str(i), True
        else:
            cls, mark = "", str(i)
        out.append(f'<div class="rail-step {cls}"><span class="rail-dot">{mark}</span>{label}</div>')
    out.append("</div>")
    return "".join(out)


if not generate:
    items = "".join(
        f"<div class='how-item reveal' style='--d:{i * 90}ms'><div class='how-num'>{i + 1}</div>"
        f"<div class='how-name'>{n}</div><div class='how-text'>{t}</div></div>"
        for i, (n, t) in enumerate(HOW)
    )
    st.markdown(
        "<div class='sec-head'><div class='sec-title'>How your plan is built</div>"
        "<div class='sec-sub'>Four agents work in order, and each result appears as soon as it is ready.</div></div>"
        f"<div class='how'>{items}</div>",
        unsafe_allow_html=True,
    )

if generate:
    if not user_query.strip():
        st.warning("Describe your trip first: where you're going, for how long and your budget.")
    else:
        config = {"configurable": {"thread_id": thread_id}}
        collected = {"flight_results": "", "hotel_results": "",
                     "itinerary": "", "final_response": "", "llm_calls": 0}
        dest = detect_destination(user_query)

        st.markdown(
            "<div class='sec-head'><div class='sec-title'>Your agents are working</div>"
            "<div class='sec-sub'>Each result appears as soon as that agent finishes.</div></div>",
            unsafe_allow_html=True,
        )

        done = set()
        stepper = st.empty()
        stepper.markdown(render_steps(done), unsafe_allow_html=True)

        try:
            for chunk in app.stream(
                {
                    "messages": [HumanMessage(content=user_query)],
                    "user_query": user_query,
                    "flight_results": "",
                    "hotel_results": "",
                    "itinerary": "",
                    "llm_calls": 0,
                },
                config=config,
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    label = AGENT_META.get(node_name, node_name)

                    with st.status(label, state="complete", expanded=True):
                        if node_name == "flight_agent":
                            text = state_update.get("flight_results", "")
                            collected["flight_results"] = text
                            st.markdown(text or "_No flight data returned._")

                        elif node_name == "hotel_agent":
                            text = state_update.get("hotel_results", "")
                            collected["hotel_results"] = text
                            st.markdown(text or "_No hotel data returned._")

                        elif node_name == "itinerary_agent":
                            text = state_update.get("itinerary", "")
                            collected["itinerary"] = text
                            st.markdown(text or "_No itinerary generated._")

                        elif node_name == "final_agent":
                            msgs = state_update.get("messages", [])
                            text = msgs[-1].content if msgs else ""
                            collected["final_response"] = text
                            st.markdown(text or "_No final response._")

                        collected["llm_calls"] = state_update.get("llm_calls", collected["llm_calls"])

                    # Photos appear right after the agent that found them
                    if node_name == "hotel_agent":
                        q = f"best hotels in {dest} exterior and room photos" if dest else f"{user_query} hotels"
                        with st.spinner("Finding hotel photos..."):
                            imgs = fetch_images(q)
                        render_gallery("Places you could stay", "Drag to browse the photos.", imgs,
                                       f"Hotel in {dest}" if dest else "Hotel")
                    elif node_name == "itinerary_agent":
                        q = f"{dest} famous tourist attractions landmarks" if dest else f"{user_query} attractions"
                        with st.spinner("Finding photos of the sights..."):
                            imgs = fetch_images(q)
                        render_gallery("What you will see", "Drag to browse the photos.", imgs,
                                       f"{dest} attraction" if dest else "Attraction")

                    done.add(node_name)
                    stepper.markdown(render_steps(done), unsafe_allow_html=True)
        except Exception as exc:
            st.error(f"The plan could not be completed: {exc}. Check your API keys and connection, then try again.")
            st.stop()

        st.toast("Your travel plan is ready.", icon="✈️")
        if celebrate:
            st.balloons()

        st.markdown(f"""
        <div class="summary">
            <div class="summary-item"><div class="summary-val">{len(done)}</div><div class="summary-lbl">Agents run</div></div>
            <div class="summary-item"><div class="summary-val">{collected['llm_calls']}</div><div class="summary-lbl">LLM calls</div></div>
            <div class="summary-item"><div class="summary-val ok">Ready</div><div class="summary-lbl">Your plan is complete</div></div>
        </div>
        """, unsafe_allow_html=True)

        now = datetime.now()

        if collected["final_response"]:
            st.markdown(
                "<div class='sec-head'><div class='sec-title'>Your travel plan</div>"
                "<div class='sec-sub'>Everything in one place, ready to book.</div></div>",
                unsafe_allow_html=True,
            )
            ref = "TP-" + now.strftime("%y%m%d-%H%M")
            query_label = html.escape(user_query[:140]) + ("…" if len(user_query) > 140 else "")
            with st.container(key="pass"):
                st.markdown(f"""
                <div class="pass-head">
                    <div>
                        <div class="pass-label">Trip request</div>
                        <div class="pass-route">{query_label}</div>
                    </div>
                    <div class="pass-ref">
                        <div class="pass-label">Reference</div>
                        <div class="pass-ref-val">{ref}</div>
                    </div>
                </div>
                <div class="pass-fields">
                    <div class="pass-field"><span>Traveller</span><b>{html.escape(thread_id)}</b></div>
                    <div class="pass-field"><span>Issued</span><b>{now.strftime("%d %b %Y, %H:%M")}</b></div>
                    <div class="pass-field"><span>Planned by</span><b>{len(done)} agents</b></div>
                </div>
                """, unsafe_allow_html=True)
                with st.container(key="passbody"):
                    st.markdown(collected["final_response"])
                st.markdown("""
                <div class="pass-foot">
                    <div class="pass-note">Fares, hotel rates and availability change often. Confirm details with the airline or hotel before you book.</div>
                    <div class="barcode"></div>
                </div>
                """, unsafe_allow_html=True)

        timestamp = now.strftime("%Y%m%d_%H%M%S")
        filename = f"travel_plan_{timestamp}.md"
        os.makedirs(SAVE_DIR, exist_ok=True)

        file_content = f"""# Travel Plan
**Query:** {user_query}
**Generated:** {now.strftime("%Y-%m-%d %H:%M:%S")}
**User ID:** {thread_id}

---

## Flight Information
{collected['flight_results'] or 'N/A'}

---

## Hotel Information
{collected['hotel_results'] or 'N/A'}

---

## Itinerary
{collected['itinerary'] or 'N/A'}

---

## Final Travel Plan
{collected['final_response'] or 'N/A'}

---
*LLM Calls: {collected['llm_calls']}*
"""
        with open(os.path.join(SAVE_DIR, filename), "w", encoding="utf-8") as f:
            f.write(file_content)

        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        dl_col, info_col = st.columns([1, 3])
        with dl_col:
            st.download_button("Download plan (.md)", data=file_content,
                               file_name=filename, mime="text/markdown",
                               use_container_width=True)
        with info_col:
            st.markdown(f"<div class='save-bar'>Saved automatically to <code>travel_plans/{filename}</code></div>",
                        unsafe_allow_html=True)