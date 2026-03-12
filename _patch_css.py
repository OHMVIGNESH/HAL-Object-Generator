"""Patch CSS + persist API key feature."""
from pathlib import Path

path = Path(r'C:\Users\admin\Documents\medGPT-Object-Generator\medGPT-Object-Generator\component_code_description_generator.py')
content = path.read_text(encoding='utf-8')

# ── 1. Replace CSS block ──────────────────────────────────────────────────────
css_start = content.index('    st.markdown("""\n    <style>')
css_end   = content.index('    """, unsafe_allow_html=True)\n\n    # \u2500\u2500 Session state', css_start)
end_tag   = css_end + len('    """, unsafe_allow_html=True)')

NEW_CSS = r'''    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
    html,body,[class*="css"]{font-family:'Inter',sans-serif;}
    .stApp{background:#f0f4ff;color:#1e293b;}
    #MainMenu,footer,header{visibility:hidden;}
    [data-testid="stSidebar"]{background:linear-gradient(160deg,#4f46e5 0%,#7c3aed 100%);border-right:none;}
    [data-testid="stSidebar"] *{color:#fff !important;}
    [data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.2) !important;}
    [data-testid="stSidebar"] input{background:rgba(255,255,255,.15) !important;border:1px solid rgba(255,255,255,.3) !important;border-radius:10px !important;color:#fff !important;font-family:'JetBrains Mono',monospace !important;font-size:.82rem !important;}
    [data-testid="stSidebar"] input::placeholder{color:rgba(255,255,255,.5) !important;}
    [data-testid="stSidebar"] input:focus{border-color:rgba(255,255,255,.7) !important;box-shadow:0 0 0 3px rgba(255,255,255,.2) !important;}
    [data-testid="stSidebar"] [data-testid="stSelectbox"]>div>div{background:rgba(255,255,255,.15) !important;border:1px solid rgba(255,255,255,.3) !important;border-radius:10px !important;color:#fff !important;}
    [data-testid="stSidebar"] [data-baseweb="select"] *{color:#fff !important;}
    [data-testid="stSidebar"] [data-testid="stCheckbox"] span{color:#fff !important;}
    .main .block-container{padding:1.5rem 2.5rem;max-width:1400px;}
    .hal-card{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:1.25rem 1.5rem;margin-bottom:1rem;box-shadow:0 2px 8px rgba(79,70,229,.08);}
    .hal-card-title{font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#94a3b8;margin-bottom:.75rem;padding-bottom:.5rem;border-bottom:1px solid #f1f5f9;}
    [data-testid="stBaseButton-primary"]{background:linear-gradient(135deg,#4f46e5,#7c3aed) !important;border:none !important;border-radius:10px !important;color:#fff !important;font-weight:600 !important;box-shadow:0 3px 12px rgba(79,70,229,.35) !important;transition:all .2s !important;}
    [data-testid="stBaseButton-primary"]:hover{box-shadow:0 6px 20px rgba(79,70,229,.55) !important;transform:translateY(-1px) !important;}
    [data-testid="stBaseButton-secondary"]{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:10px !important;color:#475569 !important;font-weight:500 !important;transition:all .2s !important;}
    [data-testid="stBaseButton-secondary"]:hover{border-color:#4f46e5 !important;color:#4f46e5 !important;background:#f5f3ff !important;}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:10px !important;color:#1e293b !important;font-family:'JetBrains Mono',monospace !important;}
    [data-testid="stTextInput"] input:focus,[data-testid="stTextArea"] textarea:focus{border-color:#4f46e5 !important;box-shadow:0 0 0 3px rgba(79,70,229,.12) !important;}
    [data-testid="stSelectbox"]>div>div{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:10px !important;color:#1e293b !important;}
    pre,code,.stCode{background:#1e1b4b !important;border:none !important;border-radius:10px !important;font-family:'JetBrains Mono',monospace !important;font-size:.82rem !important;}
    [data-testid="stAlert"]{border-radius:10px !important;border-left-width:4px !important;}
    [data-testid="stExpander"]{background:#fff !important;border:1.5px solid #e2e8f0 !important;border-radius:12px !important;box-shadow:0 2px 8px rgba(79,70,229,.06) !important;}
    [data-testid="stExpander"] summary{font-weight:600 !important;color:#1e293b !important;}
    [data-testid="stMetric"]{background:#fff;border:1.5px solid #e2e8f0;border-radius:12px;padding:14px 18px;box-shadow:0 2px 8px rgba(79,70,229,.06);}
    [data-testid="stMetricValue"]{color:#4f46e5 !important;font-weight:800 !important;}
    [data-testid="stMetricLabel"]{color:#94a3b8 !important;font-size:.75rem !important;text-transform:uppercase;letter-spacing:.06em;}
    hr{border-color:#e2e8f0 !important;}
    [data-testid="stTabs"] [data-baseweb="tab-list"]{background:#f1f5f9;border-radius:12px;padding:4px;border:1px solid #e2e8f0;gap:4px;}
    [data-testid="stTabs"] [data-baseweb="tab"]{background:transparent;border-radius:9px;color:#64748b;font-weight:500;padding:8px 18px;}
    [data-testid="stTabs"] [aria-selected="true"]{background:#fff !important;color:#4f46e5 !important;box-shadow:0 1px 4px rgba(79,70,229,.15) !important;font-weight:600 !important;}
    [data-testid="stFileUploader"]{background:#fff;border:2px dashed #c7d2fe;border-radius:14px;padding:1.2rem;}
    [data-testid="stFileUploader"]:hover{border-color:#4f46e5;background:#f5f3ff;}
    [data-testid="stDownloadButton"] button{background:#f0fdf4 !important;border:1.5px solid #bbf7d0 !important;border-radius:9px !important;color:#16a34a !important;font-size:.85rem !important;font-weight:500 !important;}
    [data-testid="stDownloadButton"] button:hover{background:#dcfce7 !important;border-color:#22c55e !important;}
    .step-bar{display:flex;gap:0;margin:.75rem 0 1rem;}
    .step{flex:1;padding:8px 4px;text-align:center;font-size:.7rem;font-weight:600;background:#f8fafc;color:#94a3b8;border:1.5px solid #e2e8f0;}
    .step:first-child{border-radius:10px 0 0 10px;}
    .step:last-child{border-radius:0 10px 10px 0;}
    .step.done{background:#f0fdf4;color:#16a34a;border-color:#86efac;}
    .step.active{background:#f5f3ff;color:#4f46e5;border-color:#a5b4fc;}
    .step.error{background:#fef2f2;color:#dc2626;border-color:#fca5a5;}
    .badge{display:inline-block;padding:3px 12px;border-radius:20px;font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:.06em;}
    .badge-sensor{background:#eff6ff;color:#2563eb;border:1.5px solid #bfdbfe;}
    .badge-actuator{background:#fff7ed;color:#ea580c;border:1.5px solid #fed7aa;}
    .badge-comm{background:#f0fdf4;color:#16a34a;border:1.5px solid #bbf7d0;}
    .badge-other{background:#faf5ff;color:#7c3aed;border:1.5px solid #ddd6fe;}
    ::-webkit-scrollbar{width:6px;height:6px;}
    ::-webkit-scrollbar-track{background:#f1f5f9;}
    ::-webkit-scrollbar-thumb{background:#c7d2fe;border-radius:4px;}
    ::-webkit-scrollbar-thumb:hover{background:#4f46e5;}
    </style>
    """, unsafe_allow_html=True)'''

content = content[:css_start] + NEW_CSS + content[end_tag:]

# ── 2. Persist API key to a local .env file ───────────────────────────────────
# Update get_api_key() to also read from .key file
OLD_GET_KEY = '''def get_api_key():
    """Return API key from session state (sidebar input) or environment variable."""
    return st.session_state.get("anthropic_api_key", "").strip() or os.getenv("ANTHROPIC_API_KEY", "")'''

NEW_GET_KEY = '''def get_api_key():
    """Return API key: session state → saved .key file → environment variable."""
    key = st.session_state.get("anthropic_api_key", "").strip()
    if key:
        return key
    # Try reading from persisted key file
    key_file = Path(__file__).parent / ".hal_api_key"
    if key_file.exists():
        saved = key_file.read_text(encoding="utf-8").strip()
        if saved:
            st.session_state["anthropic_api_key"] = saved
            return saved
    return os.getenv("ANTHROPIC_API_KEY", "")

def _save_api_key(key: str):
    """Persist API key to local .hal_api_key file."""
    key_file = Path(__file__).parent / ".hal_api_key"
    key_file.write_text(key.strip(), encoding="utf-8")'''

content = content.replace(OLD_GET_KEY, NEW_GET_KEY)

# ── 3. In sidebar: save key when entered + show saved indicator ───────────────
OLD_SIDEBAR_KEY = '''        st.text_input("", type="password", key="anthropic_api_key",
                      label_visibility="collapsed", placeholder="sk-ant-api03-...")
        api_key = get_api_key()
        if not api_key:
            st.error("⚠ API key required")'''

NEW_SIDEBAR_KEY = '''        st.text_input("", type="password", key="anthropic_api_key",
                      label_visibility="collapsed", placeholder="sk-ant-api03-...")
        api_key = get_api_key()
        # Auto-save when a new key is typed
        typed = st.session_state.get("anthropic_api_key", "").strip()
        if typed and typed.startswith("sk-"):
            _save_api_key(typed)
        if not api_key:
            st.error("⚠ API key required")
        else:
            key_file = (Path(__file__).parent / ".hal_api_key")
            saved_label = " 💾 Saved" if key_file.exists() else ""
            st.markdown(f\'<div style="font-size:.72rem;color:rgba(255,255,255,.6);margin-top:-6px">✅ Key active{saved_label}</div>\', unsafe_allow_html=True)'''

content = content.replace(OLD_SIDEBAR_KEY, NEW_SIDEBAR_KEY)

# ── 4. Update hero gradient bar colours to match new bright theme ─────────────
content = content.replace(
    'background:linear-gradient(90deg,#f78166,#ffa657,#e3b341,#3fb950,#58a6ff,#bc8cff)',
    'background:linear-gradient(90deg,#f43f5e,#f97316,#eab308,#22c55e,#3b82f6,#8b5cf6)'
)
# Update hero text gradient
content = content.replace(
    'background:linear-gradient(90deg,#58a6ff,#bc8cff)',
    'background:linear-gradient(90deg,#4f46e5,#7c3aed)'
)
# Update hero card background
content = content.replace(
    'background:linear-gradient(135deg,#161b22,#0d1117);border:1px solid #30363d',
    'background:linear-gradient(135deg,#fff,#f5f3ff);border:1px solid #e2e8f0'
)
content = content.replace(
    '<div style="font-size:1.7rem;font-weight:700;color:#e6edf3">',
    '<div style="font-size:1.7rem;font-weight:700;color:#1e293b">'
)
content = content.replace(
    '<div style="font-size:.85rem;color:#8b949e;margin-top:3px">',
    '<div style="font-size:.85rem;color:#64748b;margin-top:3px">'
)

path.write_text(content, encoding='utf-8')
print(f"Done. Lines: {content.count(chr(10))}")
print(f"get_api_key updated: {'_save_api_key' in content}")
print(f"CSS updated: {'#f0f4ff' in content}")
