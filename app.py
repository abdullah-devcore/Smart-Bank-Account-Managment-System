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
