import re
import sys
import time
import tempfile
from pathlib import Path
sys.dont_write_bytecode = True
from datetime import datetime
from html import escape
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components
from bank_system.account_management      import AccountManagement
from bank_system.authentication_system   import AuthenticationSystem
from bank_system.banking_transactions    import BankingTransactions
from bank_system.admin_dashboard_reports import AdminDashboard
from bank_system.database                import load_accounts

st.set_page_config(page_title="SmartBank", page_icon=":material/account_balance:", layout="centered")

account_mgmt = AccountManagement()
auth_system  = AuthenticationSystem()
bank_trans   = BankingTransactions()
admin_dash   = AdminDashboard()

# ---------- SVG icons (24x24, stroke based) ----------
ICONS = {
    "bank":        '<path d="M3 21h18"/><path d="M5 21V10M9.5 21V10M14.5 21V10M19 21V10"/><path d="M12 3 2.5 9h19z"/>',
    "mail":        '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="m3.5 7.5 8.5 6 8.5-6"/>',
    "lock":        '<rect x="4" y="11" width="16" height="10" rx="2.5"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11"/>',
    "user":        '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "user-plus":   '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0"/><path d="M19 8v6M16 11h6"/>',
    "shield":      '<path d="M12 3 4.5 6v6c0 4.6 3.2 7.8 7.5 9 4.3-1.2 7.5-4.4 7.5-9V6z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    "arrow-right": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-left":  '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "arrow-down":  '<path d="M12 5v14M6 13l6 6 6-6"/>',
    "arrow-up":    '<path d="M12 19V5M6 11l6-6 6 6"/>',
    "phone":       '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    "pin":         '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "wallet":      '<rect x="3" y="6" width="18" height="14" rx="2.5"/><path d="M3 10h18M16 15h2"/><path d="M6 6l9-3 1.5 3"/>',
    "deposit":     '<rect x="3" y="10" width="18" height="10" rx="2.5"/><path d="M7 15h3M16 15h1"/><path d="M12 2.5v7.5M8.5 6.5 12 10l3.5-3.5"/>',
    "withdraw":    '<rect x="3" y="10" width="18" height="10" rx="2.5"/><path d="M7 15h3M16 15h1"/><path d="M12 10V2.5M8.5 6 12 2.5 15.5 6"/>',
    "dashboard":   '<rect x="3" y="3" width="7" height="9" rx="1.8"/><rect x="14" y="3" width="7" height="5" rx="1.8"/><rect x="14" y="12" width="7" height="9" rx="1.8"/><rect x="3" y="16" width="7" height="5" rx="1.8"/>',
    "edit":        '<path d="M4 20h4L19.5 8.5a2.1 2.1 0 0 0-4-4L4 16z"/>',
    "plus":        '<path d="M12 5v14M5 12h14"/>',
    "minus":       '<path d="M5 12h14"/>',
    "receipt":     '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "users":       '<circle cx="9" cy="8" r="3.5"/><path d="M2 20a7 7 0 0 1 14 0"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14a5 5 0 0 1 5 5"/>',
    "search":      '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "block":       '<circle cx="12" cy="12" r="9"/><path d="m5.7 5.7 12.6 12.6"/>',
    "chart":       '<path d="M4 20V4M4 20h16"/><path d="M8 16v-5M13 16V8M18 16v-3"/>',
    "logout":      '<path d="M9 4H5a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h4"/><path d="m16 8 4 4-4 4M20 12H9"/>',
    "sun":         '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon":        '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>',
    "moonfill":    '<path fill="#000" d="M20 14.5A8.500 8.500 0 0 1 9.5 4a9 9 0 1 0 10.500 10.500z"/>',
    "check":       '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "sparkle":     '<path d="M11 3l1.9 5.1L18 10l-5.1 1.9L11 17l-1.9-5.1L4 10l5.1-1.9z"/><path d="M19 14l.8 2.2L22 17l-2.2.8L19 20l-.8-2.2L16 17l2.2-.8z"/>',
    "calendar":    '<rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "swap":        '<path d="M4 8h14M14 4l4 4-4 4"/><path d="M20 16H6M10 12l-4 4 4 4"/>',
}


def svg(name, size=20):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def logo_svg(size=40):
    """SmartBank logo: glossy indigo badge, gold pediment, white columns."""
    i = size  # gradient ids are unique per size
    cols = "".join(f'<rect x="{x}" y="28" width="4.6" height="16" rx="2.3" fill="url(#cl{i})"/>'
                   for x in (16.5, 25.3, 34.1, 42.9))
    return (
        f'<svg class="mark" width="{size}" height="{size}" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="SmartBank">'
        f'<defs>'
        f'<linearGradient id="bg{i}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#312e81"/><stop offset=".5" stop-color="#5b3df5"/><stop offset="1" stop-color="#a78bfa"/></linearGradient>'
        f'<linearGradient id="gd{i}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="#fef3c7"/><stop offset=".5" stop-color="#fbbf24"/><stop offset="1" stop-color="#d97706"/></linearGradient>'
        f'<linearGradient id="cl{i}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#ddd6fe"/></linearGradient>'
        f'<radialGradient id="sh{i}" cx=".25" cy=".05" r=".9">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'</defs>'
        f'<rect width="64" height="64" rx="19" fill="url(#bg{i})"/>'
        f'<rect width="64" height="64" rx="19" fill="url(#sh{i})"/>'
        f'<rect x=".75" y=".75" width="62.5" height="62.5" rx="18.25" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.5"/>'
        f'<path d="M32 11 13.5 22.2c-1.2.7-.7 2.6.7 2.6h35.6c1.4 0 1.9-1.9.7-2.6z" fill="url(#gd{i})"/>'
        f'<circle cx="32" cy="19.3" r="2.5" fill="#4338ca"/>'
        + cols +
        f'<rect x="13" y="46.5" width="38" height="5" rx="2.5" fill="url(#gd{i})"/>'
        f'</svg>')


def icon_url(name, color):
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (color, ICONS[name]))
    return 'url("data:image/svg+xml,' + quote(s) + '")'


def slug(name):
    return re.sub(r"\W+", "_", name.lower()).strip("_")


PAGE_ICONS = {"profile": "user", "update_information": "edit", "deposit": "deposit", "withdraw": "withdraw",
              "transaction_history": "receipt", "change_password": "lock",
              "all_accounts": "users", "search_accounts": "search", "activate_block": "block", "reports": "chart"}
BTN_ICONS = ([(f"{p}_{s}", i) for p in ("customer_page", "admin_page") for s, i in PAGE_ICONS.items()]
             + [("logout", "logout"), ("back", "arrow-left"), ("qa_deposit", "deposit"), ("qa_withdraw", "withdraw"),
                ("qa_history", "receipt"), ("act_create", "user-plus"), ("act_admin", "shield"),
                ("theme_dark", "sun"), ("theme_light", "moon"),
                ("pf_edit", "edit"), ("pf_pass", "lock"), ("do_deposit", "deposit"), ("do_withdraw", "withdraw"),
                ("save_info", "check"), ("save_pw", "check")])
INPUT_ICONS = {"Email or phone number": "user", "Password": "lock", "Full name": "user", "Email": "mail",
               "Phone": "phone", "Address": "pin", "Username": "user",
               "Old password": "lock", "New password": "lock", "Confirm new password": "shield"}

THEMES = {
    False: "--bg:#f4f5fb;--card:#ffffff;--field:#f0f2fa;--text:#141a33;--muted:#5d6785;--line:#dfe3f1;--good:#047857;--bad:#be123c;--glow:#dcd6ff;--tile:rgba(91,61,245,.10);--err-bg:rgba(190,18,60,.08);--err-bd:rgba(190,18,60,.40);--ok-bg:rgba(4,120,87,.09);--ok-bd:rgba(4,120,87,.40);--warn-bg:rgba(180,83,9,.09);--warn-bd:rgba(180,83,9,.40);",
    True:  "--bg:#080620;--card:#12102e;--field:#1a1740;--text:#f1f0ff;--muted:#9a98c4;--line:#2b2760;--good:#34d399;--bad:#fb7185;--glow:#2a1f6e;--tile:rgba(139,124,248,.16);--err-bg:rgba(251,113,133,.14);--err-bd:rgba(251,113,133,.50);--ok-bg:rgba(52,211,153,.13);--ok-bd:rgba(52,211,153,.45);--warn-bg:rgba(251,191,36,.12);--warn-bd:rgba(251,191,36,.45);",
}
ACCENT = {False: "#5b3df5", True: "#a78bfa"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root {__VARS__ --brand:linear-gradient(135deg,#4338ca 0%,#6366f1 55%,#8b5cf6 100%);}
.stApp {background:radial-gradient(circle at 50% -10%,var(--glow),transparent 55%),var(--bg); color:var(--text);}
.stApp p, .stApp label, .stApp input, .stApp h1, .stApp .brand, .stApp .title {font-family:'Inter',sans-serif;}
.stApp label p, [data-testid="stMarkdownContainer"] p, [data-testid="stAlert"] p {color:var(--text);}
header[data-testid="stHeader"] {background:transparent; height:2.75rem;}
.stAppDeployButton, #MainMenu, footer {display:none;}
.stApp .block-container {max-width:760px; padding:2.75rem 1rem .5rem;}
.stApp .block-container:has(.st-key-authcard) {max-width:440px;}
.block-container [data-testid="stVerticalBlock"] {gap:.55rem;}
[data-testid="stElementContainer"]:has(style) {display:none;}
[data-testid="stSidebar"] {background:var(--card); border-right:1px solid var(--line);}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:.4rem;}

/* inputs */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"]
  {background:var(--field)!important; border:1px solid var(--line)!important; border-radius:12px!important; overflow:hidden; min-height:42px; height:42px;}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within {border-color:#7c6cf5!important; box-shadow:0 0 0 3px var(--tile);}
.stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"], .stApp input, .stApp [data-testid="stTextInput"] button, .stApp [data-testid="stNumberInput"] button
  {background-color:transparent!important; color:var(--text)!important; border:0!important;}
.stApp input {-webkit-text-fill-color:var(--text); min-height:40px; font-size:.9rem;}
.stApp input::placeholder {color:var(--muted); -webkit-text-fill-color:var(--muted); opacity:.7;}
[data-testid="stWidgetLabel"] {min-height:0; margin-bottom:2px;}
[data-testid="stWidgetLabel"] p {font-size:.76rem; font-weight:600;}
[data-testid="InputInstructions"] {display:none;}

/* buttons */
.stApp [data-testid="stElementContainer"]:has(.stButton), .stApp .stButton, .stApp .stButton > div, .stApp .stButton button {width:100%!important;}
.stApp .stButton button {min-height:42px; border-radius:12px; background:var(--card); color:var(--text); border:1px solid var(--line); display:flex; align-items:center; justify-content:center; gap:8px; padding:6px 12px;}
.stApp .stButton button p {color:inherit!important; font-weight:600; font-size:.88rem;}
.stApp .stButton button:hover {border-color:#7c66ff;}
.stApp .stButton button[kind="primary"] {background:var(--brand); color:#fff; border:0; box-shadow:0 8px 20px rgba(99,102,241,.35);}
.stApp .stButton button:focus-visible {outline:3px solid #f4b740;}
.stApp .stButton button:disabled {opacity:.45; cursor:not-allowed; box-shadow:none;}
__BTN__
.stApp [data-testid="stSidebar"] .stButton button {justify-content:flex-start; min-height:38px;}
.stApp [data-testid="stElementContainer"].st-key-back.st-key-back, .stApp .st-key-back .stButton, .stApp .st-key-back.st-key-back button {width:fit-content!important;}
.stApp .st-key-back.st-key-back button {background:transparent; border:0; min-height:28px; padding:0; color:var(--muted);}

/* centered "Create account" button */
.stApp .st-key-btn_create.st-key-btn_create {display:flex; justify-content:center; width:100%!important;}
.stApp .st-key-btn_create .stButton, .stApp .st-key-btn_create .stButton > div {width:auto!important;}
.stApp .st-key-btn_create .stButton button {width:auto!important; min-width:240px; padding:6px 36px;}

/* keep columns side by side on phones */
.block-container [data-testid="stHorizontalBlock"] {flex-wrap:nowrap; gap:.55rem;}
.block-container [data-testid="stHorizontalBlock"] > div {min-width:0!important; flex:1 1 0!important;}

/* theme icon button, top right */
[data-testid="stStatusWidget"] {display:none;}
.stApp [data-testid="stElementContainer"][class*="st-key-theme_"] {position:fixed; top:.6rem; right:1rem; z-index:999999; width:44px!important;}
.stApp [class*="st-key-theme_"] .stButton button {width:44px!important; height:44px!important; min-height:44px!important; padding:0; gap:0; border-radius:50%; background:var(--card); border:1px solid var(--line); color:#f5a524; box-shadow:0 6px 18px rgba(30,20,110,.25); transition:transform .25s ease, box-shadow .25s ease, border-color .25s ease;}
.stApp .st-key-theme_light .stButton button {color:#5b3df5;}
.stApp [class*="st-key-theme_"] .stButton button:hover {transform:rotate(20deg) scale(1.08); border-color:#8b5cf6; box-shadow:0 0 0 4px var(--tile),0 8px 22px rgba(99,102,241,.35);}
.stApp [class*="st-key-theme_"] .stButton button::before {width:20px; height:20px;}
.stApp [class*="st-key-theme_"] .stButton button > * {display:none;}

/* alerts (error / success / info / warning): readable in light and dark mode, compact so the page never needs a scroller */
[data-testid="stAlert"] {--a-bg:var(--tile); --a-bd:var(--line); --a-ic:var(--text);
  background:var(--a-bg)!important; border:1px solid var(--a-bd)!important; border-radius:12px!important; padding:.45rem .8rem!important; min-height:0!important;}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"])   {--a-bg:var(--err-bg);  --a-bd:var(--err-bd);  --a-ic:var(--bad);}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {--a-bg:var(--ok-bg);   --a-bd:var(--ok-bd);   --a-ic:var(--good);}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {--a-bg:var(--warn-bg); --a-bd:var(--warn-bd); --a-ic:#f5a524;}
[data-testid="stAlert"] > div, [data-testid="stAlert"] [data-baseweb="notification"], [data-testid="stAlertContainer"]
  {background:transparent!important; border:0!important; box-shadow:none!important; padding:0!important; min-height:0!important; color:var(--text)!important;}
[data-testid="stAlert"] p, [data-testid="stAlert"] [data-testid="stMarkdownContainer"] p {color:var(--text)!important; font-size:.84rem; font-weight:600; margin:0;}
[data-testid="stAlert"] svg {color:var(--a-ic)!important; fill:var(--a-ic)!important;}
/* error popup: floats near the top of the window, just below the top bar (takes no space in the card) and fades away after a few seconds */
[class*="st-key-toast_"] {
  position:fixed; top:4.8rem; left:50%; z-index:1000000; width:min(92vw,460px);
  background:var(--card); border-radius:12px; box-shadow:0 16px 44px rgba(0,0,0,.45);
  pointer-events:none; animation:toastlife 4.5s ease forwards;
}
[class*="st-key-toast_"] [data-testid="stAlert"] p {font-size:.9rem;}
@keyframes toastlife {
  0%   {opacity:0; transform:translate(-50%,-18px); visibility:visible;}
  8%   {opacity:1; transform:translate(-50%,0);}
  86%  {opacity:1; transform:translate(-50%,0);}
  100% {opacity:0; transform:translate(-50%,-10px); visibility:hidden;}
}
@media (prefers-reduced-motion:reduce) {[class*="st-key-toast_"] {animation-duration:4.5s;}}
@media (max-width:699px) {[class*="st-key-toast_"] {top:7.2rem;}}
@media (min-width:700px) and (min-height:900px) {[class*="st-key-toast_"] {top:8rem;}}

/* account-created congratulation panel */
.done-badge {width:76px; height:76px; margin:0 auto 14px; border-radius:50%; display:grid; place-items:center; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd); box-shadow:0 10px 30px rgba(16,185,129,.25);}
.done-badge svg {display:block;}
.done-msg {color:var(--muted); font-size:.9rem; margin-top:6px; line-height:1.5;}
.done-note {color:var(--muted); font-size:.78rem; margin-top:10px; opacity:.85;}
@media (min-width:700px) {.done-msg {font-size:1rem;} .done-note {font-size:.85rem;}}

/* auth card */
.st-key-authcard {background:var(--card); border:1px solid var(--line); border-radius:22px; padding:14px 20px 16px; box-shadow:0 20px 60px rgba(30,20,110,.3);}
.st-key-authcard input, .st-key-fcard input {background-repeat:no-repeat!important; background-position:12px center!important; background-size:16px!important; padding-left:38px!important;}
.topbar {display:flex; align-items:center; gap:10px; padding-bottom:10px; border-bottom:1px solid var(--line);}
.logo {width:34px; height:34px; display:grid; place-items:center; flex:none; background:none!important;}
.logo svg, .feats svg {display:block;}
.logo .mark {width:100%; height:100%; filter:drop-shadow(0 4px 8px rgba(99,102,241,.35));}
.brand {line-height:1.25;} .brand b {display:block; font-size:.95rem; color:var(--text);} .brand small {color:var(--muted); font-size:.68rem;}
.status {margin-left:auto; display:flex; align-items:center; gap:10px; padding:5px 6px 5px 13px; border-radius:999px; background:var(--field); border:1px solid var(--line); box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 6px 16px rgba(30,20,110,.16);}
.clock {display:flex; align-items:baseline; gap:4px; color:var(--text); font-size:.82rem; font-weight:700; letter-spacing:.06em; font-variant-numeric:tabular-nums; white-space:nowrap;}
.clock i {font-style:normal; font-size:.62rem; font-weight:600; color:var(--muted);}
.live {display:flex; align-items:center; gap:6px; padding:5px 9px; border-radius:999px; background:rgba(16,185,129,.13); border:1px solid rgba(16,185,129,.35); color:var(--good); font-size:.6rem; font-weight:800; letter-spacing:.12em; line-height:1;}
.live em {width:7px; height:7px; border-radius:50%; background:#10b981; animation:pulse 1.6s infinite;}
@keyframes pulse {0% {box-shadow:0 0 0 0 rgba(16,185,129,.65);} 70% {box-shadow:0 0 0 7px rgba(16,185,129,0);} 100% {box-shadow:0 0 0 0 rgba(16,185,129,0);}}
@media (prefers-reduced-motion:reduce) {.live em {animation:none;}}
.welcome {text-align:center; padding:8px 0 4px;}
.hero-logo {display:flex; justify-content:center; margin-bottom:12px;}
.hero-logo .mark {width:76px; height:76px; filter:drop-shadow(0 10px 20px rgba(99,102,241,.5));}
.title {display:flex; align-items:center; justify-content:center; gap:10px; flex-wrap:wrap; font-size:1.4rem; font-weight:800; line-height:1.25; color:var(--text);}
.title .mark {flex:none; filter:drop-shadow(0 6px 12px rgba(99,102,241,.4));}
.grad {background:linear-gradient(90deg,#8b7cf8,#e0a96d); -webkit-background-clip:text; background-clip:text; color:transparent;}
.stApp .welcome p {color:var(--muted); font-size:.8rem; margin:2px 0 0;}
.feats {display:flex; justify-content:space-between; gap:6px; padding-top:8px; border-top:1px solid var(--line);}
.feats span {display:flex; align-items:center; gap:4px; font-size:.66rem; color:var(--muted);} .feats svg {color:#f5a524;}

/* app pages */
.sidebrand {display:flex; align-items:center; gap:10px; font-weight:800; color:var(--text); margin:4px 0 22px 4px;}
.chip2 {display:flex; align-items:center; gap:8px; padding:8px 10px; border-radius:10px; background:var(--tile); color:var(--text); font-size:.82rem; font-weight:600;}
.hero {background:var(--brand); border-radius:16px; padding:14px 20px;}
.hero h1 {color:#fff; font-size:1.35rem; font-weight:800; padding:0; line-height:1.3;}
.stApp .hero p {color:#e3e6ff; margin:0; font-size:.82rem;}
.st-key-card, .st-key-fcard {background:var(--card); border:1px solid var(--line); border-radius:16px; padding:16px;}
.grid {display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px;}
.tile, .row {background:var(--card); border:1px solid var(--line); border-radius:12px; padding:8px 14px;}
.tile small, .row small {display:block; color:var(--muted); font-size:.72rem;}
.tile b, .row b {font-size:.9rem; overflow-wrap:anywhere;}
.money {background:var(--brand); color:#fff; border-radius:16px; padding:14px 20px; font-size:.8rem;}
.money b {display:block; font-size:1.7rem; font-weight:800;}
.row {display:flex; justify-content:space-between; gap:10px; font-size:.85rem;}
.right {text-align:right;}
.good {color:var(--good)!important; font-weight:700;} .bad {color:var(--bad)!important; font-weight:700;}

@media (max-width:520px) {
  .stApp .block-container {padding:2.75rem .6rem .5rem;}
  .st-key-authcard {padding:12px 14px;}
  .feats svg {display:none;}
  .stApp .stButton button p {font-size:.78rem;}
}
/* stop Streamlit's negative markdown margin from overlapping elements */
.stApp [data-testid="stMarkdownContainer"] {margin-bottom:0!important;}
.stApp [class*="st-key-act_"] button > * {width:auto!important; flex:0 0 auto!important;}

/* larger sizing on laptop and desktop screens */
@media (min-width:700px) {
  .stApp .block-container {max-width:900px; padding-top:2.75rem;}
  .stApp .block-container:has(.st-key-authcard) {max-width:560px;}
  .block-container [data-testid="stVerticalBlock"] {gap:.65rem;}
  .st-key-authcard {padding:18px 32px 20px;}
  .logo {width:40px; height:40px;}
  .brand b {font-size:1.1rem;} .brand small {font-size:.8rem;}
  .clock {font-size:.92rem;} .live {font-size:.66rem;}
  .title {font-size:1.85rem;}
  .stApp .welcome p {font-size:.95rem;}
  .stApp [data-testid="stWidgetLabel"] p {font-size:.9rem;}
  .stApp [data-testid="stTextInputRootElement"], .stApp [data-testid="stNumberInputContainer"] {height:48px; min-height:48px;}
  .stApp input {min-height:46px; font-size:1rem;}
  .stApp .stButton button {min-height:48px;}
  .stApp .stButton button p {font-size:1rem;}
  .feats {justify-content:space-around;} .feats span {font-size:.78rem;}
  .tile b, .row b, .row {font-size:1rem;}
  .money b {font-size:2.1rem;}
}
/* roomier login and admin cards on tall laptop and desktop windows */
@media (min-width:700px) and (min-height:760px) {
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) [data-testid="stVerticalBlock"] {gap:.85rem;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-authcard {padding:24px 38px 26px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) :is([data-testid="stTextInputRootElement"], .stButton button:not([kind="header"])) {min-height:52px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) [data-testid="stTextInputRootElement"] {height:52px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-back button {min-height:28px;}
}
@media (min-width:700px) and (min-height:900px) {
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) {max-width:600px; padding-top:5rem;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) [data-testid="stVerticalBlock"] {gap:1.1rem;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-authcard {padding:30px 44px 32px;}
  .hero-logo .mark {width:92px; height:92px;}
}
@media (max-width:699px) {.stApp .block-container:has(.st-key-authcard) {padding-top:3.75rem;}}
@media (max-width:420px) {.brand small {display:none;} .status {gap:6px; padding-left:9px;}}
/* only very short windows drop the extras */
@media (max-height:560px) {
  .stApp .welcome p {display:none;}
}

/* ---------- create-account screen: card fills the whole window height, no scrollbar ---------- */
.stApp .block-container:has(.st-key-f_name) {padding-top:1.5rem; padding-bottom:.5rem;}
.stApp .block-container:has(.st-key-f_name) .st-key-authcard {
  box-sizing:border-box;
  min-height:calc(100vh - 3.5rem);
  min-height:calc(100dvh - 3.5rem);
  justify-content:space-evenly;   /* spread the content so the extra height is used evenly */
}
.stApp .block-container:has(.st-key-f_name) .st-key-btn_create.st-key-btn_create {margin-top:.25rem;}
.stApp .block-container:has(.st-key-f_name) .st-key-back.st-key-back button {min-height:28px;}

@media (min-width:700px) {
  .stApp .block-container:has(.st-key-f_name) {max-width:760px;}
  .stApp .block-container:has(.st-key-f_name) [data-testid="stVerticalBlock"] {gap:.6rem;}
  .stApp .block-container:has(.st-key-f_name) [data-testid="stHorizontalBlock"] {gap:.9rem;}
  .stApp .block-container:has(.st-key-f_name) .st-key-authcard {padding:22px 40px 28px;}
  .stApp .block-container:has(.st-key-f_name) :is([data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"]) {height:52px; min-height:52px;}
  .stApp .block-container:has(.st-key-f_name) input {min-height:50px;}
  .stApp .block-container:has(.st-key-f_name) .stButton button {min-height:52px;}
  .stApp .block-container:has(.st-key-f_name) .st-key-back.st-key-back button {min-height:28px;}
  .stApp .block-container:has(.st-key-f_name) .title {font-size:1.9rem;}
}
@media (max-width:699px) {
  .stApp .block-container:has(.st-key-f_name) {padding-top:3.75rem;}
  .stApp .block-container:has(.st-key-f_name) .st-key-authcard {
    min-height:calc(100vh - 4.5rem);
    min-height:calc(100dvh - 4.5rem);
  }
  .block-container:has(.st-key-f_name) [data-testid="stHorizontalBlock"] {flex-wrap:wrap;}
  .block-container:has(.st-key-f_name) [data-testid="stHorizontalBlock"] > div {flex:1 1 100%!important;}
}

/* ---------- login and admin screens: card fills the whole window height (no scroll) ---------- */
.stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) {padding-top:1.5rem!important; padding-bottom:.5rem!important;}
.stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-authcard {
  box-sizing:border-box;
  min-height:calc(100vh - 3.5rem);
  min-height:calc(100dvh - 3.5rem);
  justify-content:space-evenly;   /* spread content so the extra height is used evenly */
}
@media (max-width:699px) {
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) {padding-top:3.75rem!important;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-authcard {
    min-height:calc(100vh - 4.75rem);
    min-height:calc(100dvh - 4.75rem);
  }
}

/* ---------- login and admin screens: compact sizing on short windows so everything fits ---------- */
@media (max-height:680px) {
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) {padding-top:1rem!important; padding-bottom:.25rem!important;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) [data-testid="stVerticalBlock"] {gap:.4rem;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-authcard {padding:12px 24px 12px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .hero-logo {margin-bottom:6px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .hero-logo .mark {width:56px; height:56px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .welcome {padding:4px 0 2px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .title {font-size:1.5rem;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .topbar {padding-bottom:6px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) [data-testid="stTextInputRootElement"] {height:44px; min-height:44px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) input {min-height:42px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .stButton button {min-height:44px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .st-key-back button {min-height:28px;}
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) .feats {padding-top:6px;}
}
@media (max-width:699px) and (max-height:680px) {
  .stApp .block-container:has(.st-key-authcard):not(:has(.st-key-f_name)) {padding-top:3.25rem!important;}
}
/* ---------- create-account screen: compact sizing on short desktop windows so everything fits ---------- */
@media (min-width:700px) and (max-height:680px) {
  .stApp .block-container:has(.st-key-f_name) {padding-top:1rem; padding-bottom:.25rem;}
  .stApp .block-container:has(.st-key-f_name) [data-testid="stVerticalBlock"] {gap:.4rem;}
  .stApp .block-container:has(.st-key-f_name) [data-testid="stHorizontalBlock"] {gap:.8rem;}
  .stApp .block-container:has(.st-key-f_name) .st-key-authcard {padding:12px 32px 12px;}
  .stApp .block-container:has(.st-key-f_name) :is([data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"]) {height:44px; min-height:44px;}
  .stApp .block-container:has(.st-key-f_name) input {min-height:42px;}
  .stApp .block-container:has(.st-key-f_name) .stButton button {min-height:44px;}
  .stApp .block-container:has(.st-key-f_name) .st-key-back.st-key-back button {min-height:28px;}
  .stApp .block-container:has(.st-key-f_name) .topbar {padding-bottom:6px;}
  .stApp .block-container:has(.st-key-f_name) .welcome {padding:2px 0 0;}
  .stApp .block-container:has(.st-key-f_name) .title {font-size:1.6rem;}
  .stApp .block-container:has(.st-key-f_name) .feats {padding-top:6px;}
}

/* lock vertical scrolling: login, admin sign-in and the congratulation panel on every screen size,
   create-account on laptop/desktop (on phones its stacked fields may be taller than the screen) */
@media (min-height:561px) {
  html:has(.st-key-authcard):not(:has(.st-key-f_name)),
  html:has(.st-key-authcard):not(:has(.st-key-f_name)) :is(body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main)
    {overflow:hidden!important;}
}
@media (min-width:700px) and (min-height:561px) {
  html:has(.st-key-f_name),
  html:has(.st-key-f_name) :is(body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main)
    {overflow:hidden!important;}
}

/* no visible scrollbars on login, create-account and admin login */
html:has(.st-key-authcard), html:has(.st-key-authcard) * {scrollbar-width:none!important; -ms-overflow-style:none!important;}
html:has(.st-key-authcard)::-webkit-scrollbar, html:has(.st-key-authcard) *::-webkit-scrollbar {display:none!important; width:0!important; height:0!important;}
html:has(.st-key-authcard), html:has(.st-key-authcard) :is(body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main) {overflow-x:hidden!important;}

/* ---------- premium dashboard ---------- */
.stApp .block-container:has(.nb-cards) {max-width:1100px; padding-top:1rem;}
.nb-head {display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;}
.nb-hi {font-size:1.45rem; font-weight:800; color:var(--text);}
.nb-sub {font-size:.82rem; color:var(--muted);}
.nb-badge {display:flex; align-items:center; gap:6px; padding:6px 14px; border-radius:999px; font-size:.78rem; font-weight:700; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.nb-badge.off {color:var(--bad); background:var(--err-bg); border-color:var(--err-bd);}
.nb-cards {display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr)); gap:14px; margin:6px 0;}
.nb-card {container-type:inline-size; position:relative; overflow:hidden; min-height:270px; box-sizing:border-box; padding:22px 24px; border-radius:20px; color:#fff; display:flex; flex-direction:column; justify-content:space-between; gap:12px; border:1px solid rgba(167,139,250,.45); box-shadow:0 18px 40px rgba(49,46,129,.35);}
.nb-bank {background:linear-gradient(135deg,#232a8f 0%,#4548b5 48%,#7c3aad 100%);}
.nb-info {background:linear-gradient(135deg,#17123f 0%,#2e1d73 60%,#21144f 100%);}
.nb-card::before, .nb-card::after {content:""; position:absolute; border-radius:50%; background:rgba(255,255,255,.07); pointer-events:none;}
.nb-card::before {width:190px; height:190px; top:-70px; right:-45px;}
.nb-card::after {width:150px; height:150px; bottom:-75px; left:-40px;}
.nb-card > div {position:relative; z-index:1;}
.nb-line {display:flex; align-items:center; gap:14px;}
.nb-between {justify-content:space-between;}
.nb-brand {display:flex; align-items:center; gap:8px; font-weight:800;}
.nb-label {font-size:.72rem; font-weight:600; color:rgba(255,255,255,.62);}
.nb-name {font-size:clamp(1.05rem,5.5cqw,1.4rem); font-weight:800; line-height:1.3; overflow-wrap:anywhere;}
.nb-money {font-size:clamp(1.5rem,7.5cqw,1.95rem); font-weight:800; line-height:1.2; white-space:nowrap;}
.nb-cur {font-size:.6em; font-weight:700; letter-spacing:.08em; margin-right:.3em; color:rgba(255,255,255,.72); vertical-align:.12em;}
.nb-num {font-size:clamp(1rem,5cqw,1.3rem); font-weight:700; letter-spacing:.1em; font-variant-numeric:tabular-nums; white-space:nowrap;}
.nb-chip {width:52px; height:42px; flex:none; display:block; filter:drop-shadow(0 4px 8px rgba(0,0,0,.35));}
.nb-circles {display:flex;} .nb-circles i {width:36px; height:36px; border-radius:50%; background:#f59e0b;} .nb-circles i + i {margin-left:-12px; background:#e11d48;}
.nb-avatar {width:48px; height:48px; flex:none; display:grid; place-items:center; border-radius:13px; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.18);}
.nb-status {margin-left:auto; padding:5px 12px; border-radius:999px; font-size:.74rem; font-weight:700; color:#6ee7b7; background:rgba(16,185,129,.18); border:1px solid rgba(52,211,153,.4); white-space:nowrap;}
.nb-status.off {color:#fda4af; background:rgba(244,63,94,.2); border-color:rgba(251,113,133,.5);}
.nb-foot {display:flex; flex-wrap:wrap; gap:18px; font-size:.82rem; color:rgba(255,255,255,.72);}
.nb-foot span {display:flex; align-items:center; gap:6px;}
.nb-section {font-weight:800; color:var(--text); margin-top:4px;}

/* quick action cards */
.stApp [class*="st-key-qa_"] .stButton button {--tone:#a78bfa; position:relative; min-height:118px; flex-direction:column; align-items:flex-start; justify-content:flex-start; gap:20px; padding:24px 14px 12px 26px; border-radius:16px; text-align:left;}
.stApp [class*="st-key-qa_"] .stButton button::before {width:20px; height:20px; background:var(--tone);}
.stApp [class*="st-key-qa_"] .stButton button::after {content:""; position:absolute; left:16px; top:14px; width:40px; height:40px; border-radius:11px; background:var(--tone); opacity:.16;}
.stApp [class*="st-key-qa_"] .stButton button > * {margin-left:-10px; text-align:left;}
.stApp [class*="st-key-qa_"] .stButton button p {text-align:left;}
.stApp [class*="st-key-qa_"] .stButton button p::after {display:block; font-size:.74rem; font-weight:500; color:var(--muted);}
.stApp .st-key-qa_deposit .stButton button {--tone:#10b981;}
.stApp .st-key-qa_withdraw .stButton button {--tone:#f43f5e;}
.stApp .st-key-qa_history .stButton button {--tone:#f59e0b;}
.stApp .st-key-qa_deposit button p::after {content:"Add money";}
.stApp .st-key-qa_withdraw button p::after {content:"Take out money";}
.stApp .st-key-qa_history button p::after {content:"All transactions";}

/* sidebar menu */
.nb-menu {font-size:.74rem; font-weight:700; color:var(--muted); margin:10px 0 2px 6px;}
.nb-sep {height:1px; background:var(--line); margin:.55rem 4px;}
.stApp [data-testid="stSidebar"] .stButton button {background:transparent; border:1px solid transparent; box-shadow:none; color:var(--muted); gap:12px; padding-left:14px;}
.stApp [data-testid="stSidebar"] .stButton button::before {width:18px; height:18px;}
.stApp [data-testid="stSidebar"] .stButton button > * {width:auto!important; flex:0 0 auto!important;}
.stApp [data-testid="stSidebar"] .stButton button:hover {background:var(--tile); color:var(--text);}
.stApp [data-testid="stSidebar"] .stButton button[kind="primary"] {background:var(--tile); border-color:rgba(124,102,255,.55); color:var(--text);}
.stApp [data-testid="stSidebar"] .st-key-logout .stButton button {background:var(--err-bg); border-color:var(--err-bd); color:var(--bad);}

/* ---------- fonts: Inter for text, Space Grotesk for headings and numbers ---------- */
.stApp, .stApp :is(p,label,input,button,textarea), .stApp [data-testid="stMarkdownContainer"] {font-family:'Inter',sans-serif;}
.stApp :is(h1,.title,.brand b,.sidebrand,.money b,.clock,.nb-title,.nb-hi,.nb-brand,.nb-name,.nb-money,.nb-num,.nb-section,.nb-time) {font-family:'Space Grotesk',sans-serif!important;}


/* ---------- top bar ---------- */
.stApp .block-container:has(.st-key-novabar) {max-width:1100px; padding-top:1rem;}
.stApp .st-key-novabar {border-bottom:1px solid var(--line); padding-bottom:10px; margin-bottom:6px;}
.stApp .block-container .st-key-novabar [data-testid="stHorizontalBlock"] {align-items:center; gap:12px;}
.stApp .block-container .st-key-novabar [data-testid="stHorizontalBlock"] > div:nth-child(n) {flex:0 0 auto!important; width:auto!important;}
.stApp .block-container .st-key-novabar [data-testid="stHorizontalBlock"] > div:first-child {flex:1 1 0!important;}
.stApp .block-container .st-key-novabar [data-testid="stHorizontalBlock"] > div:last-child {min-width:max-content!important;}
.nb-left {display:flex; align-items:center; gap:14px;}
.nb-title {display:flex; align-items:center; gap:10px; margin-right:auto; font-size:1.05rem; font-weight:700; color:var(--text);}
.nb-live {display:flex; align-items:center; gap:6px; padding:3px 10px; border-radius:999px; font-size:.66rem; font-weight:700; letter-spacing:.08em; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.nb-live i {width:6px; height:6px; border-radius:50%; background:currentColor; animation:pulse 1.6s infinite;}
.nb-time {font-size:.85rem; color:var(--muted); font-variant-numeric:tabular-nums;}
.stApp .st-key-novabar [data-testid="stElementContainer"][class*="st-key-theme_"] {position:static; width:36px!important;}
.stApp .st-key-novabar [class*="st-key-theme_"] .stButton button {width:36px!important; height:36px!important; min-height:36px!important; border-radius:10px; background:var(--field); box-shadow:none; color:var(--muted);}
.stApp .st-key-novabar [class*="st-key-theme_"] .stButton button::before {width:16px; height:16px;}
.stApp .st-key-novabar .st-key-theme_dark button::before {-webkit-mask:var(--i-moonfill) center/contain no-repeat; mask:var(--i-moonfill) center/contain no-repeat;}
.stApp .st-key-novabar .st-key-theme_light button::before {-webkit-mask:var(--i-sun) center/contain no-repeat; mask:var(--i-sun) center/contain no-repeat;}
.nb-profile {display:flex; align-items:center; gap:10px; padding:5px 16px 5px 7px; border-radius:999px; background:var(--card); border:1px solid var(--line); white-space:nowrap;}
.nb-dot {width:32px; height:32px; display:grid; place-items:center; border-radius:50%; color:#fff; background:linear-gradient(135deg,#6366f1,#8b5cf6);}
.nb-profile b {display:block; font-size:.82rem; line-height:1.2; color:var(--text);}
.nb-profile small {display:block; font-size:.64rem; color:var(--muted); font-variant-numeric:tabular-nums;}
@media (max-width:640px) {.nb-profile > div:last-child, .nb-live {display:none;} .nb-profile {padding:3px;}}

/* ---------- less empty space at the top of the dashboard ---------- */
[data-testid="stSidebarHeader"] {height:0; min-height:0; padding:0;}
[data-testid="stSidebarUserContent"] {padding-top:1rem;}
@media (max-width:699px) {
  .stApp .block-container:has(.st-key-novabar), .stApp .block-container:has(.nb-cards) {padding-top:3rem;}
}

/* ---------- shiny effect on the cards ---------- */
.nb-card {box-shadow:0 18px 40px rgba(49,46,129,.35), inset 0 1px 0 rgba(255,255,255,.28), inset 0 0 40px rgba(255,255,255,.04);}
.nb-shine {position:absolute; inset:0; overflow:hidden; border-radius:inherit; pointer-events:none; z-index:2;}
.nb-shine::before {content:""; position:absolute; top:-50%; left:-60%; width:35%; height:200%;
  background:linear-gradient(105deg,transparent 0%,rgba(255,255,255,.26) 50%,transparent 100%);
  transform:rotate(12deg); animation:nbshine 6s ease-in-out infinite;}
.nb-info .nb-shine::before {animation-delay:1.2s;}
@keyframes nbshine {0% {left:-60%;} 45%,100% {left:150%;}}
@media (prefers-reduced-motion:reduce) {.nb-shine::before {animation:none; opacity:0;}}

/* ---------- premium sparkle icon next to the greeting ---------- */
.nb-hi svg {display:inline-block; vertical-align:-3px; margin-left:8px; color:#f5b942; filter:drop-shadow(0 0 6px rgba(245,185,66,.55));}

/* =====================================================================
   INNER PAGES: profile, deposit, withdraw, history, update info, password
   ===================================================================== */
.stApp :is(.sect,.pf-name,.stat b,.txn-amt b,.calc b,.day,.empty b,.info b) {font-family:'Space Grotesk',sans-serif!important;}

/* page header with icon */
.hero.ic {min-height:96px; display:flex; align-items:center; gap:14px; position:relative; overflow:hidden; box-shadow:0 14px 32px rgba(49,46,129,.30), inset 0 1px 0 rgba(255,255,255,.25);}
.hero.ic::after {content:""; position:absolute; width:150px; height:150px; right:-40px; top:-70px; border-radius:50%; background:rgba(255,255,255,.09); pointer-events:none;}
.hero-ic {width:46px; height:46px; flex:none; display:grid; place-items:center; border-radius:14px; color:#fff; background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.30);}
.hero-ic svg {display:block;}
.hero.ic > div:last-child {min-width:0; position:relative; z-index:1;}

/* section titles */
.sect {display:flex; align-items:center; gap:8px; margin-top:6px; font-size:.95rem; font-weight:700; color:var(--text);}
.sect svg {color:var(--accent); flex:none;}

/* profile header */
.pf-head {position:relative; overflow:hidden; display:flex; align-items:center; gap:16px; flex-wrap:wrap; padding:20px 22px; border-radius:20px; color:#fff; background:linear-gradient(135deg,#232a8f 0%,#4548b5 48%,#7c3aad 100%); border:1px solid rgba(167,139,250,.45); box-shadow:0 18px 40px rgba(49,46,129,.35), inset 0 1px 0 rgba(255,255,255,.28);}
.pf-head::before {content:""; position:absolute; width:200px; height:200px; top:-90px; right:-50px; border-radius:50%; background:rgba(255,255,255,.08); pointer-events:none;}
.pf-head::after {content:""; position:absolute; width:140px; height:140px; bottom:-80px; left:30%; border-radius:50%; background:rgba(255,255,255,.05); pointer-events:none;}
.pf-head > * {position:relative; z-index:1;}
.pf-avatar {width:70px; height:70px; flex:none; display:grid; place-items:center; border-radius:22px; font-size:1.55rem; font-weight:800; letter-spacing:.02em; background:linear-gradient(135deg,rgba(255,255,255,.28),rgba(255,255,255,.08)); border:1px solid rgba(255,255,255,.35); box-shadow:inset 0 1px 0 rgba(255,255,255,.35), 0 10px 22px rgba(0,0,0,.25);}
.pf-name {font-size:1.4rem; font-weight:700; line-height:1.25; overflow-wrap:anywhere;}
.pf-sub {font-size:.8rem; color:rgba(255,255,255,.72); margin-top:3px; font-variant-numeric:tabular-nums;}
.pf-pill {margin-left:auto; padding:6px 14px; border-radius:999px; font-size:.76rem; font-weight:700; color:#6ee7b7; background:rgba(16,185,129,.18); border:1px solid rgba(52,211,153,.4); white-space:nowrap;}
.pf-pill.off {color:#fda4af; background:rgba(244,63,94,.2); border-color:rgba(251,113,133,.5);}

/* stat cards */
.stats {display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px;}
.stat {background:var(--card); border:1px solid var(--line); border-radius:14px; padding:11px 14px; min-width:0;}
.stat small {display:flex; align-items:center; gap:6px; color:var(--muted); font-size:.72rem; font-weight:600;}
.stat small svg {display:block; flex:none;}
.stat b {display:block; margin-top:3px; font-size:1.05rem; font-weight:700; overflow-wrap:anywhere; color:var(--text);}
.stat.in small svg, .stat.in b {color:var(--good);}
.stat.out small svg, .stat.out b {color:var(--bad);}
@media (max-width:560px) {.stats {grid-template-columns:repeat(2,minmax(0,1fr));} .stats .stat:first-child {grid-column:1 / -1;}}

/* info tiles with icons */
.info-grid {display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px;}
.info {display:flex; align-items:center; gap:12px; min-width:0; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:11px 14px; transition:border-color .2s ease, transform .2s ease;}
.info:hover {border-color:#7c66ff; transform:translateY(-1px);}
.info-ic {width:40px; height:40px; flex:none; display:grid; place-items:center; border-radius:12px; color:var(--accent); background:var(--tile);}
.info-ic svg {display:block;}
.info > div:last-child {min-width:0;}
.info small {display:block; color:var(--muted); font-size:.72rem;}
.info b {display:block; font-size:.92rem; font-weight:600; overflow-wrap:anywhere; color:var(--text);}
@media (max-width:560px) {.info-grid {grid-template-columns:1fr;}}

/* wallet cards on deposit / withdraw */
.nb-dep {background:linear-gradient(135deg,#064e3b 0%,#0f766e 48%,#3b3fb0 100%);}
.nb-wd  {background:linear-gradient(135deg,#7f1d3a 0%,#9d2b6b 48%,#4c2a9e 100%);}
.nb-dep, .nb-wd {min-height:250px;}
.nb-wd .nb-status {color:#fda4af; background:rgba(244,63,94,.2); border-color:rgba(251,113,133,.5);}
.stApp .block-container:has(.st-key-money) {max-width:1000px;}
.stApp .block-container .st-key-money [data-testid="stHorizontalBlock"] {flex-wrap:wrap;}
.stApp .block-container .st-key-money [data-testid="stHorizontalBlock"] > div {flex:1 1 300px!important; min-width:min(100%,300px)!important;}
.stApp .block-container .st-key-money .st-key-chips [data-testid="stHorizontalBlock"] {flex-wrap:nowrap;}
.stApp .block-container .st-key-money .st-key-chips [data-testid="stHorizontalBlock"] > div {flex:1 1 0!important; min-width:0!important;}

/* quick amount chips */
.stApp [class*="st-key-chip_"] .stButton button {min-height:34px; padding:2px 8px; border-radius:999px; background:var(--tile); border:1px solid transparent; color:var(--accent);}
.stApp [class*="st-key-chip_"] .stButton button p {font-size:.82rem; font-weight:700;}
.stApp [class*="st-key-chip_"] .stButton button:hover {border-color:var(--accent);}

/* amount summary */
.calc {border:1px solid var(--line); background:var(--field); border-radius:14px; padding:4px 14px;}
.calc > div {display:flex; justify-content:space-between; align-items:center; gap:10px; padding:8px 0; font-size:.85rem; color:var(--muted);}
.calc > div + div {border-top:1px dashed var(--line);}
.calc b {color:var(--text); font-weight:600;}
.calc .total {color:var(--text); font-weight:700;}
.calc .total b {font-size:1.08rem; font-weight:700;}
.calc-hint {font-size:.78rem; font-weight:600; color:var(--bad);}

/* transaction rows */
.day {margin:8px 0 0 4px; font-size:.72rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; color:var(--muted);}
.txn {display:flex; align-items:center; gap:12px; background:var(--card); border:1px solid var(--line); border-radius:14px; padding:10px 14px; margin-top:6px; transition:border-color .2s ease, transform .2s ease;}
.txn:hover {border-color:#7c66ff; transform:translateY(-1px);}
.txn-ic {width:42px; height:42px; flex:none; display:grid; place-items:center; border-radius:13px;}
.txn-ic svg {display:block;}
.txn-ic.in {color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.txn-ic.out {color:var(--bad); background:var(--err-bg); border:1px solid var(--err-bd);}
.txn-main {flex:1; min-width:0;}
.txn-main b {display:block; font-size:.92rem; font-weight:600; color:var(--text);}
.txn-main small, .txn-amt small {display:block; color:var(--muted); font-size:.72rem; font-variant-numeric:tabular-nums;}
.txn-amt {text-align:right; flex:none;}
.txn-amt b {display:block; font-size:.98rem; font-weight:700; white-space:nowrap;}

/* empty state */
.empty {display:flex; flex-direction:column; align-items:center; text-align:center; gap:6px; padding:28px 16px; border:1px dashed var(--line); border-radius:16px; background:var(--card);}
.empty-ic {width:54px; height:54px; display:grid; place-items:center; border-radius:17px; color:var(--accent); background:var(--tile);}
.empty-ic svg {display:block;}
.empty b {font-size:.98rem; color:var(--text);}
.empty span {font-size:.82rem; color:var(--muted);}

/* form helpers */
.chg {display:inline-flex; align-items:center; gap:6px; padding:5px 12px; border-radius:999px; font-size:.74rem; font-weight:700; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.chg.on {color:#f5a524; background:var(--warn-bg); border-color:var(--warn-bd);}
.hint {font-size:.76rem; color:var(--muted); line-height:1.5;}

/* password strength */
.meter {display:flex; align-items:center; gap:12px;}
.meter .bars {flex:1; display:flex; gap:6px;}
.meter .bars i {flex:1; height:6px; border-radius:99px; background:var(--line);}
.meter.l1 .bars i:nth-child(-n+1) {background:var(--bad);}
.meter.l2 .bars i:nth-child(-n+2) {background:#f5a524;}
.meter.l3 .bars i:nth-child(-n+3) {background:#84cc16;}
.meter.l4 .bars i:nth-child(-n+4) {background:var(--good);}
.meter span {min-width:54px; text-align:right; font-size:.78rem; font-weight:700; color:var(--muted);}
.rules {display:flex; flex-wrap:wrap; gap:6px;}
.rule {display:inline-flex; align-items:center; gap:5px; padding:4px 10px; border-radius:999px; font-size:.72rem; font-weight:600; color:var(--muted); background:var(--field); border:1px solid var(--line);}
.rule svg {display:block;}
.rule.ok {color:var(--good); background:var(--ok-bg); border-color:var(--ok-bd);}

/* =====================================================================
   MY PROFILE PAGE (header wave, stat cards, detail cards, copy button)
   ===================================================================== */
.pf-wave {position:absolute; right:0; bottom:0; width:70%; height:100%; pointer-events:none; z-index:0;}
.pf-head > .pf-wave {position:absolute; z-index:0;}
.pfs-grid {display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px;}
.pfs {display:flex; align-items:center; gap:12px; min-width:0; padding:14px 16px; border-radius:16px;
  background:linear-gradient(135deg,rgba(91,61,245,.14),rgba(139,92,246,.05)); border:1px solid rgba(167,139,250,.35);}
.pfs-ic {width:46px; height:46px; flex:none; display:grid; place-items:center; border-radius:13px; color:#fff;
  background:linear-gradient(135deg,#6d4df5,#8b5cf6); box-shadow:0 8px 18px rgba(99,102,241,.35), inset 0 1px 0 rgba(255,255,255,.3);}
.pfs-ic svg {display:block;}
.pfs > div:last-child {min-width:0;}
.pfs small {display:block; color:var(--muted); font-size:.74rem;}
.pfs b {display:block; margin-top:2px; font-size:1.15rem; font-weight:700; color:var(--text); overflow-wrap:anywhere; font-family:'Space Grotesk',sans-serif;}
@media (max-width:560px) {.pfs-grid {grid-template-columns:1fr;}}

.stApp .block-container .st-key-pfcols [data-testid="stHorizontalBlock"] {flex-wrap:wrap;}
.stApp .block-container .st-key-pfcols [data-testid="stHorizontalBlock"] > div {flex:1 1 320px!important; min-width:min(100%,320px)!important;}
.st-key-pf_personal, .st-key-pf_account {position:relative;}
/* make both cards the same height: stretch every wrapper from the column down to the card */
.stApp .block-container .st-key-pfcols [data-testid="stHorizontalBlock"] {align-items:stretch!important;}
.st-key-pfcols [data-testid="stColumn"], .st-key-pfcols [data-testid="stColumn"] > div,
.st-key-pf_personal, .st-key-pf_account,
.st-key-pf_personal > [data-testid="stElementContainer"]:first-child, .st-key-pf_account > [data-testid="stElementContainer"]:first-child,
.st-key-pf_personal [data-testid="stMarkdown"], .st-key-pf_account [data-testid="stMarkdown"],
.st-key-pf_personal [data-testid="stMarkdownContainer"], .st-key-pf_account [data-testid="stMarkdownContainer"] {height:100%;}
.st-key-pfcols .pfc {box-sizing:border-box; height:100%; min-height:290px;}
.pfc {padding:18px; border-radius:18px; background:linear-gradient(160deg,rgba(91,61,245,.12),rgba(139,92,246,.03)); border:1px solid rgba(167,139,250,.35);}
.pfc-t {display:flex; align-items:center; gap:10px; height:24px; margin-bottom:8px; font-size:1.02rem; font-weight:700; color:var(--text); font-family:'Space Grotesk',sans-serif;}
.pfc-t svg {color:var(--accent);}
.pfr {display:flex; align-items:center; gap:12px; height:52px; border-top:1px solid var(--line);}
.pfr:first-of-type {border-top:0;}
.pfr-ic {width:30px; flex:none; display:grid; place-items:center; color:var(--accent);}
.pfr-ic svg {display:block;}
.pfr-k {color:var(--muted); font-size:.86rem; white-space:nowrap;}
.pfr-v {margin-left:auto; text-align:right; font-weight:600; font-size:.9rem; color:var(--text); overflow-wrap:anywhere; min-width:0;}
.pfr-v.gap {margin-right:50px;}
.pfr-pill {display:inline-block; padding:3px 14px; border-radius:999px; font-size:.78rem; font-weight:700; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.pfr-pill.off {color:var(--bad); background:var(--err-bg); border-color:var(--err-bd);}
/* the copy button (small iframe) sits on top of the first row of the account card */
.st-key-pf_account [data-testid="stElementContainer"]:has(iframe) {position:absolute!important; right:18px; top:57px; width:38px!important; height:38px!important; z-index:3;}
.st-key-pf_account iframe {width:38px; height:38px; border:0; display:block; color-scheme:normal;}

/* =====================================================================
   DEPOSIT PAGE
   ===================================================================== */
.dep-hero {min-height:84px; padding-right:240px;}
.dep-art {position:absolute; right:14px; bottom:0; width:220px; height:100%; max-height:110px; pointer-events:none; z-index:0;}
@media (max-width:640px) {.dep-hero {padding-right:20px;} .dep-art {display:none;}}
.dep-card-h {display:flex; align-items:center; gap:12px; margin-bottom:4px;}
.dep-card-h .hero-ic {width:42px; height:42px; border-radius:12px; background:var(--brand); border:0; box-shadow:0 8px 18px rgba(99,102,241,.35);}
.dep-card-h b {display:block; font-size:.98rem; color:var(--text); font-family:'Space Grotesk',sans-serif;}
.dep-card-h small {display:block; font-size:.74rem; color:var(--muted);}
.st-key-amt_deposit [data-testid="stNumberInputContainer"] {position:relative;}
.st-key-amt_deposit [data-testid="stNumberInputContainer"]::after {content:"PKR"; position:absolute; right:14px; top:50%; transform:translateY(-50%); font-size:.8rem; font-weight:700; color:var(--muted); pointer-events:none;}
.st-key-amt_deposit [data-testid="stNumberInputStepUp"], .st-key-amt_deposit [data-testid="stNumberInputStepDown"] {display:none!important;}
.dsum {border:1px solid var(--line); background:var(--field); border-radius:14px; padding:2px 14px;}
.dsum > div {display:flex; align-items:center; gap:10px; padding:10px 0; font-size:.85rem; color:var(--muted);}
.dsum > div + div {border-top:1px solid var(--line);}
.dsum svg {display:block; color:var(--accent); flex:none;}
.dsum b {margin-left:auto; color:var(--text); font-weight:700;}
.dep-title {display:flex; align-items:center; gap:8px; font-weight:700; color:var(--text); font-size:1rem;}
.dep-title svg {color:var(--accent);}
.st-key-dep_viewall.st-key-dep_viewall {display:flex; justify-content:flex-end;}
.stApp .st-key-dep_viewall .stButton, .stApp .st-key-dep_viewall .stButton > div, .stApp .st-key-dep_viewall .stButton button {width:auto!important;}
.st-key-wdr_viewall.st-key-wdr_viewall {display:flex; justify-content:flex-end;}
.stApp .st-key-wdr_viewall .stButton, .stApp .st-key-wdr_viewall .stButton > div, .stApp .st-key-wdr_viewall .stButton button {width:auto!important;}
.stApp .st-key-dep_viewall .stButton button, .stApp .st-key-wdr_viewall .stButton button {background:transparent; border:0; min-height:28px; padding:0 4px; color:var(--accent);}
.dtab-wrap {overflow-x:auto; background:var(--card); border:1px solid var(--line); border-radius:16px;}
.dtab {width:100%; min-width:640px; border-collapse:collapse; font-size:.82rem; color:var(--text);}
.dtab th {text-align:left; padding:12px 14px; font-weight:600; color:var(--muted); border-bottom:1px solid var(--line); white-space:nowrap;}
.dtab td {padding:12px 14px; white-space:nowrap; font-variant-numeric:tabular-nums;}
.dtab td svg {display:inline-block; vertical-align:-4px; margin-right:8px; color:var(--muted);}
.dtab .dt-badge {display:inline-grid; place-items:center; width:30px; height:30px; margin-right:8px; border-radius:9px; vertical-align:middle; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.dtab .dt-badge svg {margin:0; color:inherit; vertical-align:0;}
.dtab .dt-ok {display:inline-flex; align-items:center; gap:5px; padding:4px 12px; border-radius:999px; font-size:.74rem; font-weight:700; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.dtab .dt-ok svg {margin:0; color:inherit; vertical-align:0;}
</style>
"""


def build_css(dark):
    vars_ = f"--accent:{ACCENT[dark]};"
    vars_ += "".join(f"--i-{n}:{icon_url(n, '#000')};--c-{n}:{icon_url(n, ACCENT[dark])};" for n in ICONS)
    rules = "".join(
        f'.st-key-{k} button::before{{content:"";width:16px;height:16px;flex:none;background:currentColor;'
        f'-webkit-mask:var(--i-{i}) center/contain no-repeat;mask:var(--i-{i}) center/contain no-repeat}}'
        for k, i in BTN_ICONS)
    rules += "".join(f'.st-key-authcard input[aria-label="{k}"], .st-key-fcard input[aria-label="{k}"]'
                     f'{{background-image:var(--c-{i})!important}}'
                     for k, i in INPUT_ICONS.items())
    return CSS.replace("__VARS__", THEMES[dark] + vars_).replace("__BTN__", rules)


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def go(key, value):
    st.session_state[key] = value


def go_page(page_key, page_name, reset_pagination=None):
    """Navigate to a page and optionally reset its pagination counter to 0."""
    st.session_state[page_key] = page_name
    if reset_pagination:
        st.session_state[reset_pagination] = 0


def topbar():
    now = datetime.now()
    html(f'<div class="topbar"><div class="logo">{logo_svg(34)}</div>'
         '<div class="brand"><b>SmartBank</b><small>Digital Banking</small></div>'
         f'<div class="status"><span class="clock">{now:%I:%M:%S}<i>{now:%p}</i></span>'
         '<span class="live"><em></em>LIVE</span></div></div>')


# re-render only the top bar every second so the clock ticks (Streamlit 1.37+)
if hasattr(st, "fragment"):
    topbar = st.fragment(run_every=1)(topbar)


def auth_head(title, subtitle, back=False, logo=False):
    topbar()
    if back:
        st.button("Back to login", key="back", on_click=go, args=("view", "login"))
    mark = f'<div class="hero-logo">{logo_svg(76)}</div>' if logo else ""
    html(f'<div class="welcome">{mark}<div class="title">{title}</div><p>{subtitle}</p></div>')


def auth_foot():
    feats = [("shield", "Bank-grade security"), ("wallet", "Instant transfers"), ("user", "24/7 support")]
    html('<div class="feats">' + "".join(f"<span>{svg(i, 13)}{t}</span>" for i, t in feats) + '</div>')


_TRAY = '<path d="M4 14v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>'
HERO_ICONS = {
    "deposit":  _TRAY + '<path d="M12 3v11M8 10l4 4 4-4"/>',
    "withdraw": _TRAY + '<path d="M12 15V4M8 8l4-4 4 4"/>',
    "receipt":  '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M9 8h6M9 12h6M9 16h4"/>',
    "edit":     ICONS["edit"],
    "lock":     ICONS["lock"] + '<path d="M12 15v2"/>',
}


def hero_svg(name, size=24):
    """SVG icon for hero banners — uses HERO_ICONS if available, falls back to ICONS."""
    paths = HERO_ICONS.get(name) or ICONS.get(name, "")
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')


def hero(title, subtitle, icon, art="", cls=""):
    """Page banner with icon and wave lines. art/cls are only used by the Deposit page."""
    html(f'<div class="hero ic {cls}">{WAVE}{art}<div class="hero-ic">{hero_svg(icon)}</div>'
         f'<div><h1>{title}</h1><p>{subtitle}</p></div></div>')


def tiles(items):
    cells = "".join(f'<div class="tile"><small>{k}</small><b>{escape(str(v))}</b></div>' for k, v in items)
    html(f'<div class="grid">{cells}</div>')


def balance_card(label, amount):
    html(f'<div class="money">{label}<b>PKR {amount:,}</b></div>')


def card(key="card"):
    return st.container(key=key)


def section(icon, title):
    html(f'<div class="sect">{svg(icon, 16)}{title}</div>')


def stats(items):
    """Row of small stat cards. items: (icon, label, value, tone) where tone is "in", "out" or ""."""
    cells = "".join(f'<div class="stat {t}"><small>{svg(i, 14)}{k}</small><b>{escape(str(v))}</b></div>'
                    for i, k, v, t in items)
    html(f'<div class="stats">{cells}</div>')


def info_grid(items):
    """Icon tiles. items: (icon, label, value) or (icon, label, value, tone_class)."""
    cells = ""
    for icon, label, value, *tone in items:
        cls = f' class="{tone[0]}"' if tone else ""
        cells += (f'<div class="info"><div class="info-ic">{svg(icon, 18)}</div>'
                  f'<div><small>{label}</small><b{cls}>{escape(str(value))}</b></div></div>')
    html(f'<div class="info-grid">{cells}</div>')


def empty_state(icon, title, text):
    html(f'<div class="empty"><div class="empty-ic">{svg(icon, 26)}</div><b>{title}</b><span>{text}</span></div>')


def paged(items, render, key, size=5):
    """Show a few rows at a time so long lists never need scrolling."""
    pages = max(1, (len(items) + size - 1) // size)
    page = min(st.session_state.get(key, 0), pages - 1)
    render(items[page * size:(page + 1) * size])
    if pages > 1:
        left, mid, right = st.columns(3)
        left.button("Previous", key=f"{key}_prev", disabled=page == 0, on_click=go, args=(key, page - 1))
        mid.markdown(f"<p style='text-align:center'>{page + 1} of {pages}</p>", unsafe_allow_html=True)
        right.button("Next", key=f"{key}_next", disabled=page == pages - 1, on_click=go, args=(key, page + 1))


def valid_email(email):
    return email.endswith(("@gmail.com", "@yahoo.com"))


def valid_phone(phone):
    return phone.startswith("03") and len(phone) == 11 and phone.isdigit()


def toast(message, kind="error"):
    """Popup message near the top of the window that disappears by itself.
    A new key every time makes the popup (and its fade-out) start fresh on each click.
    toast_n is capped at 999 so the counter never grows unboundedly."""
    n = (st.session_state.get("toast_n", 0) % 999) + 1
    st.session_state.toast_n = n
    with st.container(key=f"toast_{n}"):
        getattr(st, kind)(message)


def flash(message, kind="success"):
    """Remember a message across st.rerun() so it can be shown as a popup on the next run."""
    st.session_state["flash"] = (message, kind)


def show_flash():
    pending = st.session_state.pop("flash", None)
    if pending:
        toast(*pending)


def get_customer_account(customer_id):
    for acc in load_accounts():
        if acc["customer_id"] == customer_id:
            return acc
    return None


def current_customer():
    """Load the logged-in customer fresh from JSON every time.
    If customer_id is missing or the record is gone, force logout immediately."""
    cid = st.session_state.get("customer_id")
    if not cid:
        logout()   # raises RerunException — nothing after this runs
    c = account_mgmt.get_customer_by_id(cid)
    if c is None:
        logout()   # raises RerunException — nothing after this runs
    return c


def current_account():
    """Load the logged-in customer's account fresh from JSON every time.
    If the record is missing, force logout immediately."""
    cid = st.session_state.get("customer_id")
    if not cid:
        logout()   # raises RerunException — nothing after this runs
    a = get_customer_account(cid)
    if a is None:
        logout()   # raises RerunException — nothing after this runs
    return a


# ---------- logged-out pages ----------
def page_account_created(name):
    """Congratulation panel: replaces every field, then sends the customer back to login."""
    # an st.empty() slot replaces everything that was in this spot (the old form) in one go,
    # so no stale fields stay on screen while we wait
    slot = st.empty()
    with slot.container():
        with st.container(key="authcard"):
            topbar()
            html('<div class="welcome">'
                 f'<div class="done-badge">{svg("check", 38)}</div>'
                 f'<div class="title">Congratulations, <span class="grad">{escape(name)}</span>!</div>'
                 '<div class="done-msg">Your SmartBank account has been created successfully.<br>'
                 'You can now log in and start banking.</div>'
                 '<div class="done-note">Taking you back to the login page…</div></div>')
            auth_foot()
    time.sleep(4)
    st.session_state.pop("signup_done", None)
    st.session_state.view = "login"
    st.rerun()


def page_create_account():
    if st.session_state.get("signup_done"):
        page_account_created(st.session_state.signup_done)
        return
    with st.container(key="authcard"):
        auth_head('Open your <span class="grad">account</span>', "Fill in your details to get started.", back=True)
        a, b = st.columns(2)
        full_name = a.text_input("Full name", key="f_name", placeholder="Ayesha Khan")
        email     = b.text_input("Email", key="f_email", placeholder="name@gmail.com")
        a, b = st.columns(2)
        phone     = a.text_input("Phone", key="f_phone", placeholder="03XXXXXXXXX", max_chars=11)
        address   = b.text_input("Address", key="f_addr", placeholder="City or street")
        a, b = st.columns(2)
        password  = a.text_input("Password", type="password", key="f_pw1", placeholder="6+ characters")
        initial   = b.number_input("Initial deposit (PKR)", min_value=1, step=1, value=None, key="f_amt", placeholder="Min 1")
        create = st.button("Create account", type="primary", key="btn_create")

        if create:
            if not (full_name and email and phone and address and password):
                toast("Please fill in all fields.")
            elif not all(word[0].isupper() for word in full_name.split()):
                toast("Each word in the full name must start with a capital letter.")
            elif not valid_email(email):
                toast("Email must end with @gmail.com or @yahoo.com")
            elif not valid_phone(phone):
                toast("Phone number must start with 03 and be 11 digits long.")
            elif len(password) < 6:
                toast("Password must be at least 6 characters.")
            elif not initial or initial < 1:
                toast("Initial deposit must be at least 1.")
            else:
                success, result = account_mgmt.create_account(full_name, email, phone, address, password, initial)
                if success:
                    st.session_state.signup_done = full_name
                    st.rerun()
                else:
                    toast(result)
        auth_foot()


def page_customer_login():
    with st.container(key="authcard"):
        auth_head('<span>Welcome to <span class="grad">SmartBank</span></span>',
                  "Secure digital banking, anytime.", logo=True)
        identifier = st.text_input("Email or phone number", key="f_id", placeholder="name@gmail.com or 03XXXXXXXXX")
        password   = st.text_input("Password", type="password", key="f_pw", placeholder="Enter your password")
        if st.button("Log in", type="primary", key="btn_login"):
            if not (identifier and password):
                toast("Please fill in all fields.")
            else:
                success, result = auth_system.customer_login(identifier, password)
                account = get_customer_account(result["customer_id"]) if success else None
                if not success:
                    toast(result)
                elif account is None:
                    toast("No bank account found for this customer. Please contact support.")
                else:
                    # Store only the customer_id (minimum identity).
                    # Full customer and account data is always read fresh from
                    # JSON on every page — no stale dicts kept in memory.
                    st.session_state.update(user_type="customer",
                                            customer_id=result["customer_id"])
                    st.rerun()
        a, b = st.columns(2)
        a.button("Create account", key="act_create", on_click=go, args=("view", "create"))
        b.button("Admin login", key="act_admin", on_click=go, args=("view", "admin"))
        auth_foot()


def page_admin_login():
    with st.container(key="authcard"):
        auth_head('Staff <span class="grad">sign in</span>', "For authorised administrators only.", back=True)
        username = st.text_input("Username", key="f_user", placeholder="Admin username")
        password = st.text_input("Password", type="password", key="f_apw", placeholder="Enter your password")
        if st.button("Sign in as admin", type="primary", key="btn_admin"):
            if not (username and password):
                toast("Please fill in all fields.")
            else:
                success, result = auth_system.admin_login(username, password)
                if success:
                    st.session_state.update(user_type="admin")
                    st.rerun()
                else:
                    toast(result)
        auth_foot()


# ---------- customer pages ----------
def day_label(stamp):
    try:
        return datetime.strptime(stamp[:10], "%Y-%m-%d").strftime("%d %b %Y")
    except ValueError:
        return stamp[:10]


def fmt_time(stamp):
    """Convert '2026-12-22 14:35:09' → '02:35 PM'"""
    try:
        return datetime.strptime(str(stamp)[11:19], "%H:%M:%S").strftime("%I:%M %p")
    except ValueError:
        return str(stamp)[11:19]


def txn_rows(history, group=False):
    """Transaction cards with an in/out icon. group=True adds a date heading whenever the day changes."""
    out, last_day = [], None
    for t in history:
        stamp = str(t["date_time"])
        if group and stamp[:10] != last_day:
            last_day = stamp[:10]
            out.append(f'<div class="day">{escape(day_label(stamp))}</div>')
        incoming = t["type"] == "Deposit"
        tone, sign, icon = ("in", "+", "arrow-down") if incoming else ("out", "−", "arrow-up")
        when = (fmt_time(stamp) or stamp) if group else stamp[:10] + " " + fmt_time(stamp)
        out.append(
            f'<div class="txn"><div class="txn-ic {tone}">{svg(icon, 20)}</div>'
            f'<div class="txn-main"><b>{escape(str(t["type"]))}</b><small>{escape(when)}</small></div>'
            f'<div class="txn-amt"><b class="{"good" if incoming else "bad"}">{sign} PKR {t["amount"]:,}</b>'
            f'<small>Balance PKR {t["balance_after"]:,}</small></div></div>')
    html("".join(out))


CHIP = ('<svg class="nb-chip" viewBox="0 0 52 42">'
        '<defs><linearGradient id="chipg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#fde047"/><stop offset="1" stop-color="#b98a06"/></linearGradient></defs>'
        '<rect width="52" height="42" rx="8" fill="url(#chipg)"/>'
        '<g fill="#b98200" stroke="#946600" stroke-width=".8">'
        '<rect x="5" y="5" width="12" height="15" rx="2.5"/><rect x="5" y="23" width="12" height="14" rx="2.5"/>'
        '<rect x="35" y="5" width="12" height="15" rx="2.5"/><rect x="35" y="23" width="12" height="14" rx="2.5"/>'
        '<rect x="20" y="5" width="12" height="32" rx="2.5" fill="#9a6b00"/></g>'
        '<path d="M11 8.5v8M11 26v8M41 8.5v8M41 26v8M26 10v22" stroke="#7c5600" stroke-width="1"/></svg>')

NFC = ('<svg width="30" height="34" viewBox="0 0 28 32" fill="none" stroke="currentColor" stroke-width="2.6" '
       'stroke-linecap="round" opacity=".7"><circle cx="4" cy="16" r="3.2" fill="currentColor" stroke="none"/>'
       '<path d="M11 8q8 8 0 16M17 2.5q13 13.5 0 27"/></svg>')

SOLID = {
    "user": '<circle cx="12" cy="7" r="5"/><path d="M3 22c0-5 4-8 9-8s9 3 9 8z"/>',
    "bank": '<path d="M12 1 2 6v3h20V6zM4 10h3v8H4zM10.500 10h3v8h-3zM17 10h3v8h-3zM3 19h18v2H3zM1 22h22v2H1z"/>',
    "calendar": '<path fill-rule="evenodd" d="M6 1h3v3h6V1h3v3h2a2 2 0 0 1 2 2v15a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2zM4 9v2h16V9zM6 13v3h3v-3zm4.500 0v3h3v-3zm4.500 0v3h3v-3zM6 18v3h3v-3zm4.500 0v3h3v-3zm4.500 0v3h3v-3z"/>',
    "home": '<path d="M12 2 1 12h3v10h6v-7h4v7h6V12h3z"/>',
}


def solid(name, size=18):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="currentColor">{SOLID[name]}</svg>'


def dashed(number):
    return "-".join(number[i:i + 4] for i in range(0, len(number), 4))


def initials(name):
    parts = name.split()
    if not parts:
        return "U"
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


def bar_left():
    page = st.session_state.get("customer_page", "Dashboard")
    title = "Overview" if page == "Dashboard" else "My Profile" if page == "Profile" else page
    icon = solid("user", 18) if page == "Profile" else solid("home", 18)
    html(f'<div class="nb-left"><div class="nb-title">{icon}{title}</div>'
         f'<span class="nb-live"><i></i>LIVE</span><span class="nb-time">{datetime.now():%H:%M}</span></div>')


# refresh only the title and clock (Streamlit 1.37+)
if hasattr(st, "fragment"):
    bar_left = st.fragment(run_every=10)(bar_left)


def novabar(c, a):
    first = escape((c["full_name"].split() or ["User"])[0])
    with st.container(key="novabar"):
        left, toggle, profile = st.columns(3)
        with left:
            bar_left()
        with toggle:
            theme_button()
        with profile:
            html(f'<div class="nb-profile"><div class="nb-dot">{solid("user", 16)}</div>'
                 f'<div><b>{first}</b><small>{dashed(a["account_number"])}</small></div></div>')


def premium_header(c, a):
    """Greeting plus the two banking cards."""
    now = datetime.now()
    greeting = "Good Morning" if 5 <= now.hour < 12 else "Good Afternoon" if 12 <= now.hour < 17 else "Good Evening"
    name = escape(c["full_name"])
    number = a["account_number"]
    grouped = dashed(number)
    active = a["status"] == "active"
    off = "" if active else " off"

    html('<div class="nb-head">'
         f'<div><div class="nb-hi">{greeting}{svg("sparkle", 22)}</div></div>'
         f'<div class="nb-badge{off}">{svg("shield", 15)}{"Account Secure" if active else "Account Blocked"}</div></div>')

    bank_card = (
        '<div class="nb-card nb-bank"><span class="nb-shine"></span>'
        f'<div class="nb-line nb-between"><div class="nb-brand">{solid("bank", 20)}SmartBank</div>'
        f'{NFC}</div>'
        f'<div class="nb-line">{CHIP}'
        f'<div><div class="nb-label">Account holder</div><div class="nb-name">{name}</div></div></div>'
        f'<div><div class="nb-label">Available balance</div><div class="nb-money"><span class="nb-cur">PKR</span>{a["balance"]:,}</div></div>'
        f'<div class="nb-line nb-between"><div class="nb-num">•••• •••• •••• {number[-4:]}</div>'
        '<div class="nb-circles"><i></i><i></i></div></div></div>')

    info_card = (
        '<div class="nb-card nb-info"><span class="nb-shine"></span>'
        f'<div class="nb-line"><div class="nb-avatar">{solid("user", 24)}</div>'
        f'<div><div class="nb-name">{name}</div><div class="nb-label">SmartBank Member</div></div>'
        f'<div class="nb-status{off}">● {escape(a["status"].capitalize())}</div></div>'
        f'<div><div class="nb-label">Account number</div><div class="nb-num">{grouped}</div></div>'
        f'<div class="nb-foot"><span>{solid("bank", 15)}SmartBank</span><span>•</span><span>{solid("calendar", 15)}{now:%d %b %Y}</span></div></div>')

    html(f'<div class="nb-cards">{bank_card}{info_card}</div>')
    html(f'<div class="nb-section" style="display:flex;align-items:center;gap:8px">'
         f'<span style="display:flex;color:var(--accent)">{svg("dashboard", 18)}</span>Quick actions</div>')


# ----- dashboard quick actions -----
def _qa_icon(shapes):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" fill="#fff">{shapes}</svg>'
    return 'url("data:image/svg+xml,' + quote(s) + '")'


# (key, title, subtitle, page, light colour, deep colour, duotone icon)
QUICK_ACTIONS = [
    ("withdraw", "Cash Withdrawal", "Take out money", "Withdraw", "#fb7185", "#e11d48",
     '<rect x="3" y="15" width="26" height="14" rx="3.5" opacity=".45"/>'
     '<circle cx="16" cy="22" r="4"/><circle cx="8" cy="22" r="1.5"/><circle cx="24" cy="22" r="1.5"/>'
     '<path d="M16 2l6.5 6.5h-4V13h-5V8.500h-4z"/>'),
    ("deposit", "Cash Deposit", "Add money to account", "Deposit", "#34d399", "#047857",
     '<path d="M5 17c0-5 5-9 11-9 2 0 3.500.3 5 1l4-2.500v5c1.200 1.200 2 2.500 2.500 4H30v6h-3c-.8 1.300-2 2.400-3.500 3.200V29h-5v-2.500h-5V29h-5v-4.500C6.300 22.700 5 20 5 17z"/>'
     '<circle cx="15" cy="4" r="3.200" opacity=".6"/><circle cx="22.500" cy="16" r="1.600" fill="#047857"/>'),
    ("history", "Transaction History", "View all transactions", "Transaction history", "#a78bfa", "#5b21b6",
     '<path d="M5 3h17v26l-3-2-2.800 2-2.700-2-2.800 2-2.700-2-3 2z" opacity=".5"/>'
     '<path d="M9 8h9v2.500H9zM9 13.500h6V16H9z"/><circle cx="22" cy="21" r="8"/>'
     '<path d="M21 16.500h2.200v4l3 1.800-1.100 1.800-4.100-2.500z" fill="#5b21b6"/>'),
    ("update", "Update Information", "Edit your contact details", "Update information", "#fbbf24", "#c2410c",
     '<circle cx="13" cy="9" r="6"/><path d="M2 28c0-7 5-11 11-11 2.500 0 4.700.7 6.500 2L14 24.500V28z" opacity=".55"/>'
     '<path d="M17 25.500L25.500 17l4 4L21 29.500h-4z"/>'),
]


def quick_actions_css():
    css = """.stApp [class*="st-key-qx_"] .stButton button {position:relative; overflow:hidden; min-height:164px; box-sizing:border-box;
flex-direction:column; align-items:flex-start; justify-content:space-between; gap:16px; padding:18px; text-align:left;
border-radius:20px; background:linear-gradient(160deg,color-mix(in srgb,var(--c2) 13%,var(--card)),var(--card) 60%);
border:1px solid var(--line); box-shadow:0 10px 26px rgba(30,20,90,.14);
transition:transform .2s ease, box-shadow .2s ease, border-color .2s ease;}
.stApp [class*="st-key-qx_"] .stButton button:hover {transform:translateY(-4px); border-color:var(--c1);
box-shadow:0 18px 34px color-mix(in srgb,var(--c2) 30%,transparent);}
.stApp [class*="st-key-qx_"] .stButton button::before {content:""; width:56px; height:56px; flex:none; border-radius:17px;
background:var(--icon) center/34px no-repeat, linear-gradient(145deg,var(--c1),var(--c2));
box-shadow:inset 0 1px 1px rgba(255,255,255,.55), inset 0 -3px 6px rgba(0,0,0,.18),
0 10px 20px color-mix(in srgb,var(--c2) 45%,transparent);}
.stApp [class*="st-key-qx_"] .stButton button::after {content:"→"; position:absolute; right:14px; bottom:14px;
width:30px; height:30px; display:grid; place-items:center; border-radius:10px; color:var(--c1); font-weight:700;
background:color-mix(in srgb,var(--c2) 16%,transparent);}
.stApp [class*="st-key-qx_"] .stButton button > * {width:100%; text-align:left;}
.stApp [class*="st-key-qx_"] .stButton button p {text-align:left; font-size:.95rem; font-weight:700; line-height:1.35;}
.stApp [class*="st-key-qx_"] .stButton button p::after {display:block; margin-top:5px; padding-right:36px;
font-size:.76rem; font-weight:500; color:var(--muted);}
@media (max-width:900px) {.stApp .block-container .st-key-qxrow [data-testid="stHorizontalBlock"] {flex-wrap:wrap;}
.stApp .block-container .st-key-qxrow [data-testid="stHorizontalBlock"] > div {flex:1 1 calc(50% - .55rem)!important;}}"""
    for key, _, sub, _, c1, c2, icon in QUICK_ACTIONS:
        css += (f'.stApp .st-key-qx_{key} {{--c1:{c1}; --c2:{c2}; --icon:{_qa_icon(icon)};}}\n'
                f'.stApp .st-key-qx_{key} button p::after {{content:"{sub}";}}\n')
    return f"<style>{css}</style>"


def page_dashboard(c, a):
    premium_header(c, a)
    html(quick_actions_css())
    with st.container(key="qxrow"):
        for col, (key, title, _, page, *_rest) in zip(st.columns(4), QUICK_ACTIONS):
            col.button(title, key=f"qx_{key}", on_click=go_page,
                       args=("customer_page", page,
                             "history_page" if page == "Transaction history" else None))


# ----- profile -----
def opening_date(a, history):
    """Account creation date = date of the initial deposit transaction."""
    stamp = _opened_stamp(a, history)
    return day_label(stamp) if stamp else "—"


def copy_button(text):
    """Small working copy-to-clipboard button (a tiny iframe, because Streamlit can't copy by itself)."""
    components.html(
        '<style>html,body{margin:0;background:transparent}'
        'button{width:38px;height:38px;border-radius:11px;cursor:pointer;color:#a78bfa;'
        'background:rgba(139,124,248,.18);border:1px solid rgba(167,139,250,.45);display:grid;place-items:center;'
        'transition:transform .15s,border-color .15s}'
        'button:hover{transform:scale(1.07);border-color:#a78bfa}</style>'
        '<button id="b" title="Copy account number" aria-label="Copy account number"></button>'
        '<script>'
        'const T=' + repr(text) + ';'
        'const COPY=\'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/></svg>\';'
        'const OK=\'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>\';'
        'const b=document.getElementById("b");b.innerHTML=COPY;'
        'b.onclick=async()=>{try{await navigator.clipboard.writeText(T)}catch(e){'
        'const t=document.createElement("textarea");t.value=T;document.body.appendChild(t);t.select();'
        'document.execCommand("copy");t.remove()}'
        'b.innerHTML=OK;setTimeout(()=>b.innerHTML=COPY,1400)};'
        '</script>',
        height=38, width=38)


def pf_stats(items):
    """Three icon cards. items: (icon, label, value)."""
    cells = "".join(f'<div class="pfs"><div class="pfs-ic">{svg(i, 22)}</div>'
                    f'<div><small>{k}</small><b>{escape(str(v))}</b></div></div>' for i, k, v in items)
    html(f'<div class="pfs-grid">{cells}</div>')


def pf_rows(items):
    """Label / value rows. items: (icon, label, value) - value is plain text, escaped here."""
    return "".join(f'<div class="pfr"><div class="pfr-ic">{svg(i, 18)}</div><span class="pfr-k">{k}</span>'
                   f'<span class="pfr-v">{escape(str(v))}</span></div>' for i, k, v in items)


WAVE = ('<svg class="pf-wave" viewBox="0 0 400 120" preserveAspectRatio="none" aria-hidden="true">'
        '<path d="M0 100C80 20 160 20 240 70S360 110 400 50V120H0Z" fill="rgba(255,255,255,.07)"/>'
        '<path d="M0 108C100 48 180 38 260 78S360 100 400 68" fill="none" stroke="rgba(255,255,255,.38)" stroke-width="1.5"/>'
        '<path d="M0 116C110 66 190 58 270 92S365 108 400 86" fill="none" stroke="rgba(167,139,250,.5)" stroke-width="1.2"/></svg>')


def page_profile(c, a):
    """My Profile: header card, 3 stat cards, personal information and account details. No edit buttons."""
    history = bank_trans.get_transaction_history(a["account_number"])
    active = a["status"] == "active"
    last = day_label(str(history[-1]["date_time"])) if history else "No activity"

    # header card
    html('<div class="pf-head">' + WAVE +
         f'<div class="pf-avatar">{escape(initials(c["full_name"]))}</div>'
         f'<div><div class="pf-name">{escape(c["full_name"])}</div>'
         f'<div class="pf-sub">SmartBank Member &nbsp;•&nbsp; {dashed(a["account_number"])}</div></div>'
         f'<div class="pf-pill{"" if active else " off"}">● {escape(a["status"].capitalize())}</div></div>')

    # stat cards
    pf_stats([("wallet",   "Account Balance",    f"PKR {a['balance']:,}"),
              ("swap",     "Total Transactions", len(history)),
              ("calendar", "Last Activity",      last)])

    # two detail cards side by side (stack on small screens)
    with st.container(key="pfcols"):
        left, right = st.columns(2)
        with left:
            with st.container(key="pf_personal"):
                html('<div class="pfc"><div class="pfc-t">' + svg("user", 18) + 'Personal Information</div>' +
                     pf_rows([("user", "Full Name", c["full_name"]),
                              ("mail", "Email",     c["email"]),
                              ("phone", "Phone",    c["phone"]),
                              ("pin",  "Address",   c["address"])]) + '</div>')
        with right:
            with st.container(key="pf_account"):
                pill = f'<span class="pfr-pill{"" if active else " off"}">{escape(a["status"].capitalize())}</span>'
                html('<div class="pfc"><div class="pfc-t">' + svg("wallet", 18) + 'Account Details</div>'
                     f'<div class="pfr"><div class="pfr-ic">{svg("wallet", 18)}</div><span class="pfr-k">Account Number</span>'
                     f'<span class="pfr-v gap">{dashed(a["account_number"])}</span></div>'
                     f'<div class="pfr"><div class="pfr-ic">{svg("shield", 18)}</div><span class="pfr-k">Account Status</span>'
                     f'<span class="pfr-v">{pill}</span></div>'
                     f'<div class="pfr"><div class="pfr-ic">{svg("calendar", 18)}</div><span class="pfr-k">Account Opening Date</span>'
                     f'<span class="pfr-v">{escape(opening_date(a, history))}</span></div></div>')
                copy_button(dashed(a["account_number"]))


# ----- update information -----
def _line_icon(paths, size=22):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')

DOC_PATH  = '<path d="M6 3h9l4 4v14H6z"/><path d="M9 11h7M9 15h7"/>'
INFO_PATH = '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>'
SAVE_URL  = "data:image/svg+xml," + quote(_line_icon('<path d="M5 3h12l3 3v15H5z"/><path d="M8 3v5h8V3M8 21v-7h9v7"/>'))

UPD_CSS = """<style>
.stApp .block-container:has(.st-key-upd) {max-width:1000px;}
.upd-hero {min-height:96px;}
.stApp .block-container .st-key-upd [data-testid="stHorizontalBlock"] {flex-wrap:wrap; align-items:stretch; gap:16px;}
.stApp .block-container .st-key-upd [data-testid="stHorizontalBlock"] > div:first-child {flex:1 1 230px!important;}
.stApp .block-container .st-key-upd [data-testid="stHorizontalBlock"] > div:last-child {flex:2.4 1 420px!important;}
.stApp .st-key-upd [data-testid="stColumn"] div:has(> .st-key-upd_side),
.stApp .st-key-upd [data-testid="stColumn"] div:has(> .st-key-upd_main) {flex:1; display:flex; flex-direction:column;}
.stApp .st-key-upd_side, .stApp .st-key-upd_main {flex:1; box-sizing:border-box; padding:20px; border-radius:18px;
border:1px solid color-mix(in srgb,#8b5cf6 35%,transparent); box-shadow:0 14px 34px rgba(49,46,129,.22);}
.stApp .st-key-upd_side {background:linear-gradient(170deg,color-mix(in srgb,#6d28d9 38%,var(--card)),color-mix(in srgb,#6d28d9 12%,var(--card)));}
.stApp .st-key-upd_main {background:linear-gradient(160deg,color-mix(in srgb,#6366f1 12%,var(--card)),var(--card));}
.upd-t {display:flex; align-items:center; gap:12px; min-height:34px; font-weight:700; font-size:1.02rem; color:var(--text);}
.upd-badge {margin-left:auto; display:flex; align-items:center; gap:6px; padding:6px 14px; border-radius:10px; font-size:.76rem;
color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.upd-badge.on {color:#f5a524; background:var(--warn-bg); border-color:var(--warn-bd);}
.upd-who {text-align:center; color:var(--text); padding-top:20px;}
.upd-av {width:92px; height:92px; margin:0 auto 18px; display:grid; place-items:center; border-radius:50%; color:#fff;
font-size:1.9rem; font-weight:800; background:linear-gradient(135deg,#4f46e5,#9333ea); border:2px solid rgba(196,181,253,.6);
box-shadow:0 0 30px rgba(139,92,246,.55);}
.upd-who h4 {margin:0 0 10px; padding:0; font-size:1.1rem; color:var(--text);}
.upd-who small {display:block; color:var(--muted); margin-bottom:8px;}
.upd-num {display:inline-block; padding:7px 16px; border-radius:999px; background:var(--tile); border:1px solid var(--line);
font-size:.82rem; font-variant-numeric:tabular-nums; white-space:nowrap;}
.upd-who hr {margin:22px 0 18px; border:0; border-top:1px solid var(--line);}
.upd-state {display:inline-block; padding:6px 16px; border-radius:999px; font-size:.78rem; font-weight:700;
color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.upd-state.off {color:var(--bad); background:var(--err-bg); border-color:var(--err-bd);}
.stApp .st-key-upd_main input {padding-left:46px!important; background-repeat:no-repeat!important;
background-position:14px center!important; background-size:18px!important;}
.stApp [class*="st-key-upd_phone_"] input {background-image:var(--c-phone)!important;}
.stApp [class*="st-key-upd_email_"] input {background-image:var(--c-mail)!important;}
.stApp [class*="st-key-upd_addr_"] input {background-image:var(--c-pin)!important;}
.upd-note {display:flex; align-items:center; gap:12px; margin-top:8px; padding:12px 16px; border-radius:12px;
background:var(--tile); border:1px solid var(--line); font-size:.76rem; color:var(--muted);}
.upd-note svg {flex:none;}
.stApp .st-key-pw_old input, .stApp .st-key-pw_new input {background-image:var(--c-lock)!important;}
.stApp .st-key-pw_conf input {background-image:var(--c-shield)!important;}
.stApp .st-key-save_info button, .stApp .st-key-save_pw button {min-height:50px; border:0; color:#fff;
background:linear-gradient(90deg,#4f46e5,#7c3aed 55%,#a855f7); box-shadow:0 10px 26px rgba(139,92,246,.45);}
</style>"""


def account_summary(c, account):
    """Left-hand card shared by Update Information and Change Password."""
    active = account["status"] == "active"
    with st.container(key="upd_side"):
        html(f'<div class="upd-t">{svg("user", 22)}Account Summary</div>'
             f'<div class="upd-who"><div class="upd-av">{escape(initials(c["full_name"]))}</div>'
             f'<h4>{escape(c["full_name"])}</h4><small>Account Number</small>'
             f'<span class="upd-num">{dashed(account["account_number"])}</span><hr>'
             f'<span class="upd-state{"" if active else " off"}">● '
             f'{"Active" if active else "Blocked"} Account</span></div>')


def page_update_info(c):
    cid     = c["customer_id"]
    account = current_account()

    html(UPD_CSS)
    html('<div class="hero ic upd-hero">' + WAVE +
         f'<div class="hero-ic">{_line_icon(DOC_PATH, 24)}</div>'
         '<div><h1>Update Information</h1><p>Keep your contact details current and accurate.</p></div></div>')

    with st.container(key="upd"):
        left, right = st.columns(2)
        with left:
            account_summary(c, account)
        with right:
            with st.container(key="upd_main"):
                head  = st.empty()
                phone   = st.text_input("Phone Number",  value=c["phone"],   key=f"upd_phone_{cid}", max_chars=11).strip()
                email   = st.text_input("Email Address", value=c["email"],   key=f"upd_email_{cid}").strip()
                address = st.text_input("Address",       value=c["address"], key=f"upd_addr_{cid}").strip()
                changed = (phone, email, address) != (c["phone"], c["email"], c["address"])
                badge   = ('<span class="upd-badge on">● Unsaved changes</span>' if changed
                           else f'<span class="upd-badge">{svg("check", 14)}Details are up to date</span>')
                head.markdown(f'<div class="upd-t">{svg("user", 22)}Contact Details{badge}</div>',
                              unsafe_allow_html=True)
                html(f'<div class="upd-note">{_line_icon(INFO_PATH, 18)}<span>Phone must start with 03 and have '
                     '11 digits. Email must end with @gmail.com or @yahoo.com.</span></div>')
                if st.button("Save Changes", type="primary", key="save_info"):
                    if not changed:
                        toast("There are no changes to save.", "info")
                    elif not (phone and email and address):
                        toast("Please fill in all fields.")
                    elif not valid_email(email):
                        toast("Email must end with @gmail.com or @yahoo.com")
                    elif not valid_phone(phone):
                        toast("Phone number must start with 03 and be 11 digits long.")
                    else:
                        success, result = account_mgmt.update_customer_info(cid, phone, email, address)
                        if success:
                            flash("Your details have been updated.")
                            st.rerun()
                        else:
                            toast(result)


# ----- deposit / withdraw -----
QUICK_AMOUNTS = (1000, 5000, 10000, 25000)

MONEY = {
    "deposit": dict(title="Deposit money", sub="Add funds to your account.", icon="deposit", label="Deposit",
                    tone="dep", name="Deposit", sign=1, action=bank_trans.deposit,
                    recent="Recent deposits", empty_title="No deposits yet",
                    empty_text="Your deposits will show up here."),
    "withdraw": dict(title="Withdraw money", sub="Take funds from your account.", icon="withdraw", label="Withdraw",
                     tone="wd", name="Withdrawal", sign=-1, action=bank_trans.withdraw,
                     recent="Recent withdrawals", empty_title="No withdrawals yet",
                     empty_text="Your withdrawals will show up here."),
}


def add_amount(key, value):
    st.session_state[key] = float(st.session_state.get(key) or 0) + value


def wallet_card(c, a, tone):
    tag = "Deposit" if tone == "dep" else "Withdraw"
    html(f'<div class="nb-card nb-{tone}"><span class="nb-shine"></span>'
         f'<div class="nb-line nb-between"><div class="nb-brand">{solid("bank", 20)}SmartBank</div>'
         f'<div class="nb-status">{tag}</div></div>'
         f'<div class="nb-line">{CHIP}<div><div class="nb-label">Account holder</div>'
         f'<div class="nb-name">{escape(c["full_name"])}</div></div></div>'
         f'<div><div class="nb-label">Available balance</div>'
         f'<div class="nb-money"><span class="nb-cur">PKR</span>{a["balance"]:,}</div></div>'
         f'<div class="nb-line nb-between"><div class="nb-num">{dashed(a["account_number"])}</div>'
         '<div class="nb-circles"><i></i><i></i></div></div></div>')


def money_page(c, kind):
    cfg = MONEY[kind]
    akey = f"amt_{kind}"
    # a widget's value can only be changed before it is drawn, so a finished transaction sets a flag
    # and the amount is reset here on the next run
    if st.session_state.pop(f"reset_{kind}", False):
        st.session_state[akey] = 0.0

    hero(cfg["title"], cfg["sub"], cfg["icon"])
    account = current_account()
    history = bank_trans.get_transaction_history(account["account_number"])

    with st.container(key="money"):
        left, right = st.columns(2)
        with left:
            wallet_card(c, account, cfg["tone"])
        with right:
            with card():
                amount = st.number_input("Amount (PKR)", min_value=1, step=1, key=akey)
                with st.container(key="chips"):
                    for col, v in zip(st.columns(len(QUICK_AMOUNTS)), QUICK_AMOUNTS):
                        col.button(f"+{v // 1000}K", key=f"chip_{kind}_{v}", on_click=add_amount, args=(akey, v))

                balance = account["balance"]
                after = balance + cfg["sign"] * amount
                over = kind == "withdraw" and amount > balance
                sign, tone = ("+", "good") if cfg["sign"] > 0 else ("−", "bad")
                html('<div class="calc">'
                     f'<div><span>Current balance</span><b>PKR {balance:,}</b></div>'
                     f'<div><span>{cfg["name"]} amount</span><b class="{tone}">{sign} PKR {amount:,}</b></div>'
                     f'<div class="total"><span>Balance after</span><b class="{"bad" if over else ""}">PKR {after:,}</b></div>'
                     '</div>')
                if over:
                    html('<div class="calc-hint">This amount is more than your available balance.</div>')

                if st.button(cfg["label"], type="primary", key=f"do_{kind}"):
                    if amount <= 0:
                        toast("Amount must be greater than zero.")
                    elif over:
                        toast("Insufficient balance for this withdrawal.")
                    else:
                        success, result = cfg["action"](account["account_number"], amount)
                        if success:
                            st.session_state[f"reset_{kind}"] = True
                            flash(f"{cfg['name']} of PKR {amount:,} completed.")
                            st.rerun()   # re-render the whole page so the wallet card shows the new balance
                        else:
                            toast(result)

    recent = [t for t in history[::-1] if (t["type"] == "Deposit") == (kind == "deposit")][:3]
    section("receipt", cfg["recent"])
    if recent:
        txn_rows(recent)
    else:
        empty_state("receipt", cfg["empty_title"], cfg["empty_text"])


# ----- deposit page -----
DEP_CSS = """<style>
/* PKR sits to the left of the clear (x) icon */
.stApp .st-key-amt_deposit [data-testid="stNumberInputContainer"]::after {right:44px;}
.stApp .st-key-amt_deposit input {padding-right:84px!important;}
/* hide the built-in + and − stepper buttons */
.stApp .st-key-amt_deposit [data-testid="stNumberInputStepUp"],
.stApp .st-key-amt_deposit [data-testid="stNumberInputStepDown"] {display:none!important;}
/* amount block has the same height as the ATM card */
.stApp .dep-atm {height:310px; min-height:310px;}
.stApp .st-key-dep_form {box-sizing:border-box; min-height:310px; background:var(--card);
border:1px solid var(--line); border-radius:20px; padding:16px; justify-content:space-between;}
@media (min-width:700px) {.stApp .st-key-dep_form {height:310px;}}
/* three rows visible, scroll for the rest */
.stApp .dtab-wrap {max-height:202px; overflow:auto; scrollbar-width:thin; scrollbar-color:var(--line) transparent;}
.stApp .dtab {border-collapse:collapse; width:100%; margin:0;}
.stApp .dtab :is(thead,tbody,tr,th,td) {border:0;}
.stApp .dtab th {position:sticky; top:0; z-index:2; height:44px; padding:0 14px;
    background:var(--card); border-bottom:2px solid var(--line);
    text-align:left; font-size:.78rem; font-weight:700; color:var(--muted);}
.stApp .dtab td {height:52px; padding:0 14px; border-bottom:1px solid var(--line); font-size:.85rem;}
.stApp .dtab tbody tr:last-child td {border-bottom:0;}
</style>"""

LIVE_JS = """<script>
const doc = window.parent.document;
const money = n => "PKR " + n.toLocaleString("en-US", {minimumFractionDigits: 0, maximumFractionDigits: 0});
setInterval(() => {
    const input = doc.querySelector(".st-key-amt_deposit input");
    const box = doc.querySelector(".dsum");
    if (!input || !box) return;
    const amount = Number(input.value) || 0;
    const values = [amount, Number(box.dataset.balance) + amount];
    box.querySelectorAll("b").forEach((b, i) => {
        const text = money(values[i]);
        if (b.firstChild && b.firstChild.nodeValue !== text) b.firstChild.nodeValue = text;
    });
}, 100);
</script>"""

DEP_ART = ('<svg class="dep-art" viewBox="0 0 220 110" aria-hidden="true">'
           '<defs><linearGradient id="dw1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#4338ca"/></linearGradient>'
           '<linearGradient id="dw2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fde68a"/><stop offset="1" stop-color="#d97706"/></linearGradient></defs>'
           '<g transform="rotate(-8 110 70)">'
           '<rect x="50" y="38" width="130" height="72" rx="14" fill="url(#dw1)"/>'
           '<rect x="50" y="38" width="130" height="72" rx="14" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="1.5"/>'
           '<path d="M50 56h130" stroke="rgba(255,255,255,.25)" stroke-width="1.5"/>'
           '<rect x="140" y="62" width="48" height="26" rx="9" fill="#4c1d95" stroke="rgba(255,255,255,.35)"/>'
           '<circle cx="154" cy="75" r="4.5" fill="url(#dw2)"/></g>'
           '<circle cx="150" cy="26" r="15" fill="url(#dw2)"/><circle cx="150" cy="26" r="10" fill="none" stroke="#b45309" stroke-opacity=".5" stroke-width="1.5"/>'
           '<circle cx="186" cy="48" r="11" fill="url(#dw2)"/><circle cx="186" cy="48" r="7" fill="none" stroke="#b45309" stroke-opacity=".5" stroke-width="1.2"/>'
           '</svg>')


def deposit_page(c):
    akey = "amt_deposit"
    if st.session_state.pop("reset_deposit", False):
        st.session_state[akey] = None

    html(DEP_CSS)
    hero("Deposit Money", "Add funds to your account quickly and securely.", "deposit", cls="dep-hero")

    account = current_account()
    history = bank_trans.get_transaction_history(account["account_number"])
    active = account["status"] == "active"

    with st.container(key="money"):
        left, right = st.columns(2)
        with left:
            html('<div class="nb-card nb-bank dep-atm"><span class="nb-shine"></span>'
                 f'<div class="nb-line nb-between"><div class="nb-brand">{solid("bank", 20)}SmartBank</div>'
                 f'<div class="nb-status{"" if active else " off"}">● {escape(account["status"].capitalize())}</div></div>'
                 f'<div class="nb-line">{CHIP}<div><div class="nb-label">Account Holder</div>'
                 f'<div class="nb-name">{escape(c["full_name"])}</div></div></div>'
                 f'<div><div class="nb-label">Available Balance</div>'
                 f'<div class="nb-money"><span class="nb-cur">PKR</span>{account["balance"]:,}</div></div>'
                 f'<div class="nb-line nb-between"><div class="nb-num">{dashed(account["account_number"])}</div>'
                 '<div class="nb-circles"><i></i><i></i></div></div></div>')
        with right:
            with st.container(key="dep_form"):
                html(f'<div class="dep-card-h"><div class="hero-ic">{svg("deposit", 20)}</div>'
                     '<div><b>Enter Deposit Amount</b><small>Amount in PKR</small></div></div>')
                amount = st.number_input("Deposit amount (PKR)", min_value=1, step=1, value=None, key=akey,
                                         placeholder="", label_visibility="collapsed")
                amt = int(amount) if amount else 0
                html(f'<div class="dsum" data-balance="{account["balance"]}">'
                     f'<div>{svg("plus", 18)}<span>Deposit Amount</span><b class="good">PKR {amt:,}</b></div>'
                     f'<div>{svg("wallet", 18)}<span>Balance After Deposit</span><b>PKR {account["balance"] + amt:,}</b></div>'
                     '</div>')
                if st.button("Deposit Now", type="primary", key="do_deposit"):
                    if amt <= 0:
                        toast("Amount must be greater than zero.")
                    else:
                        success, result = bank_trans.deposit(account["account_number"], amt)
                        if success:
                            st.session_state["reset_deposit"] = True
                            flash(f"Deposit of PKR {amt:,} completed.")
                            st.rerun()
                        else:
                            toast(result)

    # all deposits, newest first; table shows 3 rows and scrolls for the rest
    deposits = [t for t in history[::-1] if t["type"] == "Deposit"]
    head, more = st.columns([3, 1])
    with head:
        html(f'<div class="dep-title">{svg("receipt", 18)}Recent Deposits</div>')
    with more:
        st.button("View All", key="dep_viewall", on_click=go_page,
                  args=("customer_page", "Transaction history", "history_page"))
    if deposits:
        rows = "".join(
            f'<tr><td>{i}</td>'
            f'<td>{svg("calendar", 16)}{escape(str(t["date_time"])[:10])}</td>'
            f'<td>{escape(fmt_time(t["date_time"]))}</td>'
            f'<td><span class="dt-badge">{svg("arrow-down", 16)}</span>Deposit</td>'
            f'<td class="good">+ PKR {t["amount"]:,}</td>'
            f'<td>PKR {t["balance_after"]:,}</td>'
            f'<td><span class="dt-ok">{svg("check", 12)}Successful</span></td></tr>'
            for i, t in enumerate(deposits, 1))
        html('<div class="dtab-wrap"><table class="dtab"><thead><tr><th>#</th><th>Date</th>'
             '<th>Time</th><th>Transaction Type</th><th>Amount</th><th>Balance After</th><th>Status</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div>')
    else:
        empty_state("receipt", "No deposits yet", "Your deposits will show up here.")
    components.html(LIVE_JS, height=0)


# ----- withdraw page -----
WDR_CSS = """<style>
/* PKR label — sits left of the × clear button */
.stApp .st-key-amt_withdraw [data-testid="stNumberInputContainer"] {position:relative;}
.stApp .st-key-amt_withdraw [data-testid="stNumberInputContainer"]::after {content:"PKR"; position:absolute; right:44px; top:50%; transform:translateY(-50%); font-size:.8rem; font-weight:700; color:var(--muted); pointer-events:none;}
.stApp .st-key-amt_withdraw input {padding-right:84px!important;}
/* hide the built-in + and − stepper buttons */
.stApp .st-key-amt_withdraw [data-testid="stNumberInputStepUp"],
.stApp .st-key-amt_withdraw [data-testid="stNumberInputStepDown"] {display:none!important;}
.stApp .wdr-atm {height:310px; min-height:310px;}
.stApp .st-key-wdr_form {box-sizing:border-box; min-height:310px; background:var(--card);
border:1px solid var(--line); border-radius:20px; padding:16px;
display:flex; flex-direction:column; justify-content:space-between;}
@media (min-width:700px) {.stApp .st-key-wdr_form {height:310px;}}
/* three rows visible, scroll for the rest — exact same as deposit */
.stApp .dtab-wrap {max-height:202px; overflow:auto; scrollbar-width:thin; scrollbar-color:var(--line) transparent;}
.stApp .dtab {border-collapse:collapse; width:100%; margin:0;}
.stApp .dtab :is(thead,tbody,tr,th,td) {border:0;}
.stApp .dtab th {position:sticky; top:0; z-index:2; height:44px; padding:0 14px;
    background:var(--card); border-bottom:2px solid var(--line);
    text-align:left; font-size:.78rem; font-weight:700; color:var(--muted);}
.stApp .dtab td {height:52px; padding:0 14px; border-bottom:1px solid var(--line); font-size:.85rem;}
.stApp .dtab tbody tr:last-child td {border-bottom:0;}
/* withdrawal badge: red instead of green */
.stApp .dtab .dt-badge.wdr {color:var(--bad); background:var(--err-bg); border-color:var(--err-bd);}
</style>"""

WDR_LIVE_JS = """<script>
const doc = window.parent.document;
const money = n => "PKR " + n.toLocaleString("en-US", {minimumFractionDigits: 0, maximumFractionDigits: 0});
setInterval(() => {
    const input = doc.querySelector(".st-key-amt_withdraw input");
    const box = doc.querySelector(".st-key-wdr_form .dsum");
    if (!input || !box) return;
    const amount = Math.floor(Number(input.value) || 0);
    const balance = Math.floor(Number(box.dataset.balance) || 0);
    const after = Math.max(0, balance - amount);
    box.querySelectorAll("b").forEach((b, i) => {
        const text = money(i === 0 ? amount : after);
        if (b.firstChild && b.firstChild.nodeValue !== text) b.firstChild.nodeValue = text;
    });
}, 100);
</script>"""


def withdraw_page(c):
    akey = "amt_withdraw"
    if st.session_state.pop("reset_withdraw", False):
        st.session_state[akey] = None

    html(WDR_CSS)
    hero("Withdraw Money", "Take funds from your account quickly and securely.", "withdraw")

    account = current_account()
    history = bank_trans.get_transaction_history(account["account_number"])
    active = account["status"] == "active"

    with st.container(key="money"):
        left, right = st.columns(2)
        with left:
            html('<div class="nb-card nb-bank wdr-atm"><span class="nb-shine"></span>'
                 f'<div class="nb-line nb-between"><div class="nb-brand">{solid("bank", 20)}SmartBank</div>'
                 f'<div class="nb-status{"" if active else " off"}">● {escape(account["status"].capitalize())}</div></div>'
                 f'<div class="nb-line">{CHIP}<div><div class="nb-label">Account Holder</div>'
                 f'<div class="nb-name">{escape(c["full_name"])}</div></div></div>'
                 f'<div><div class="nb-label">Available Balance</div>'
                 f'<div class="nb-money"><span class="nb-cur">PKR</span>{account["balance"]:,}</div></div>'
                 f'<div class="nb-line nb-between"><div class="nb-num">{dashed(account["account_number"])}</div>'
                 '<div class="nb-circles"><i></i><i></i></div></div></div>')
        with right:
            with st.container(key="wdr_form"):
                html(f'<div class="dep-card-h"><div class="hero-ic">{svg("withdraw", 20)}</div>'
                     '<div><b>Enter Withdraw Amount</b><small>Amount in PKR</small></div></div>')
                amount = st.number_input("Withdraw amount (PKR)", min_value=1, step=1, value=None, key=akey,
                                         placeholder="", label_visibility="collapsed")
                amt = int(amount) if amount else 0
                over = amt > account["balance"]
                html(f'<div class="dsum" data-balance="{account["balance"]}" data-sign="-1">'
                     f'<div>{svg("minus", 18)}<span>Withdraw Amount</span><b class="bad">PKR {amt:,}</b></div>'
                     f'<div>{svg("wallet", 18)}<span>Balance After Withdraw</span><b class="{"bad" if over else ""}">PKR {account["balance"] - amt:,}</b></div>'
                     '</div>')
                if st.button("Withdraw Now", type="primary", key="do_withdraw"):
                    if amt <= 0:
                        toast("Amount must be greater than zero.")
                    elif over:
                        toast("Amount exceeds available balance.")
                    else:
                        success, result = bank_trans.withdraw(account["account_number"], amt)
                        if success:
                            st.session_state["reset_withdraw"] = True
                            flash(f"Withdrawal of PKR {amt:,} completed.")
                            st.rerun()
                        else:
                            toast(result)

    # all withdrawals, newest first; table shows 3 rows and scrolls for the rest
    withdrawals = [t for t in history[::-1] if t["type"] == "Withdrawal"]
    head, more = st.columns([3, 1])
    with head:
        html(f'<div class="dep-title">{svg("receipt", 18)}Recent Withdrawals</div>')
    with more:
        st.button("View All", key="wdr_viewall", on_click=go_page,
                  args=("customer_page", "Transaction history", "history_page"))
    if withdrawals:
        rows = "".join(
            f'<tr><td>{i}</td>'
            f'<td>{svg("calendar", 16)}{escape(str(t["date_time"])[:10])}</td>'
            f'<td>{escape(fmt_time(t["date_time"]))}</td>'
            f'<td><span class="dt-badge wdr">{svg("arrow-up", 16)}</span>Withdrawal</td>'
            f'<td class="bad">− PKR {t["amount"]:,}</td>'
            f'<td>PKR {t["balance_after"]:,}</td>'
            f'<td><span class="dt-ok">{svg("check", 12)}Successful</span></td></tr>'
            for i, t in enumerate(withdrawals, 1))
        html('<div class="dtab-wrap"><table class="dtab"><thead><tr><th>#</th><th>Date</th>'
             '<th>Time</th><th>Transaction Type</th><th>Amount</th><th>Balance After</th><th>Status</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div>')
    else:
        empty_state("receipt", "No withdrawals yet", "Your withdrawals will show up here.")
    components.html(WDR_LIVE_JS, height=0)


# ----- transaction history -----
import calendar as _cal

HIST_CSS = """<style>
.stApp .block-container:has(.st-key-hist) {max-width:1000px;}
.hs {display:grid; grid-template-columns:repeat(3,1fr); gap:14px;}
.hs > div {--t:#8b5cf6; position:relative; overflow:hidden; display:flex; align-items:center; gap:16px; padding:18px 20px; border-radius:18px; border:1px solid color-mix(in srgb,var(--t) 40%,transparent);background:linear-gradient(135deg,color-mix(in srgb,var(--t) 24%,var(--card)),var(--card) 70%);box-shadow:0 10px 24px color-mix(in srgb,var(--t) 18%,transparent), inset 0 1px 0 rgba(255,255,255,.08);transition:transform .2s ease, box-shadow .2s ease;}
.hs > div:hover {transform:translateY(-3px); box-shadow:0 16px 32px color-mix(in srgb,var(--t) 30%,transparent);}
.hs > div::after {content:""; position:absolute; width:110px; height:110px; right:-35px; top:-45px;border-radius:50%; background:var(--t); opacity:.12;}
.hs i {width:50px; height:50px; flex:none; display:grid; place-items:center; border:0; border-radius:15px; color:#fff;background:linear-gradient(135deg,var(--t),color-mix(in srgb,var(--t) 60%,#1e1b4b));box-shadow:0 8px 18px color-mix(in srgb,var(--t) 40%,transparent);}
.hs small {display:block; color:var(--muted); font-size:.78rem; font-weight:600;}
.hs b {display:block; font-size:1.45rem; line-height:1.3; color:var(--text); font-family:'Space Grotesk',sans-serif;}
.hs .in {--t:#10b981;} .hs .out {--t:#ec4899;} .hs .in b, .hs .out b {color:var(--t);}
.stApp .block-container .st-key-hbar [data-testid="stHorizontalBlock"] > div:nth-child(-n+3) {width:160px!important;}
.stApp .block-container .st-key-hbar [data-testid="stHorizontalBlock"] > div:last-child {width:200px!important; margin-left:auto;}
.stApp [class*="st-key-flt_"] button::before {content:""; width:16px; height:16px; background:currentColor; -webkit-mask:var(--m) center/contain no-repeat; mask:var(--m) center/contain no-repeat;}
.stApp .st-key-flt_all {--m:var(--i-dashboard);} .stApp .st-key-flt_deposits {--m:var(--i-arrow-down);} .stApp .st-key-flt_withdrawals {--m:var(--i-arrow-up);}
.stApp .st-key-hbar [data-testid="stPopover"] button {width:100%; min-height:42px; border-radius:12px; background:var(--card); color:var(--text); border:1px solid var(--line);}
.ht {border:1px solid var(--line); border-radius:14px; background:var(--card); font-size:.8rem; color:var(--text);}
.hr {display:grid; grid-template-columns:28px 1.3fr 1.6fr 1.15fr 1.1fr 1fr 34px; gap:8px; align-items:center; padding:0 14px; height:56px;}
.hr + .hr {border-top:1px solid var(--line);}
.hr.h {height:42px; color:var(--muted); font-weight:700; background:var(--tile); border-radius:13px 13px 0 0;}
.hr span {white-space:nowrap; display:flex; align-items:center; gap:8px;}
.hr .ti {width:30px; height:30px; justify-content:center; border-radius:9px; border:1px solid currentColor;}
.ok {padding:3px 10px; border-radius:8px; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd); font-size:.72rem; font-weight:700;}
.hr details {position:relative;}
.hr summary {list-style:none; cursor:pointer; width:32px; height:32px; display:grid; place-items:center; border-radius:9px; background:var(--tile); border:1px solid var(--line);}
.hr summary::-webkit-details-marker {display:none;}
.rc {position:absolute; right:40px; top:-30px; z-index:20; width:220px; padding:12px 14px; line-height:1.8; background:var(--card); border:1px solid var(--accent); border-radius:12px; box-shadow:0 14px 34px rgba(0,0,0,.45);}
@media (max-width:700px) {.hs {grid-template-columns:1fr;} .ht {overflow-x:auto;} .hr {min-width:660px;}}
.ht {max-height:322px; overflow-y:auto; scrollbar-width:thin; scrollbar-color:var(--line) transparent;}
.hr.h {position:sticky; top:0; z-index:30; background:linear-gradient(var(--tile),var(--tile)),var(--card);}
.hr .rc {top:-6px; width:auto; white-space:nowrap; padding:4px 12px; line-height:1.5; font-size:.72rem;}
/* receipt card */
.hr details[open] summary {position:fixed; inset:0; width:auto; height:auto; z-index:999998; border:0; border-radius:0; background:rgba(3,2,15,.65); cursor:default;}
.hr details[open] summary svg {display:none;}
.hr details .rc {position:fixed; top:50%; left:50%; right:auto; transform:translate(-50%,-50%); z-index:999999; box-sizing:border-box; width:min(90vw,340px); padding:22px 24px 16px; text-align:center; white-space:normal; font-size:.85rem; line-height:1.4; border-radius:20px; border:1px solid var(--line); border-top:4px solid var(--accent); background:var(--card); box-shadow:0 30px 70px rgba(0,0,0,.55);}
.rc-ic {width:52px; height:52px; margin:0 auto 10px; display:grid; place-items:center; border-radius:50%; border:1px solid currentColor; background:var(--tile);}
.rc-title {color:var(--muted); font-weight:600;}
.rc-amt {font-size:1.7rem; margin:2px 0 14px; font-family:'Space Grotesk',sans-serif;}
.rc-row {display:flex; justify-content:space-between; gap:12px; padding:10px 0; border-top:1px dashed var(--line);}
.rc-row > div {color:var(--muted);}
.rc-hint {margin-top:10px; font-size:.72rem; color:var(--muted);}
/* calendar floats over the table without pushing it down */
.stApp .st-key-cal_panel {height:0!important; min-height:0!important; overflow:visible!important; position:relative; z-index:1000;}
.stApp .st-key-cal_panel > div {position:absolute!important; top:0; right:0; width:min(100%,380px)!important; box-sizing:border-box; padding:10px; background:var(--card); border:1px solid var(--line); border-radius:16px; box-shadow:0 22px 50px rgba(0,0,0,.45);}
.stApp .st-key-cal_toggle button {min-height:48px;}
/* separate Date and Time columns */
.stApp .hr {grid-template-columns:28px 1.25fr 1.25fr .9fr 1.1fr 1.05fr 1fr 34px;}
@media (max-width:700px) {.stApp .hr {min-width:760px;}}
</style>"""


def set_filter(value):
    st.session_state.history_filter = value
    st.session_state.history_page = 0




CAL_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0;font-family:Inter,system-ui,sans-serif}
html,body{overflow:hidden;background:var(--card);color:var(--text)}
body{padding:6px}
button{cursor:pointer;background:var(--field);border:1px solid var(--line);color:var(--text);border-radius:8px;padding:5px 10px;font-size:.78rem}
button:hover{border-color:#8b5cf6}
.bar{display:flex;justify-content:space-between;align-items:center;gap:4px;margin-bottom:6px}
.title{font-weight:700;font-size:.88rem}
.grid{display:grid;grid-template-columns:repeat(7,1fr);gap:1px;text-align:center}
.grid span{height:26px;display:grid;place-items:center;font-size:.78rem;border-radius:50%}
.grid .dow{color:var(--muted);font-size:.66rem;font-weight:600;height:22px}
.grid .day{cursor:pointer}
.grid .day:hover,.grid .range{background:var(--tile)}
.grid .sel,.grid .sel:hover,#done{background:linear-gradient(135deg,#4338ca,#8b5cf6);color:#fff;font-weight:700;border:0}
#done:disabled{opacity:.4;cursor:default}
#clr{color:var(--bad)}
#hint{font-size:.68rem;color:var(--muted);flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
</style></head><body>
<div class="bar">
  <button id="py">&laquo;</button><button id="pm">&lsaquo;</button>
  <span class="title" id="title"></span>
  <button id="nm">&rsaquo;</button><button id="ny">&raquo;</button>
</div>
<div class="grid" id="grid"></div>
<div class="bar" style="margin:6px 0 0;flex-wrap:nowrap;gap:6px">
  <span id="hint"></span>
  <span style="display:flex;gap:4px;flex:none"><button id="clr">Clear</button><button id="done">Done &#10003;</button></span>
</div>
<script>
const $ = id => document.getElementById(id);
const send = (type, data) => window.parent.postMessage({isStreamlitMessage:true, type:type, ...data}, "*");
const iso = d => d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
let start="", end="", view=null;
function render(){
  const y=view.getFullYear(), m=view.getMonth();
  $("title").textContent=view.toLocaleString("en-US",{month:"long",year:"numeric"});
  let cells=["Mo","Tu","We","Th","Fr","Sa","Su"].map(n=>`<span class="dow">${n}</span>`).join("");
  cells+="<span></span>".repeat((view.getDay()+6)%7);
  for(let d=1;d<=new Date(y,m+1,0).getDate();d++){
    const day=iso(new Date(y,m,d));
    const cls=day===start||day===end?"sel":start&&end&&day>start&&day<end?"range":"";
    cells+=`<span class="day ${cls}" data-day="${day}">${d}</span>`;
  }
  $("grid").innerHTML=cells;
  $("hint").textContent=!start?"Pick start date":!end?start+" → pick end":start+" → "+end;
  $("done").disabled=!start;
  send("streamlit:setFrameHeight",{height:document.body.scrollHeight+4});
}
$("grid").onclick=e=>{
  const day=e.target.dataset.day;
  if(!day)return;
  if(!start||end){start=day;end="";}
  else if(day<start){end=start;start=day;}
  else{end=day;}
  render();
};
const move=n=>{view=new Date(view.getFullYear(),view.getMonth()+n,1);render();};
$("pm").onclick=()=>move(-1); $("nm").onclick=()=>move(1);
$("py").onclick=()=>move(-12); $("ny").onclick=()=>move(12);
const submit=()=>send("streamlit:setComponentValue",{value:{start:start,end:end||start},dataType:"json"});
$("done").onclick=submit;
$("clr").onclick=()=>{start=end="";render();submit();};
window.addEventListener("message",e=>{
  if(e.data.type!=="streamlit:render")return;
  const a=e.data.args;
  for(const[k,v]of Object.entries(a.colors))document.documentElement.style.setProperty("--"+k,v);
  if(!view){
    start=a.start;end=a.end;
    const d=start?new Date(start+"T00:00:00"):new Date();
    view=new Date(d.getFullYear(),d.getMonth(),1);
  }
  render();
});
send("streamlit:componentReady",{apiVersion:1});
</script></body></html>"""

CAL_DIR = Path(tempfile.gettempdir()) / "smartbank_calendar"
CAL_DIR.mkdir(exist_ok=True)
(CAL_DIR / "index.html").write_text(CAL_HTML, encoding="utf-8")
date_range = components.declare_component("smartbank_calendar", path=str(CAL_DIR))


def calendar_picker():
    """Returns [start, end] as 'YYYY-MM-DD' strings, or [] when no range is applied."""
    chosen = st.session_state.get("cal_applied", [])
    dark   = st.session_state.get("theme", "dark") == "dark"
    colors = dict(part.lstrip("-").split(":", 1) for part in THEMES[dark].split(";") if part.strip())
    value  = date_range(
        colors=colors,
        start=chosen[0] if chosen else "",
        end=chosen[-1]  if chosen else "",
        key="hist_calendar",
        default=None)
    if value is not None:
        new = [value["start"], value["end"]] if value.get("start") else []
        if new != chosen:
            st.session_state.cal_applied = new
            st.rerun()
    return st.session_state.get("cal_applied", [])


def first_page():
    st.session_state.history_page = 0


def page_history():
    hero("Transaction history", "Newest transactions first.", "receipt")
    html(HIST_CSS)
    history = bank_trans.get_transaction_history(current_account()["account_number"])
    money_in  = sum(t["amount"] for t in history if t["type"] == "Deposit")
    money_out = sum(t["amount"] for t in history if t["type"] == "Withdrawal")

    with st.container(key="hist"):
        html('<div class="hs">'
             f'<div class="in"><i>{svg("arrow-down", 24)}</i><span><small>Total Money In</small><b>PKR {money_in:,}</b></span></div>'
             f'<div class="out"><i>{svg("arrow-up", 24)}</i><span><small>Total Money Out</small><b>PKR {money_out:,}</b></span></div>'
             f'<div><i>{svg("receipt", 24)}</i><span><small>Total Transactions</small><b>{len(history)}</b></span></div></div>')

    current = st.session_state.get("history_filter", "All")
    with st.container(key="hbar"):
        cols = st.columns(4)
        for col, name, label in zip(cols,
                                    ("All", "Deposits", "Withdrawals"),
                                    ("All Transactions", "Deposits", "Withdrawals")):
            col.button(label, key=f"flt_{name.lower()}",
                       type="primary" if current == name else "secondary",
                       on_click=set_filter, args=(name,))
        with cols[3]:
            is_open = st.session_state.get("cal_open", False)
            icon = quote(solid("calendar").replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '))
            html('<style>.stApp .st-key-cal_toggle button::before {content:""; width:18px; height:18px; flex:none; '
                 'background:linear-gradient(135deg,#6366f1,#a78bfa); '
                 f'-webkit-mask:url("data:image/svg+xml,{icon}") center/contain no-repeat; '
                 f'mask:url("data:image/svg+xml,{icon}") center/contain no-repeat;}}</style>')
            cols[3].button("Select Date Range ▴" if is_open else "Select Date Range ▾",
                           key="cal_toggle", on_click=go, args=("cal_open", not is_open))
        if st.session_state.get("cal_open", False):
            with st.container(key="cal_panel"):
                st.session_state.hist_dates = calendar_picker()
        dates = st.session_state.get("hist_dates", [])

    items = history[::-1]
    if current != "All":
        items = [t for t in items if (t["type"] == "Deposit") == (current == "Deposits")]
    dates = st.session_state.get("hist_dates", [])
    if not dates:
        dates = st.session_state.get("cal_applied", [])
    # Only apply date filter if dates is a non-empty list with actual string values
    if dates and len(dates) >= 1 and dates[0]:
        start, end = str(dates[0]), str(dates[-1])
        items = [t for t in items if start <= str(t["date_time"])[:10] <= end]

    if not items:
        if dates and dates[0]:
            empty_state("receipt", "No transactions in this date range", "Clear the date filter to see all transactions.")
        else:
            empty_state("receipt", "No transactions yet", "Make a deposit to see it here.")
        return

    rows = ""
    for n, t in enumerate(items, 1):
        incoming = t["type"] == "Deposit"
        tone, sign = ("good", "+") if incoming else ("bad", "−")
        try:
            dt   = datetime.strptime(str(t["date_time"])[:19], "%Y-%m-%d %H:%M:%S")
            date_str = dt.strftime("%d %b %Y")
            time_str = dt.strftime("%I:%M %p")
        except ValueError:
            date_str = str(t["date_time"])[:10]
            time_str = str(t["date_time"])[11:19]
        kind   = escape(str(t["type"]))
        amount = f'{sign} PKR {t["amount"]:,}'
        after  = f'PKR {t["balance_after"]:,}'
        when   = f'{date_str}, {time_str}'
        rows  += (
            f'<div class="hr"><span>{n}</span>'
            f'<span><span class="ti {tone}">{svg("arrow-down" if incoming else "arrow-up", 16)}</span>{kind}</span>'
            f'<span>{svg("calendar", 15)}{escape(date_str)}</span>'
            f'<span>{escape(time_str)}</span>'
            f'<span class="{tone}">{amount}</span><span>{after}</span>'
            f'<span><span class="ok">✔ Completed</span></span>'
            f'<details name="receipt"><summary title="View receipt">{svg("receipt", 16)}</summary>'
            f'<div class="rc"><div class="rc-ic {tone}">{svg("arrow-down" if incoming else "arrow-up", 24)}</div>'
            f'<div class="rc-title">{kind} receipt</div>'
            f'<div class="rc-amt {tone}">{amount}</div>'
            f'<div class="rc-row"><div>Date</div><b>{escape(date_str)}</b></div>'
            f'<div class="rc-row"><div>Time</div><b>{escape(time_str)}</b></div>'
            f'<div class="rc-row"><div>Balance after</div><b>{after}</b></div>'
            f'<div class="rc-row"><div>Status</div><b class="good">✔ Completed</b></div>'
            f'<div class="rc-hint">Click outside to close</div></div></details></div>'
        )
    html('<div class="ht"><div class="hr h"><span>#</span><span>Transaction Type</span>'
         '<span>Date</span><span>Time</span><span>Amount</span><span>Balance After</span>'
         f'<span>Status</span><span></span></div>{rows}</div>')


# ----- change password -----
def page_change_password(c):
    fields = ("pw_old", "pw_new", "pw_conf")
    if st.session_state.pop("pw_reset", False):
        for k in fields:
            st.session_state[k] = ""

    account = current_account()
    html(UPD_CSS)
    hero("Change password", "Use at least 6 characters.", "lock")

    with st.container(key="upd"):
        left, right = st.columns(2)
        with left:
            account_summary(c, account)
        with right:
            with st.container(key="upd_main"):
                html(f'<div class="upd-t">{svg("lock", 22)}Update your password</div>')
                old     = st.text_input("Old password",         type="password", key="pw_old")
                new     = st.text_input("New password",         type="password", key="pw_new")
                confirm = st.text_input("Confirm new password", type="password", key="pw_conf")
                html(f'<div class="upd-note">{_line_icon(INFO_PATH, 18)}'
                     '<span>New password must be at least 6 characters.</span></div>')
                if st.button("Change password", type="primary", key="save_pw"):
                    if not (old and new and confirm):
                        toast("Please fill in all fields.")
                    elif len(new) < 6:
                        toast("Password must be at least 6 characters.")
                    elif new != confirm:
                        toast("New passwords do not match.")
                    else:
                        success, message = auth_system.change_password(st.session_state.customer_id, old, new)
                        if success:
                            st.session_state["pw_reset"] = True
                            flash(message if isinstance(message, str) else "Password changed.")
                            st.rerun()
                        else:
                            toast(message)


# ---------- admin pages ----------
def account_rows(records):
    for r in records:
        tone = "good" if r["status"] == "active" else "bad"
        html(f'<div class="row"><div><b>{escape(r["full_name"])}</b>'
             f'<small>{r["customer_id"]}, account {r["account_number"]}</small></div>'
             f'<div class="right"><b>PKR {r["balance"]:,}</b>'
             f'<small class="{tone}">{r["status"].capitalize()}</small></div></div>')


AA_PER_PAGE = 5
AA_WIDTHS   = [0.5, 3, 1.6, 2.2, 1.5, 1.3]
AA_ROW      = '.stApp .block-container [class*="st-key-aarow"] [data-testid="stHorizontalBlock"]'

AA_USERS = ('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/>'
            '<path d="M15.5 4.8a3.5 3.5 0 0 1 0 6.4M17.5 14.2a6.5 6.5 0 0 1 4 5.8"/>')
AA_CHECK  = '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8 12 3 3 5-6"/>'
AA_BLOCK  = '<circle cx="12" cy="12" r="9"/><path d="M7.5 12h9"/>'
AA_SEARCH = '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>'

def _aa_icon(paths, size=24, color="currentColor"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')

_AA_SEARCH_URL = "data:image/svg+xml," + quote(_aa_icon(AA_SEARCH, 20, "#b9b4e0"))

AA_CSS = ("""<style>
.stApp .block-container:has(.st-key-aatable) {max-width:1320px; padding-top:1rem;}
.aa-flex {display:flex; align-items:center; gap:12px; white-space:nowrap; color:var(--text);}
.aa-av {width:40px; height:40px; flex:none; display:grid; place-items:center; border-radius:50%;
    background:#5b3fc4; color:#fff; font-weight:700; font-size:.85rem;}
.aa-av.sq {border-radius:11px;}
.aa-hero {display:flex; flex-wrap:wrap; align-items:center; gap:28px; padding:20px 26px; margin:8px 0;
    border-radius:16px; color:#fff; background:linear-gradient(100deg,#4330b8,#4a278f); border:1px solid #6d4ee0;}
.aa-hero h2 {margin:0; padding:0; color:#fff; font-size:1.8rem;}
.aa-hero .main {display:flex; align-items:center; gap:24px; margin-right:auto;}
.aa-ic {width:52px; height:52px; display:grid; place-items:center; border-radius:13px; background:rgba(255,255,255,.2);}
.aa-ic.green {background:rgba(52,211,153,.3); color:#6ee7b7;}
.aa-ic.red   {background:rgba(244,63,94,.3);  color:#fb7185;}
.aa-ic.big   {width:88px; height:88px;}
.aa-stat {display:flex; align-items:center; gap:14px;}
.aa-stat b {display:block; font-size:1.5rem;}
.stApp .st-key-aa_status [data-testid="stSelectbox"] > div {
    background:var(--field)!important; border:1px solid var(--line)!important;
    border-radius:12px!important; min-height:48px; display:flex; align-items:center;}
.stApp .st-key-aa_status [data-testid="stSelectbox"] > div * {
    background-color:transparent!important; border-color:transparent!important;
    box-shadow:none!important; color:var(--text)!important;
    -webkit-text-fill-color:var(--text)!important;}
.stApp .st-key-aa_status [data-testid="stSelectbox"] svg {fill:var(--text)!important;}
.stApp .st-key-aa_status [data-testid="stSelectbox"] svg [fill="none"] {fill:none!important;}
.stApp .st-key-aa_status [data-testid="stSelectbox"] > div {padding:0 8px;}
.stApp .st-key-aa_status [data-testid="stSelectbox"] > div > * {width:100%;}
[data-baseweb="popover"] > div, [data-testid="stSelectboxVirtualDropdown"],
[role="listbox"] {background:var(--card)!important;}
[role="option"], [role="option"] * {color:var(--text)!important; background-color:transparent!important;}
[role="option"]:hover, [role="option"][aria-selected="true"] {background:var(--tile)!important;}
.stApp .st-key-aatable {background:var(--card); border:1px solid var(--line);
    border-radius:16px; overflow-x:auto; padding-bottom:20px; gap:0;}
.stApp .st-key-aatable [class*="st-key-aarow"] {min-width:820px; padding:8px 18px; border-bottom:1px solid var(--line);}
.stApp .st-key-aatable .st-key-aarow_head {background:var(--tile); padding:14px 18px; font-weight:700;}
__ROWSEL__ {align-items:center;}
.aa-cell {color:var(--text); font-size:.95rem; white-space:nowrap;}
.aa-right {text-align:right; padding-right:24px; font-weight:700;}
.aa-pill {padding:5px 14px; border-radius:9px; font-size:.8rem; font-weight:700;
    color:var(--good); background:var(--ok-bg);}
.aa-pill.off {color:var(--bad); background:var(--err-bg);}
.stApp [class*="st-key-aapg_"] button {min-height:48px;}
.stApp [data-testid="stSidebar"] .stButton button p, .chip2 {text-transform:capitalize;}
.stApp [data-testid="stSidebar"] .st-key-side_theme button {position:relative;}
.stApp [data-testid="stSidebar"] .st-key-side_theme button::after {
    content:""; position:absolute; right:10px; width:42px; height:24px; border-radius:99px;
    background:radial-gradient(circle at 12px 12px,#fff 9px,transparent 10px),#4a4675;}
.stApp .st-key-aa_term input {
    padding-left:48px!important;
    background:url("__SEARCHURL__") 16px center/20px no-repeat!important;}
.stApp .block-container .st-key-aapager [data-testid="stHorizontalBlock"] {justify-content:center; gap:14px;}
.stApp .block-container .st-key-aapager [data-testid="stHorizontalBlock"] > div {flex:0 0 56px!important; width:56px!important;}
.stApp .block-container .st-key-aapager [data-testid="stHorizontalBlock"] > div:first-child,
.stApp .block-container .st-key-aapager [data-testid="stHorizontalBlock"] > div:last-child {flex-basis:140px!important; width:140px!important;}
.stApp .st-key-aatable {padding-bottom:0!important;}
</style>"""
    .replace("__ROWSEL__", AA_ROW)
    .replace("__SEARCHURL__", _AA_SEARCH_URL)
    + "<style>"
    + "".join(f"{AA_ROW} > div:nth-child({i}) {{flex:{w} 1 0!important;}}"
              for i, w in enumerate(AA_WIDTHS, 1))
    + "</style>")


def _aa_set_page(n):
    st.session_state.aa_page = n


def _aa_cell(column, content, cls=""):
    column.markdown(f'<div class="aa-cell {cls}">{content}</div>', unsafe_allow_html=True)


def page_all_accounts():
    html(AA_CSS)
    theme_button()

    records = admin_dash.get_all_accounts()
    active  = sum(r["status"] == "active" for r in records)

    stats = "".join(
        f'<div class="aa-stat"><div class="aa-ic {tone}">{_aa_icon(shape, 28)}</div>'
        f'<div><b>{value}</b>{label}</div></div>'
        for shape, tone, value, label in (
            (AA_USERS, "",      len(records),          "Total Accounts"),
            (AA_CHECK, "green", active,                "Active"),
            (AA_BLOCK, "red",   len(records) - active, "Blocked"),
        )
    )
    html(f'<div class="aa-hero">'
         f'<div class="main"><div class="aa-ic big">{_aa_icon(AA_USERS, 48)}</div>'
         f'<div><h2>All Accounts</h2>Every registered SmartBank account.</div></div>'
         f'{stats}</div>')

    search, status_col = st.columns([4, 1.3])
    term = search.text_input(
        "Search",
        placeholder="Search by customer ID or account number...",
        label_visibility="collapsed",
        key="aa_term",
        on_change=_aa_set_page, args=(0,),
    ).strip().upper()
    wanted = status_col.selectbox(
        "Status", ["All Status", "Active", "Blocked"],
        label_visibility="collapsed",
        key="aa_status",
        on_change=_aa_set_page, args=(0,),
    )

    shown = [
        r for r in records
        if term in f"{r['customer_id']} {r['account_number']}"
        and (wanted == "All Status" or (r["status"] == "active") == (wanted == "Active"))
    ]

    pages = max(1, -(-len(shown) // AA_PER_PAGE))
    page  = min(st.session_state.get("aa_page", 0), pages - 1)
    start = page * AA_PER_PAGE

    with st.container(key="aatable"):
        with st.container(key="aarow_head"):
            heads = ["#", "Account Holder", "Customer ID", "Account Number", "Balance", "Status"]
            for column, text in zip(st.columns(AA_WIDTHS), heads):
                _aa_cell(column, text, "aa-right" if text == "Balance" else "")

        for n, r in enumerate(shown[start:start + AA_PER_PAGE], start + 1):
            number    = r["account_number"]
            is_active = r["status"] == "active"
            with st.container(key=f"aarow_{number}"):
                c = st.columns(AA_WIDTHS)
                _aa_cell(c[0], n)
                _aa_cell(c[1],
                         f'<div class="aa-flex">'
                         f'<div class="aa-av sq">{escape(initials(r["full_name"]))}</div>'
                         f'<b>{escape(r["full_name"])}</b></div>')
                _aa_cell(c[2], escape(str(r["customer_id"])))
                _aa_cell(c[3], escape(str(number)))
                _aa_cell(c[4], f'PKR {r["balance"]:,}', "aa-right")
                _aa_cell(c[5],
                         f'<span class="aa-pill{"" if is_active else " off"}">'
                         f'&#9679; {escape(r["status"].capitalize())}</span>')

    if not shown:
        st.info("No accounts match your search.")

    with st.container(key="aapager"):
        cols = st.columns(pages + 2)
        cols[0].button("‹ Previous", key="aapg_prev", disabled=page == 0,
                       on_click=_aa_set_page, args=(page - 1,))
        for i in range(pages):
            cols[i + 1].button(str(i + 1), key=f"aapg_{i}",
                               type="primary" if i == page else "secondary",
                               on_click=_aa_set_page, args=(i,))
        cols[-1].button("Next ›", key="aapg_next", disabled=page == pages - 1,
                        on_click=_aa_set_page, args=(page + 1,))


ADMIN_NAME = "Muhammad Abdullah"   # change to your admin's name
SEARCH_ICONS = {
    "eye":  '<path d="M2 12s3.5-6.5 10-6.5S22 12 22 12s-3.5 6.5-10 6.5S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "dots": '<path d="M12 5h.01M12 12h.01M12 19h.01" stroke-width="3.5"/>',
    "bell": '<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 2h-15zM10 21h4"/>',
    "clip": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 3h6v3H9zM9 11h6M9 15h6"/>',
}


def _sicon(name, size=20):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{SEARCH_ICONS[name]}</svg>')


def _smask(name):
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.8" '
         f'stroke-linecap="round" stroke-linejoin="round">{SEARCH_ICONS[name]}</svg>')
    return 'url("data:image/svg+xml,' + quote(s) + '")'


SEARCH_CSS = """<style>
.stApp .block-container:has(.st-key-spage) {max-width:1320px; padding:1rem 1.6rem;}
/* top bar */
.s-title {display:flex; align-items:center; gap:14px; font:700 1.35rem 'Space Grotesk',sans-serif; color:var(--text);}
.s-title i, .s-head i {width:42px; height:42px; display:grid; place-items:center; border-radius:11px; background:var(--tile);}
.s-right {display:flex; align-items:center; gap:14px; white-space:nowrap; color:var(--text);}
.s-av {width:40px; height:40px; flex:none; display:grid; place-items:center; border-radius:50%; color:#fff; font-weight:700; font-size:.85rem; background:linear-gradient(135deg,#6d3df5,#8b5cf6);}
/* banner */
.s-hero {position:relative; overflow:hidden; display:flex; align-items:center; gap:24px; min-height:132px; padding:18px 24px; margin:8px 0 14px; border-radius:16px; color:#fff; background:linear-gradient(100deg,#4c2bc4,#5b35d0 60%,#7441ec);}
.s-hero .ic {width:94px; height:94px; flex:none; display:grid; place-items:center; border-radius:16px; background:rgba(167,139,250,.4); border:1px solid rgba(255,255,255,.25);}
.s-hero h1 {color:#fff; font-size:2rem; padding:0; margin:0;}
.stApp .s-hero p {color:#e9e5ff; margin:4px 0 0;}
.s-hero > div {position:relative; z-index:1;}
/* search form */
.stApp .st-key-spage [data-testid="stForm"] {border:0; padding:0;}
.stApp .block-container .st-key-spage [data-testid="stForm"] [data-testid="stHorizontalBlock"] {align-items:flex-end; gap:20px;}
.stApp .block-container .st-key-spage [data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:nth-child(n+2) {flex:0 0 160px!important;}
.stApp .st-key-spage [data-testid="stTextInputRootElement"] {height:70px; border-radius:14px!important;}
.stApp .st-key-spage input {height:68px; padding-left:70px!important; background:var(--c-search) 24px center/26px no-repeat!important;}
.stApp .st-key-spage [data-testid="stWidgetLabel"] p {font-size:1rem; margin-bottom:6px;}
.stApp .st-key-spage [data-testid="stFormSubmitButton"], .stApp .st-key-spage [data-testid="stFormSubmitButton"] button {width:100%;}
.stApp .st-key-spage [data-testid="stFormSubmitButton"] button {min-height:70px; border:0; border-radius:14px; color:#fff; background:#7241f5;}
.stApp .st-key-spage [data-testid="stFormSubmitButton"] button p {color:#fff; font-weight:700; font-size:1.05rem;}
.stApp .st-key-spage [data-testid="stFormSubmitButton"] button::before {content:""; width:24px; height:24px; margin-right:10px; background:#fff; -webkit-mask:var(--i-search) center/contain no-repeat; mask:var(--i-search) center/contain no-repeat;}
/* results card */
.stApp .st-key-sresults {background:var(--card); border:1px solid var(--line); border-radius:16px; overflow:hidden; margin-top:18px; padding-bottom:14px; gap:0!important;}
.s-head {display:flex; align-items:center; gap:14px; padding:18px 22px; font-weight:700; font-size:1.15rem; color:var(--text);}
.s-found {margin-left:auto; padding:7px 16px; border-radius:999px; font-size:.85rem; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.stApp .block-container [class*="st-key-srow"] > [data-testid="stHorizontalBlock"],
.stApp .block-container [class*="st-key-srow"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {gap:0; align-items:center; border-bottom:1px solid var(--line); min-height:90px;}
.stApp .block-container .st-key-srow_head > [data-testid="stHorizontalBlock"],
.stApp .block-container .st-key-srow_head > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {min-height:62px; background:var(--tile); border-top:1px solid var(--line);}
.stApp .block-container [class*="st-key-srow"] [data-testid="stColumn"]:has(.s-grid) {flex:1 1 0!important;}
.s-grid {display:grid; grid-template-columns:50px 2fr 1fr 1.4fr 1fr .9fr; gap:12px; align-items:center; padding-left:26px; color:var(--text); font-size:.95rem;}
.s-grid > span {white-space:nowrap; overflow:hidden; text-overflow:ellipsis;}
.s-name {display:flex; align-items:center; gap:14px;}
.s-name .s-av {width:50px; height:50px;}
.s-status {display:inline-block; padding:7px 14px; border-radius:999px; font-size:.82rem; font-weight:700; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.s-status.off {color:var(--bad); background:var(--err-bg); border-color:var(--err-bd);}
/* sidebar: title case and the toggle switch */
.stApp [data-testid="stSidebar"] .stButton button p, .chip2 {text-transform:capitalize;}
.stApp [data-testid="stSidebar"] .nb-menu {text-transform:uppercase;}
.stApp .st-key-side_theme button::after {content:""; margin-left:auto; width:52px; height:30px; border-radius:99px; background:radial-gradient(circle at 15px 15px,#fff 11px,transparent 12px),#4b4673;}
@media (max-width:900px) {
  .stApp .st-key-sresults {overflow-x:auto;}
  .stApp .st-key-sresults [class*="st-key-srow"] {min-width:850px;}
  .s-hero .ic {display:none;}
}
.stApp .block-container:has(.st-key-spage) {padding-top:2.75rem;}
.stApp .st-key-spage [data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:last-child button {background:var(--field); border:1px solid var(--line); color:var(--text);}
.stApp .st-key-spage [data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:last-child button p {color:var(--text);}
.stApp .st-key-spage [data-testid="stForm"] [data-testid="stHorizontalBlock"] > div:last-child button::before {background:currentColor; transform:rotate(45deg); -webkit-mask:var(--i-plus) center/contain no-repeat; mask:var(--i-plus) center/contain no-repeat;}
</style>"""


def clear_search():
    st.session_state.pop("search_term", None)
    st.session_state["search_box"] = ""


def page_search():
    html(SEARCH_CSS)
    with st.container(key="spage"):
        # ----- banner -----
        html(f'<div class="s-hero">{WAVE}<div class="ic">{svg("search", 48)}</div>'
             '<div><h1>Search Accounts</h1><p>Find any account by customer ID or account number.</p></div></div>')

        # ----- search box (Enter key also searches) -----
        with st.form("search_form", border=False):
            box, search, clear = st.columns(3)
            term = box.text_input("Customer ID or Account Number", key="search_box",
                                  placeholder="Search by customer ID or account number...").strip().upper()
            if search.form_submit_button("Search"):
                if term:
                    st.session_state.search_term = term
                else:
                    st.session_state.pop("search_term", None)
                    toast("Enter a search term.")
            clear.form_submit_button("Clear", on_click=clear_search)

        term = st.session_state.get("search_term")
        if not term:
            return

        success, result = admin_dash.search_accounts(term)   # fresh data every run
        if success:
            _search_results(result)
        else:
            empty_state("search", "No account found", escape(str(result)))


def _search_results(records):
    with st.container(key="sresults"):
        plural = "" if len(records) == 1 else "s"
        html(f'<div class="s-head"><i>{_sicon("clip", 24)}</i>Search Results'
             f'<span class="s-found">Found {len(records)} Account{plural}</span></div>')

        with st.container(key="srow_head"):
            st.markdown('<div class="s-grid"><b>#</b><b>Account Holder</b><b>Customer ID</b>'
                        '<b>Account Number</b><b>Balance</b><b>Status</b></div>', unsafe_allow_html=True)

        for n, r in enumerate(records, 1):
            number = str(r["account_number"])
            active = r["status"] == "active"
            with st.container(key=f"srow_{n}"):
                st.markdown(
                    f'<div class="s-grid"><span>{n}</span>'
                    f'<span class="s-name"><span class="s-av">{escape(initials(r["full_name"]))}</span>'
                    f'{escape(r["full_name"])}</span>'
                    f'<span>{escape(str(r["customer_id"]))}</span><span>{escape(number)}</span>'
                    f'<b>PKR {r["balance"]:,}</b>'
                    f'<span><span class="s-status{"" if active else " off"}">● '
                    f'{escape(r["status"].capitalize())}</span></span></div>',
                    unsafe_allow_html=True)


MANAGE_CARD_ICON = '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3 10h18M7 15h4"/>'


def _manage_icon(color="currentColor", size=22):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{MANAGE_CARD_ICON}</svg>')


MANAGE_CSS = """<style>
.stApp .block-container:has(.st-key-mpage) {max-width:1200px; padding:1.5rem 1.6rem;}
/* banner */
.m-hero {position:relative; overflow:hidden; display:flex; align-items:center; gap:24px; min-height:124px; padding:18px 24px; margin-bottom:14px; border-radius:14px; color:#fff; border:1px solid rgba(167,139,250,.5); background:linear-gradient(100deg,#4c2bc4,#5b35d0 60%,#7441ec);}
.m-hero .ic {width:84px; height:84px; flex:none; display:grid; place-items:center; border-radius:16px; background:rgba(167,139,250,.4); border:1px solid rgba(255,255,255,.25);}
.m-hero h1 {color:#fff; font-size:1.85rem; padding:0; margin:0;}
.stApp .m-hero p {color:#e9e5ff; margin:4px 0 0;}
.m-hero > div {position:relative; z-index:1;}
/* card */
.stApp .st-key-mcard {background:var(--card); border:1px solid var(--line); border-radius:14px; padding:0 22px 22px; gap:14px;}
.m-head {display:flex; align-items:center; gap:14px; margin:0 -22px; padding:18px 22px; border-bottom:1px solid var(--line); font-weight:700; font-size:1.2rem; color:var(--text);}
.stApp .st-key-mcard [data-testid="stWidgetLabel"] p {font-size:1rem; margin-bottom:6px;}
.stApp .st-key-mcard [data-testid="stTextInputRootElement"] {height:58px;}
.stApp .st-key-mcard input {height:56px; padding-left:56px!important; background:__ICON__ 18px center/22px no-repeat!important;}
/* found account */
.m-acc {display:flex; align-items:center; flex-wrap:wrap; gap:16px; padding:16px 18px; border-radius:12px; background:var(--field); border:1px solid var(--line); color:var(--text);}
.m-av {width:52px; height:52px; flex:none; display:grid; place-items:center; border-radius:50%; color:#fff; font-weight:700; background:linear-gradient(135deg,#6d3df5,#8b5cf6);}
.m-acc b {display:block;}
.m-acc small {display:block; color:var(--muted);}
.m-bal {margin-left:auto; text-align:right;}
.m-status {padding:7px 14px; border-radius:999px; font-size:.82rem; font-weight:700; color:var(--good); background:var(--ok-bg); border:1px solid var(--ok-bd);}
.m-status.off {color:var(--bad); background:var(--err-bg); border-color:var(--err-bd);}
/* buttons */
.stApp .st-key-mcard .stButton button {min-height:62px; border-radius:12px; gap:14px;}
.stApp .st-key-mcard .stButton button p {font-size:1.05rem; font-weight:700;}
.stApp .st-key-mcard .stButton button::before {content:""; width:24px; height:24px; flex:none; background:currentColor;}
.stApp .st-key-mcard .st-key-m_activate button {background:linear-gradient(90deg,#8b4cf6,#5b2be0); color:#fff; border:0;}
.stApp .st-key-mcard .st-key-m_block button {background:var(--field);}
.stApp .st-key-m_activate button::before {-webkit-mask:var(--i-check) center/contain no-repeat; mask:var(--i-check) center/contain no-repeat;}
.stApp .st-key-m_block button::before {-webkit-mask:var(--i-block) center/contain no-repeat; mask:var(--i-block) center/contain no-repeat;}
</style>"""


def _find_account(number):
    """Exact account-number match only, so a customer ID can't be blocked by mistake."""
    success, result = admin_dash.search_accounts(number)
    if not success:
        return None
    return next((r for r in result if str(r["account_number"]) == number), None)


def page_manage():
    icon_url_ = 'url("data:image/svg+xml,' + quote(_manage_icon("#9a98c4")) + '")'
    html(MANAGE_CSS.replace("__ICON__", icon_url_))
    with st.container(key="mpage"):
        html(f'<div class="m-hero">{WAVE}<div class="ic">{svg("block", 46)}</div>'
             '<div><h1>Activate or Block Account</h1>'
             '<p>Control access to an account by activating or blocking it.</p></div></div>')
        with st.container(key="mcard"):
            html(f'<div class="m-head">{_manage_icon(size=26)}Account Operation</div>')
            number = st.text_input("Account Number", key="m_number",
                                   placeholder="Enter account number (e.g. 7339934100000003)").strip()
            # pressing Enter reruns the page, so the account shows up here
            account = _find_account(number) if number else None
            if account:
                active = account["status"] == "active"
                html(f'<div class="m-acc"><div class="m-av">{escape(initials(account["full_name"]))}</div>'
                     f'<div><b>{escape(account["full_name"])}</b>'
                     f'<small>{escape(str(account["customer_id"]))} • {escape(number)}</small></div>'
                     f'<div class="m-bal"><small>Balance</small><b>PKR {account["balance"]:,}</b></div>'
                     f'<span class="m-status{"" if active else " off"}">● '
                     f'{escape(account["status"].capitalize())}</span></div>')
            elif number:
                html('<div class="m-acc"><span class="bad">No account found with this number.</span></div>')
            left, right = st.columns(2)
            # once an account is shown, only the action that makes sense stays enabled
            activate = left.button("Activate Account", key="m_activate",
                                   disabled=bool(account) and account["status"] == "active")
            block    = right.button("Block Account",    key="m_block",
                                    disabled=bool(account) and account["status"] != "active")
            if activate or block:
                if not account:
                    toast("Enter a valid account number first.")
                else:
                    action = admin_dash.activate_account if activate else admin_dash.block_account
                    success, message = action(number)
                    if success:
                        flash(message)
                        st.rerun()   # refresh the status shown on the page
                    else:
                        toast(message)


REPORT_CSS = """<style>
.stApp .block-container:has(.st-key-rpage) {max-width:1200px; padding:1.5rem 1.6rem;}
.r-hero {position:relative; overflow:hidden; display:flex; align-items:center; gap:22px; min-height:112px; padding:16px 24px; border-radius:14px; color:#fff; background:linear-gradient(100deg,#4c2bc4,#5b35d0 60%,#7441ec);}
.r-hero h1 {color:#fff; font-size:1.8rem; padding:0; margin:0;}
.stApp .r-hero p {color:#e9e5ff; margin:2px 0 0;}
.r-hero > div {position:relative; z-index:1;}
.r-ic {width:66px; height:66px; flex:none; display:grid; place-items:center; border-radius:14px; background:rgba(167,139,250,.3); color:#fff;}
.r-stats {display:grid; grid-template-columns:1.2fr 1fr 1fr; gap:14px; margin:12px 0;}
.r-stat, .r-box {background:var(--card); border:1px solid var(--line); border-radius:14px; color:var(--text);}
.r-stat {display:flex; align-items:center; gap:18px; padding:16px 18px;}
.r-stat.main {background:linear-gradient(120deg,#4c22c9,#6a35e6); color:#fff;}
.r-stat small {display:block; font-size:.85rem;}
.r-stat b {display:block; font-size:1.6rem; font-family:'Space Grotesk',sans-serif;}
.r-stat .r-ic {width:52px; height:52px;}
.r-mid {display:grid; grid-template-columns:1.35fr 1fr; gap:14px; margin-bottom:12px;}
.r-box {padding:14px 18px;}
.r-t {display:flex; align-items:center; gap:10px; font-weight:700; margin-bottom:8px;}
.r-box svg.r-chart {width:100%; height:auto; display:block;}
.r-chart text {fill:var(--muted); font-size:12px;}
.r-cust {display:flex; align-items:center; gap:26px; min-height:170px;}
.r-donut {width:140px; height:140px; flex:none; display:grid; place-items:center; border-radius:50%;}
.r-donut > div {width:100px; height:100px; display:grid; place-content:center; text-align:center; border-radius:50%; background:var(--card); font-size:.75rem;}
.r-donut b {font-size:1.6rem;}
.r-legend {flex:1; font-size:.85rem;}
.r-legend p {display:flex; justify-content:space-between; margin:0; padding:8px 0;}
.r-legend p:last-child {border-top:1px solid var(--line);}
.r-table {background:var(--card); border:1px solid var(--line); border-radius:14px; overflow:hidden; color:var(--text);}
.r-table .r-t {padding:14px 18px; margin:0;}
.r-scroll {max-height:252px; overflow:auto; scrollbar-width:thin; scrollbar-color:#7c3aed transparent;}
.r-row {display:grid; grid-template-columns:36px 1.9fr 1fr 1.4fr 1.1fr 1.1fr .9fr; gap:10px; align-items:center; box-sizing:border-box; min-width:780px; height:52px; padding:0 18px; border-top:1px solid var(--line); font-size:.85rem;}
.r-row.head {position:sticky; top:0; z-index:2; height:44px; font-weight:700; background:linear-gradient(var(--tile),var(--tile)),var(--card);}
.r-name {display:flex; align-items:center; gap:10px;}
.r-av {width:34px; height:34px; flex:none; display:grid; place-items:center; border-radius:50%; color:#fff; font-size:.75rem; font-weight:700; background:#7241f5;}
.r-pill {justify-self:start; padding:4px 12px; border-radius:8px; font-weight:700; font-size:.75rem; color:var(--good); background:var(--ok-bg);}
.r-pill.off {color:var(--bad); background:var(--err-bg);}
@media (max-width:800px) {.r-stats, .r-mid {grid-template-columns:1fr;}}
</style>"""


def _opened_stamp(account, history):
    """Date and time of the initial (first) deposit; empty if none is recorded."""
    # history is ordered oldest -> newest
    return next((str(t["date_time"]) for t in history if t["type"] == "Deposit"), "")


def _short(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    return f"{n / 1000:g}K" if n >= 1000 else f"{n:g}"


def _balance_chart(accounts, histories, total_now):
    """Total bank balance at the end of each of the last 6 months."""
    now = datetime.now()
    months = []
    for back in range(5, -1, -1):
        y, m = divmod(now.year * 12 + now.month - 1 - back, 12)
        months.append((y, m + 1))
    values = []
    for y, m in months[:-1]:
        limit, total = f"{y}-{m:02d}-28 23:59:59", 0
        for a in accounts:
            past = [t for t in histories[a["account_number"]] if str(t["date_time"]) <= limit]
            if past:
                total += past[-1]["balance_after"]
        values.append(total)
    values.append(total_now)
    raw   = max(max(values), 5) / 5
    power = 10 ** (len(str(int(raw))) - 1)
    step  = next(s * power for s in (1, 2, 2.5, 5, 10) if s * power >= raw)
    top   = step * 5
    pts   = [(55 + i * 93, 160 - v / top * 145) for i, v in enumerate(values)]
    line  = " ".join(f"{x:.0f},{y:.1f}" for x, y in pts)
    grid  = "".join(
        f'<line x1="55" x2="520" y1="{160 - i * 29}" y2="{160 - i * 29}" stroke="var(--line)"/>'
        f'<text x="45" y="{164 - i * 29}" text-anchor="end">{_short(step * i)}</text>'
        for i in range(6))
    dots  = "".join(
        f'<circle cx="{x:.0f}" cy="{y:.1f}" r="4.5" fill="#fff" stroke="#8b5cf6" stroke-width="3">'
        f'<title>PKR {v:,}</title></circle>'
        for (x, y), v in zip(pts, values))
    labels = "".join(
        f'<text x="{55 + i * 93}" y="182" text-anchor="middle">{datetime(y, m, 1):%b}</text>'
        for i, (y, m) in enumerate(months))
    return (f'<svg class="r-chart" viewBox="0 0 540 190">{grid}'
            f'<polygon points="55,160 {line} 520,160" fill="rgba(139,92,246,.3)"/>'
            f'<polyline points="{line}" fill="none" stroke="#8b5cf6" stroke-width="3"/>{dots}{labels}</svg>')


def page_reports():
    html(REPORT_CSS)
    accounts  = load_accounts()
    histories = {a["account_number"]: bank_trans.get_transaction_history(a["account_number"]) for a in accounts}
    balance   = admin_dash.get_total_bank_balance()
    customers = admin_dash.get_total_customers()
    active    = sum(a["status"] == "active" for a in accounts)
    blocked   = len(accounts) - active
    share     = active / len(accounts) * 100 if accounts else 0
    ring      = f"conic-gradient(#7c3aed 0 {share}%,#f43f5e {share}% 100%)" if accounts else "var(--line)"

    def stat(icon, label, value, cls="", tone=""):
        return (f'<div class="r-stat {cls}"><div class="r-ic">{svg(icon, 30)}</div>'
                f'<div><small>{label}</small><b class="{tone}">{value}</b></div></div>')

    newest = sorted(accounts, reverse=True,
                    key=lambda a: (_opened_stamp(a, histories[a["account_number"]]), str(a["account_number"])))
    rows = ""
    for n, a in enumerate(newest, 1):
        customer = account_mgmt.get_customer_by_id(a["customer_id"])
        name     = customer["full_name"] if customer else "Unknown"
        stamp    = _opened_stamp(a, histories[a["account_number"]])
        off      = "" if a["status"] == "active" else " off"
        rows += (f'<div class="r-row"><span>{n}</span>'
                 f'<span class="r-name"><span class="r-av">{escape(initials(name))}</span>{escape(name)}</span>'
                 f'<span>{escape(str(a["customer_id"]))}</span><span>{escape(str(a["account_number"]))}</span>'
                 f'<b>PKR {a["balance"]:,}</b><span>{escape(day_label(stamp)) if stamp else "—"}</span>'
                 f'<span class="r-pill{off}">● {escape(a["status"].capitalize())}</span></div>')

    with st.container(key="rpage"):
        html(f'<div class="r-hero">{WAVE}<div class="r-ic">{svg("chart", 36)}</div>'
             '<div><h1>Reports</h1><p>Bank-wide totals and account overview.</p></div></div>'
             '<div class="r-stats">'
             + stat("wallet", "Total Bank Balance", f"PKR {balance:,}", "main")
             + stat("users",  "Total Customers",    customers)
             + stat("bank",   "Active Accounts",    active, tone="good")
             + '</div><div class="r-mid">'
             f'<div class="r-box"><div class="r-t">{svg("chart", 20)}Account Balance Overview</div>'
             f'{_balance_chart(accounts, histories, balance)}</div>'
             f'<div class="r-box"><div class="r-t">{svg("users", 20)}Customer Overview</div>'
             f'<div class="r-cust"><div class="r-donut" style="background:{ring}">'
             f'<div><b>{customers}</b>Customers</div></div><div class="r-legend">'
             f'<p><span><span class="good">●</span> Active Accounts</span><b>{active}</b></p>'
             f'<p><span><span class="bad">●</span> Blocked Accounts</span><b>{blocked}</b></p>'
             f'<p><span>Total Customers</span><b>{customers}</b></p></div></div></div></div>'
             f'<div class="r-table"><div class="r-t">{svg("receipt", 20)}Recent Accounts</div>'
             '<div class="r-scroll"><div class="r-row head"><span>#</span><span>Account Holder</span>'
             '<span>Customer ID</span><span>Account Number</span><span>Balance</span>'
             f'<span>Created On</span><span>Status</span></div>{rows}</div></div>')


# ---------- app shell ----------
def toggle_theme():
    # theme stored as "dark" or "light" string — no boolean needed
    st.session_state.theme = "light" if st.session_state.get("theme", "dark") == "dark" else "dark"


def theme_button():
    is_dark = st.session_state.get("theme", "dark") == "dark"
    st.button("Switch to light mode" if is_dark else "Switch to dark mode",
              key="theme_dark" if is_dark else "theme_light", on_click=toggle_theme)


def logout():
    for key in list(st.session_state):
        if key != "theme":          # preserve theme across logout
            del st.session_state[key]
    st.session_state["view"]        = "login"
    st.session_state["cal_applied"] = []
    st.rerun()


def side_sep():
    """Thin partition line between sidebar groups."""
    st.sidebar.markdown('<div class="nb-sep"></div>', unsafe_allow_html=True)


def side_button(page_key, name, pagination=None):
    st.sidebar.button(name, key=f"{page_key}_{slug(name)}",
                      type="primary" if st.session_state.get(page_key) == name else "secondary",
                      on_click=go_page, args=(page_key, name, pagination))


def sidebar_menu(pages, key):
    """Simple single-group menu (used for the admin panel)."""
    if st.session_state.get(key) not in pages:
        st.session_state[key] = next(iter(pages))
    st.sidebar.markdown('<div class="nb-menu">Main menu</div>', unsafe_allow_html=True)
    for name in pages:
        side_button(key, name)
    pages[st.session_state[key]]()


def customer_menu(pages):
    """Grouped customer sidebar. Dashboard is the home page (reached with the back button)."""
    key = "customer_page"
    if st.session_state.get(key) not in pages:
        st.session_state[key] = "Dashboard"

    side_button(key, "Profile")
    side_sep()
    side_button(key, "Deposit")
    side_button(key, "Withdraw")
    side_button(key, "Transaction history", "history_page")
    side_sep()
    side_button(key, "Update information")
    side_button(key, "Change password")

    if st.session_state[key] != "Dashboard":
        st.button("Back to Dashboard", key="back", on_click=go, args=(key, "Dashboard"))
    pages[st.session_state[key]]()


# ---------- sidebar design ----------
def sidebar_css(dark):
    ink  = "#ffffff"   if dark else "#2b2170"
    text = "#e9e7ff"   if dark else "#2b2170"
    bg   = "linear-gradient(180deg,#1c1250 0%,#140c3d 55%,#1d0f52 100%)" if dark else "linear-gradient(180deg,#f7f5ff,#ebe6ff)"
    line = "rgba(167,139,250,.22)" if dark else "rgba(91,61,245,.18)"
    tile = "rgba(255,255,255,.08)" if dark else "rgba(91,61,245,.10)"
    red  = "#fb7185"   if dark else "#be123c"

    def url(shapes, color):
        s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="1.8" '
             'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (color, shapes))
        return 'url("data:image/svg+xml,' + quote(s) + '")'

    tray = '<path d="M4 14v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>'
    icons = {
        "customer_page_profile":             ICONS["user"],
        "customer_page_deposit":             tray + '<path d="M12 3v11M8 10l4 4 4-4"/>',
        "customer_page_withdraw":            tray + '<path d="M12 15V4M8 8l4-4 4 4"/>',
        "customer_page_transaction_history": '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M9 8h6M9 12h6M9 16h4"/>',
        "customer_page_update_information":  ICONS["edit"],
        "customer_page_change_password":     ICONS["lock"] + '<path d="M12 15v2"/>',
        "admin_page_all_accounts":           ICONS["users"],
        "admin_page_search_accounts":        ICONS["search"],
        "admin_page_activate_block":         ICONS["block"],
        "admin_page_reports":                ICONS["chart"],
        "side_theme":                        ICONS["sun" if dark else "moon"],
    }
    wave = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 100" preserveAspectRatio="none">'
            '<path d="M0 70C60 20 130 110 260 30V100H0Z" fill="#7c3aed" fill-opacity=".22"/>'
            '<path d="M0 90C80 40 160 100 260 60V100H0Z" fill="#a855f7" fill-opacity=".18"/></svg>')
    side = '.stApp [data-testid="stSidebar"]'
    css = f"""
{side} {{background:url("data:image/svg+xml,{quote(wave)}") bottom/100% 100px no-repeat, {bg}; border-right:1px solid {line};}}
{side}[aria-expanded="true"] {{width:270px!important; min-width:270px!important;}}
{side} .sidebrand {{gap:12px; margin:0 0 6px; padding:0 4px 18px; border-bottom:1px solid {line};}}
{side} .sidebrand .logo {{width:44px; height:44px;}}
{side} .sidebrand b {{display:block; font-size:1.12rem; line-height:1.25; color:{text};}}
{side} .sidebrand small {{display:block; font-size:.68rem; font-weight:500; opacity:.7; color:{text};}}
{side} .nb-sep {{background:{line}; margin:.5rem 4px;}}
{side} .stButton button {{justify-content:flex-start; gap:14px; min-height:48px; padding:6px 10px; border-radius:12px;
  background:transparent; border:1px solid transparent; box-shadow:none; color:{text};}}
{side} .stButton button p {{font-size:.9rem; font-weight:600;}}
{side} .stButton button::before {{content:""; width:34px; height:34px; flex:none; border-radius:10px;
  -webkit-mask:none; mask:none; background:var(--ic) center/20px no-repeat, {tile};}}
{side} .stButton button:hover {{background:{tile};}}
{side} .stButton button[kind="primary"] {{background:linear-gradient(90deg,rgba(124,58,237,.55),rgba(139,92,246,.30));
  border-color:rgba(167,139,250,.6); color:{text}; box-shadow:inset -4px 0 0 #a78bfa, 0 8px 20px rgba(76,29,149,.30);}}
{side} .st-key-logout .stButton button {{margin-top:4px; background:rgba(225,29,72,.18); border-color:rgba(251,113,133,.5); color:{red};}}
{side} .st-key-logout .stButton button::before {{background:var(--ic) center/21px no-repeat;}}
{side} .st-key-logout {{--ic:{url(ICONS["logout"], red)};}}"""
    for key, shapes in icons.items():
        css += f"\n{side} .st-key-{key} {{--ic:{url(shapes, ink)};}}"
    css += """
/* full width buttons, no overflow */
.stApp [data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding:0!important; overflow:hidden!important;}
.stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
  width:100%!important; box-sizing:border-box; padding:.75rem .7rem!important;
  height:100vh!important; height:100dvh!important; overflow:hidden!important;}
.stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {
  height:100%!important; overflow:hidden!important; justify-content:space-between; gap:.12rem;}
.stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] :is(
  [data-testid="stElementContainer"], .stButton, .stButton > div, .stButton button) {
  width:100%!important; max-width:100%!important;}

/* fixed button, icon and text sizes */
.stApp [data-testid="stSidebar"] .stButton button {height:46px!important; min-height:46px!important; gap:14px; padding:4px 10px;}
.stApp [data-testid="stSidebar"] .stButton button::before {width:34px!important; height:34px!important;}
.stApp [data-testid="stSidebar"] .stButton button p {font-size:1rem!important;}

/* shrink on very short screens to keep everything in view */
@media (max-height:600px) {
  .stApp [data-testid="stSidebar"] .stButton button {height:36px!important; min-height:36px!important;}
  .stApp [data-testid="stSidebar"] .stButton button::before {width:28px!important; height:28px!important;}
  .stApp [data-testid="stSidebar"] .stButton button p {font-size:.88rem!important;}
}
"""
    css += """
/* pass the full window height down to the menu, with no scrolling */
.stApp [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
  height:100dvh!important; display:flex!important; flex-direction:column!important; overflow:hidden!important;}
.stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
  flex:1 1 auto!important; min-height:0!important; height:auto!important;
  display:flex!important; flex-direction:column!important;
  padding:.75rem .7rem 1rem!important;}
.stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] div:has([data-testid="stVerticalBlock"]),
.stApp [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {
  display:flex!important; flex-direction:column!important;
  flex:1 1 auto!important; min-height:0!important; height:100%!important;}
.stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
  justify-content:space-between!important; gap:.15rem!important;}

/* button height follows the window height */
.stApp [data-testid="stSidebar"] .stButton button {
  height:clamp(34px,7.2dvh,64px)!important; min-height:0!important;}

@media (max-height:520px) {
  .stApp [data-testid="stSidebar"] .stButton button {height:30px!important;}
  .stApp [data-testid="stSidebar"] .stButton button::before {width:24px!important; height:24px!important;}
  .stApp [data-testid="stSidebar"] .sidebrand {padding-bottom:6px;}
  .stApp [data-testid="stSidebar"] .nb-sep {margin:0 4px;}
}
"""
    return f"<style>{css}</style>"


def main():
    theme = st.session_state.get("theme", "dark")
    st.session_state.theme = theme
    dark = theme == "dark"
    html(build_css(dark))

    for key, default in (("user_type", None), ("customer_id", None)):
        st.session_state.setdefault(key, default)

    if st.session_state.user_type is None:   # not logged in
        theme_button()
        pages = {"login": page_customer_login, "create": page_create_account, "admin": page_admin_login}
        pages[st.session_state.get("view", "login")]()
        return

    html(sidebar_css(dark))
    st.sidebar.markdown(
        f'<div class="sidebrand"><div class="logo">{logo_svg(44)}</div>'
        '<div><b>SmartBank</b><small>Digital Banking System</small></div></div>',
        unsafe_allow_html=True)

    if st.session_state.user_type == "customer":
        c = current_customer()
        a = current_account()
        novabar(c, a)
        show_flash()
        customer_menu({
            "Dashboard":           lambda: page_dashboard(c, a),
            "Profile":             lambda: page_profile(c, a),
            "Deposit":             lambda: deposit_page(c),
            "Withdraw":            lambda: withdraw_page(c),
            "Transaction history": page_history,
            "Update information":  lambda: page_update_info(c),
            "Change password":     lambda: page_change_password(c)})
    elif st.session_state.user_type == "admin":
        st.sidebar.markdown(f'<div class="chip2">{svg("shield", 16)}Admin panel</div>', unsafe_allow_html=True)
        admin_pages = {
            "All accounts":     page_all_accounts,
            "Search accounts":  page_search,
            "Activate / block": page_manage,
            "Reports":          page_reports,
        }
        key = "admin_page"
        if st.session_state.get(key) not in admin_pages:
            st.session_state[key] = next(iter(admin_pages))
        current_page = st.session_state[key]
        if current_page != "Search accounts":
            st.session_state.pop("search_term", None)
            st.session_state.pop("search_box", None)
        show_flash()
        st.sidebar.markdown('<div class="nb-menu">Main menu</div>', unsafe_allow_html=True)
        for name in admin_pages:
            side_button(key, name)
        admin_pages[current_page]()
    else:
        logout()
    side_sep()
    st.sidebar.button("Light Mode" if dark else "Dark Mode", key="side_theme", on_click=toggle_theme)
    st.sidebar.button("Log Out", key="logout", on_click=logout)


main()
