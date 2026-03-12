"""Patch script: replaces main() in component_code_description_generator.py"""
from pathlib import Path

target = Path(__file__).parent / "component_code_description_generator.py"
content = target.read_text(encoding="utf-8")

# Keep everything before def main()
main_start = content.index("\ndef main():")
keep = content[:main_start]

new_main = '''

def main():
    st.set_page_config(
        page_title="MedGPT HAL Generator",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # ── CSS ────────────────────────────────────────────────────────────────────
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
    html,body,[class*="css"]{font-family:\'Inter\',sans-serif;}
    .stApp{background:#0d1117;color:#e6edf3;}
    #MainMenu,footer,header{visibility:hidden;}
    [data-testid="stSidebar"]{background:linear-gradient(180deg,#161b22 0%,#0d1117 100%);border-right:1px solid #30363d;}
    [data-testid="stSidebar"] *{color:#c9d1d9 !important;}
    [data-testid="stSidebar"] hr{border-color:#30363d !important;}
    .main .block-container{padding:1.5rem 2.5rem;max-width:1400px;}
    [data-testid="stBaseButton-primary"]{background:linear-gradient(135deg,#238636,#2ea043) !important;border:none !important;border-radius:8px !important;font-weight:600 !important;box-shadow:0 2px 8px rgba(46,160,67,.35) !important;transition:all .2s !important;}
    [data-testid="stBaseButton-primary"]:hover{box-shadow:0 4px 16px rgba(46,160,67,.55) !important;transform:translateY(-1px) !important;}
    [data-testid="stBaseButton-secondary"]{background:#21262d !important;border:1px solid #30363d !important;border-radius:8px !important;color:#c9d1d9 !important;font-weight:500 !important;transition:all .2s !important;}
    [data-testid="stBaseButton-secondary"]:hover{border-color:#58a6ff !important;color:#58a6ff !important;}
    [data-testid="stSelectbox"]>div>div{background:#21262d !important;border:1px solid #30363d !important;border-radius:8px !important;color:#e6edf3 !important;}
    [data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{background:#21262d !important;border:1px solid #30363d !important;border-radius:8px !important;color:#e6edf3 !important;font-family:\'JetBrains Mono\',monospace !important;}
    [data-testid="stTextInput"] input:focus,[data-testid="stTextArea"] textarea:focus{border-color:#58a6ff !important;box-shadow:0 0 0 3px rgba(88,166,255,.15) !important;}
    pre,code,.stCode{background:#161b22 !important;border:1px solid #30363d !important;border-radius:8px !important;font-family:\'JetBrains Mono\',monospace !important;font-size:.82rem !important;}
    [data-testid="stAlert"]{border-radius:10px !important;border-left-width:4px !important;}
    [data-testid="stExpander"]{background:#161b22 !important;border:1px solid #30363d !important;border-radius:10px !important;}
    [data-testid="stExpander"] summary{font-weight:500 !important;color:#c9d1d9 !important;}
    [data-testid="stMetric"]{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:12px 16px;}
    [data-testid="stMetricValue"]{color:#58a6ff !important;font-weight:700 !important;}
    [data-testid="stMetricLabel"]{color:#8b949e !important;font-size:.75rem !important;text-transform:uppercase;letter-spacing:.06em;}
    hr{border-color:#30363d !important;}
    [data-testid="stDownloadButton"] button{background:#21262d !important;border:1px solid #30363d !important;border-radius:8px !important;color:#79c0ff !important;font-size:.85rem !important;transition:all .2s !important;}
    [data-testid="stDownloadButton"] button:hover{border-color:#79c0ff !important;background:#1f3a5f33 !important;}
    [data-testid="stTabs"] [data-baseweb="tab-list"]{background:#161b22;border-radius:10px;padding:4px;border:1px solid #30363d;gap:4px;}
    [data-testid="stTabs"] [data-baseweb="tab"]{background:transparent;border-radius:8px;color:#8b949e;font-weight:500;padding:8px 20px;}
    [data-testid="stTabs"] [aria-selected="true"]{background:#21262d !important;color:#e6edf3 !important;}
    [data-testid="stFileUploader"]{background:#161b22;border:2px dashed #30363d;border-radius:12px;padding:1rem;}
    [data-testid="stFileUploader"]:hover{border-color:#58a6ff;}
    .hal-card{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:1.25rem 1.5rem;margin-bottom:1rem;}
    .hal-card-title{font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:.75rem;padding-bottom:.5rem;border-bottom:1px solid #30363d;}
    .step-bar{display:flex;gap:0;margin:.75rem 0 1rem;}
    .step{flex:1;padding:7px 4px;text-align:center;font-size:.7rem;font-weight:600;background:#21262d;color:#8b949e;border:1px solid #30363d;}
    .step:first-child{border-radius:8px 0 0 8px;}
    .step:last-child{border-radius:0 8px 8px 0;}
    .step.done{background:#12261e;color:#3fb950;border-color:#2ea043;}
    .step.active{background:#1f3a5f;color:#58a6ff;border-color:#1f6feb;}
    .step.error{background:#2d1313;color:#f85149;border-color:#da3633;}
    .badge{display:inline-block;padding:2px 10px;border-radius:20px;font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:.06em;}
    .badge-sensor{background:#1f3a5f;color:#79c0ff;border:1px solid #1f6feb;}
    .badge-actuator{background:#3d2000;color:#ffa657;border:1px solid #d4a72c;}
    .badge-comm{background:#12261e;color:#3fb950;border:1px solid #2ea043;}
    .badge-other{background:#2d1d3d;color:#d2a8ff;border:1px solid #8957e5;}
    ::-webkit-scrollbar{width:6px;height:6px;}
    ::-webkit-scrollbar-track{background:#0d1117;}
    ::-webkit-scrollbar-thumb{background:#30363d;border-radius:3px;}
    ::-webkit-scrollbar-thumb:hover{background:#58a6ff;}
    </style>
    """, unsafe_allow_html=True)

    # ── Session state defaults ─────────────────────────────────────────────────
    _defaults = {
        "hal_version":      1.1,
        "hal_port":         _get_default_port(),
        "hal_board":        "esp32:esp32:esp32s3",
        "pipeline_results": {},
        "single_toml":      "",
        "single_fname":     "",
    }
    for k, v in _defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    ver = st.session_state["hal_version"]

    # ── SIDEBAR ────────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center;padding:1.4rem 0 1rem">
          <div style="font-size:2.2rem">⚡</div>
          <div style="font-size:1.15rem;font-weight:700;color:#58a6ff;letter-spacing:.02em">MedGPT</div>
          <div style="font-size:.6rem;color:#484f58;letter-spacing:.18em;text-transform:uppercase;margin-top:2px">HAL Generator</div>
        </div>""", unsafe_allow_html=True)

        st.markdown(\'<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:4px">🔑 Anthropic API Key</div>\', unsafe_allow_html=True)
        st.text_input("", type="password", key="anthropic_api_key",
                      label_visibility="collapsed", placeholder="sk-ant-api03-...")
        api_key = get_api_key()
        if not api_key:
            st.error("⚠ API key required")

        st.divider()

        st.markdown(\'<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:6px">📦 Library Version</div>\', unsafe_allow_html=True)
        c1, c2, c3 = st.columns([4, 1, 1])
        with c1:
            st.markdown(f\'<div style="font-size:1.8rem;font-weight:700;color:#58a6ff;line-height:1">v{ver:.1f}</div>\', unsafe_allow_html=True)
        with c2:
            if st.button("➖", key="v_dn", use_container_width=True):
                st.session_state["hal_version"] = round(max(1.0, ver - 0.1), 1)
                st.rerun()
        with c3:
            if st.button("➕", key="v_up", use_container_width=True):
                st.session_state["hal_version"] = round(ver + 0.1, 1)
                st.rerun()

        st.markdown(\'<div style="margin-top:8px"></div>\', unsafe_allow_html=True)
        if st.button("🚀 Bootstrap Library", use_container_width=True, type="primary"):
            with st.spinner("Installing framework files..."):
                ok, msg, files = bootstrap_medgpt_library(ver)
            if ok:
                st.success(f"✅ {len(files)} files installed to library v{ver:.1f}")
            else:
                st.error(msg)

        st.divider()

        st.markdown(\'<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:6px">🔌 Upload Settings</div>\', unsafe_allow_html=True)
        st.text_input("Serial Port", key="hal_port", placeholder="COM3  or  /dev/ttyUSB0")
        st.selectbox("Board FQBN", [
            "esp32:esp32:esp32s3",
            "esp32:esp32:esp32",
            "esp32:esp32:esp32c3",
            "esp32:esp32:esp32s2",
        ], key="hal_board")

        st.divider()

        default_lib = str(Path.home() / "Arduino" / "libraries" / f"medgpt_v{ver:.1f}" / "src")
        st.markdown(\'<div style="font-size:.7rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#8b949e;margin-bottom:4px">📁 Library Path (src/)</div>\', unsafe_allow_html=True)
        st.text_input("", value=default_lib, key="hal_lib_path", label_visibility="collapsed")

        st.divider()

        if st.button("🗑 Clear All Results", use_container_width=True):
            st.session_state["pipeline_results"] = {}
            st.session_state["single_toml"] = ""
            st.session_state["single_fname"] = ""
            st.rerun()

    # Re-read session values after sidebar
    ver      = st.session_state["hal_version"]
    api_key  = get_api_key()
    port     = st.session_state.get("hal_port", _get_default_port())
    board    = st.session_state.get("hal_board", "esp32:esp32:esp32s3")
    lib_path = st.session_state.get("hal_lib_path", "")

    # ── HERO HEADER ────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#161b22,#0d1117);border:1px solid #30363d;
                border-radius:16px;padding:1.4rem 2rem;margin-bottom:1.5rem;position:relative;overflow:hidden;">
      <div style="position:absolute;top:0;left:0;right:0;height:3px;
                  background:linear-gradient(90deg,#f78166,#ffa657,#e3b341,#3fb950,#58a6ff,#bc8cff);"></div>
      <div style="display:flex;align-items:center;gap:1.2rem;flex-wrap:wrap">
        <div style="font-size:3rem;line-height:1">⚡</div>
        <div>
          <div style="font-size:1.7rem;font-weight:700;color:#e6edf3">
            MedGPT <span style="background:linear-gradient(90deg,#58a6ff,#bc8cff);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;">HAL Generator</span>
          </div>
          <div style="font-size:.85rem;color:#8b949e;margin-top:3px">
            Upload INO files &nbsp;→&nbsp; Extract TOML &nbsp;→&nbsp; Generate C++ HAL
            &nbsp;→&nbsp; Library &nbsp;→&nbsp; Test &nbsp;→&nbsp; Upload &nbsp;·&nbsp; v{ver:.1f}
          </div>
        </div>
        <div style="margin-left:auto;display:flex;gap:.6rem;flex-wrap:wrap;align-items:center">
          <span class="badge badge-sensor">AI-Powered</span>
          <span class="badge badge-comm">INO → HAL</span>
          <span class="badge badge-actuator">ESP32-S3</span>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    # ── PIPELINE HELPERS ───────────────────────────────────────────────────────
    def _parse_comp_type(toml_str):
        try:
            d = toml.loads(toml_str)
            return d.get("component", {}).get("type", "other").lower()
        except Exception:
            return "other"

    def _step_bar(steps):
        labels = [("toml", "1 · INO→TOML"), ("code", "2 · Gen Code"),
                  ("library", "3 · Library"), ("test", "4 · Test")]
        icons  = {"done": "✅", "active": "⟳", "error": "❌", "pending": "○"}
        html   = \'<div class="step-bar">\'
        for k, label in labels:
            s = steps.get(k, "pending")
            html += f\'<div class="step {s}">{icons.get(s,"○")} {label}</div>\'
        return html + "</div>"

    def _run_pipeline(fname, ino_content, ph):
        import re as _re
        comp = _re.sub(r\'[^A-Za-z0-9]\', \'\', Path(fname).stem)
        res = {
            "component_name": comp, "filename": fname,
            "toml": "", "header_code": "", "cpp_code": "", "test_code": "",
            "component_type": "other",
            "header_path": None, "cpp_path": None, "test_path": None,
            "steps": {"toml":"pending","code":"pending","library":"pending","test":"pending"},
            "errors": [], "done": False,
        }

        # Step 1 — INO → TOML
        res["steps"]["toml"] = "active"
        ph.info(f"⟳ **{comp}** · Step 1/4 — Extracting TOML...")
        try:
            toml_str = _ino_call_claude(api_key, ino_content, fname)
            valid, err = _ino_validate_toml(toml_str)
            if not valid:
                res["steps"]["toml"] = "error"
                res["errors"].append(f"TOML invalid: {err}")
                ph.error(f"❌ **{comp}** · TOML error: {err}")
                return res
            res["toml"] = toml_str
            res["component_type"] = _parse_comp_type(toml_str)
            res["steps"]["toml"] = "done"
        except Exception as ex:
            res["steps"]["toml"] = "error"
            res["errors"].append(f"INO→TOML: {ex}")
            ph.error(f"❌ **{comp}** · {ex}")
            return res

        # Step 2 — Generate .h + .cpp
        res["steps"]["code"] = "active"
        ph.info(f"⟳ **{comp}** · Step 2/4 — Generating .h and .cpp...")
        try:
            h_path, c_path, gen_msg = generate_code_objects_with_claude(comp, res["toml"])
            if not h_path:
                res["steps"]["code"] = "error"
                res["errors"].append(f"Code gen: {gen_msg}")
                ph.error(f"❌ **{comp}** · {gen_msg}")
                return res
            res["header_path"] = h_path
            res["cpp_path"]    = c_path
            res["header_code"] = Path(h_path).read_text(encoding="utf-8")
            res["cpp_code"]    = Path(c_path).read_text(encoding="utf-8")
            res["steps"]["code"] = "done"
        except Exception as ex:
            res["steps"]["code"] = "error"
            res["errors"].append(f"Code gen: {ex}")
            ph.error(f"❌ **{comp}** · {ex}")
            return res

        # Step 3 — Copy to Library
        res["steps"]["library"] = "active"
        ph.info(f"⟳ **{comp}** · Step 3/4 — Adding to library...")
        try:
            ok, lib_msg, _ = copy_to_makegpt_library(
                component_name=comp,
                component_type=res["component_type"],
                header_path=res["header_path"],
                cpp_path=res["cpp_path"],
                version=ver,
                toml_content=res["toml"],
                library_path=lib_path or None,
            )
            res["steps"]["library"] = "done" if ok else "error"
            if not ok:
                res["errors"].append(f"Library: {lib_msg}")
        except Exception as ex:
            res["steps"]["library"] = "error"
            res["errors"].append(f"Library: {ex}")

        # Step 4 — Generate Test
        res["steps"]["test"] = "active"
        ph.info(f"⟳ **{comp}** · Step 4/4 — Generating test sketch...")
        try:
            ok, test_or_err, config_str = generate_test_ino_code(
                comp, res["component_type"], ver,
                res["header_path"], toml_content=res["toml"]
            )
            if ok:
                res["test_code"] = test_or_err
                t_path, _ = save_test_ino_to_workspace(comp, test_or_err, config_str or "")
                res["test_path"] = str(t_path) if t_path else None
                res["steps"]["test"] = "done"
            else:
                res["steps"]["test"] = "error"
                res["errors"].append(f"Test: {test_or_err}")
        except Exception as ex:
            res["steps"]["test"] = "error"
            res["errors"].append(f"Test: {ex}")

        res["done"] = not any(v == "error" for v in res["steps"].values())
        ph.empty()
        return res

    # ── TABS — UPLOAD ──────────────────────────────────────────────────────────
    tab_batch, tab_single = st.tabs(["📦  Batch — Multiple INO / ZIP", "📄  Single INO File"])

    # ─── BATCH TAB ────────────────────────────────────────────────────────────
    with tab_batch:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">📁 Upload Hardware INO Files</div>
          <p style="color:#8b949e;font-size:.9rem;margin:0">
            Drop multiple <code>.ino</code> files or a <code>.zip</code> folder.
            The full pipeline runs automatically for every component:
            <b>INO → TOML → .h/.cpp → Library → Test Sketch</b>.
          </p>
        </div>""", unsafe_allow_html=True)

        batch_files = st.file_uploader(
            "Drop files here",
            type=["ino", "zip"],
            accept_multiple_files=True,
            key="batch_uploader",
            label_visibility="collapsed",
        )

        ino_list = []
        if batch_files:
            import zipfile, io as _io
            for f in batch_files:
                raw = f.read()
                if f.name.lower().endswith(".zip"):
                    try:
                        zf = zipfile.ZipFile(_io.BytesIO(raw))
                        for zname in zf.namelist():
                            if zname.endswith(".ino") and "__MACOSX" not in zname:
                                ino_list.append((zname.split("/")[-1],
                                                 zf.read(zname).decode("utf-8", errors="replace")))
                    except Exception as ze:
                        st.error(f"ZIP error: {ze}")
                elif f.name.lower().endswith(".ino"):
                    ino_list.append((f.name, raw.decode("utf-8", errors="replace")))

        if ino_list:
            ic, bc = st.columns([4, 1])
            with ic:
                st.success(f"✅ {len(ino_list)} file(s): **{', '.join(n for n,_ in ino_list)}**")
            with bc:
                gen_all = st.button("⚡ Generate All", type="primary",
                                     use_container_width=True,
                                     disabled=not api_key, key="batch_gen")
            if gen_all:
                prog = st.progress(0, text="Starting...")
                ph   = st.empty()
                for i, (fn, code) in enumerate(ino_list):
                    r = _run_pipeline(fn, code, ph)
                    st.session_state["pipeline_results"][fn] = r
                    prog.progress((i + 1) / len(ino_list), text=f"Processed {i+1}/{len(ino_list)}: {fn}")
                ph.success("✅ All components processed!")
                st.rerun()

    # ─── SINGLE TAB ───────────────────────────────────────────────────────────
    with tab_single:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">📄 Single INO File</div>
          <p style="color:#8b949e;font-size:.9rem;margin:0">
            Upload one <code>.ino</code> file. Review and optionally edit the extracted TOML
            before generating code.
          </p>
        </div>""", unsafe_allow_html=True)

        single_file = st.file_uploader(
            "Upload .ino", type=["ino"], key="single_uploader",
            label_visibility="collapsed",
        )

        if single_file:
            fname   = single_file.name
            content = single_file.read().decode("utf-8", errors="replace")
            if st.session_state.get("single_fname") != fname:
                st.session_state["single_fname"] = fname
                st.session_state["single_toml"]  = ""

            left, right = st.columns(2, gap="large")
            with left:
                st.markdown("**📥 INO Source**")
                preview = content if len(content) <= 4000 else content[:4000] + "\\n… (truncated)"
                st.code(preview, language="cpp")

            with right:
                st.markdown("**📝 TOML Configuration**")
                if not st.session_state["single_toml"]:
                    st.info("Click **Extract TOML** to analyse the INO with Claude AI.")
                    if st.button("🔍 Extract TOML", type="primary",
                                  disabled=not api_key, key="extract_btn"):
                        with st.spinner("Analysing with Claude..."):
                            try:
                                ts = _ino_call_claude(api_key, content, fname)
                                st.session_state["single_toml"] = ts
                                st.rerun()
                            except Exception as ex:
                                st.error(f"❌ {ex}")
                else:
                    edited = st.text_area("", value=st.session_state["single_toml"],
                                           height=360, key="toml_editor",
                                           label_visibility="collapsed")
                    st.session_state["single_toml"] = edited
                    ca, cb = st.columns(2)
                    with ca:
                        if st.button("🔄 Re-extract", use_container_width=True, key="re_extract"):
                            st.session_state["single_toml"] = ""
                            st.rerun()
                    with cb:
                        gen_s = st.button("⚡ Generate Code", type="primary",
                                           use_container_width=True,
                                           disabled=not api_key, key="gen_single")
                    if gen_s:
                        ph = st.empty()
                        r  = _run_pipeline(fname, content, ph)
                        r["toml"] = st.session_state["single_toml"]
                        st.session_state["pipeline_results"][fname] = r
                        st.rerun()

    # ── RESULTS ────────────────────────────────────────────────────────────────
    results = st.session_state.get("pipeline_results", {})
    if not results:
        st.markdown("""
        <div style="text-align:center;padding:3rem 0 2rem;color:#484f58">
          <div style="font-size:3rem">📭</div>
          <div style="font-size:1rem;margin-top:.5rem">No components yet</div>
          <div style="font-size:.8rem;margin-top:.3rem">Upload INO files above to get started</div>
        </div>""", unsafe_allow_html=True)
        return

    st.divider()
    total = len(results)
    done  = sum(1 for r in results.values() if r.get("done"))
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📦 Components", total)
    m2.metric("✅ Successful", done)
    m3.metric("❌ Errors", total - done)
    m4.metric("📚 Library", f"v{ver:.1f}")

    st.markdown("### 🔧 Generated Components")

    for fname, res in results.items():
        comp  = res.get("component_name", fname)
        ctype = res.get("component_type", "other")
        icon  = "✅" if res.get("done") else "❌"
        badge = {"sensor":"badge-sensor","actuator":"badge-actuator",
                 "communication":"badge-comm","controller":"badge-comm"}.get(ctype, "badge-other")

        with st.expander(f"{icon}  {comp}", expanded=True):
            st.markdown(res.get("steps") and
                        __import__("builtins").__dict__.get("_sb") or
                        _step_bar(res.get("steps", {})), unsafe_allow_html=True)

            st.markdown(
                f\'<span class="badge {badge}">{ctype}</span> \'
                f\'<span style="color:#484f58;font-size:.8rem;margin-left:8px">{fname}</span>\',
                unsafe_allow_html=True
            )

            for err in res.get("errors", []):
                st.warning(f"⚠ {err}")

            t_toml, t_h, t_cpp, t_test = st.tabs(
                ["📋 TOML", "📄 .h Header", "⚙️ .cpp Source", "🧪 Test .ino"]
            )
            with t_toml:
                st.code(res.get("toml") or "— not generated —", language="toml")
            with t_h:
                h = res.get("header_code", "")
                st.code(h or "— not generated —", language="cpp")
                if h:
                    st.download_button(f"⬇ {comp}.h", h,
                                        file_name=f"{comp}.h", mime="text/plain",
                                        key=f"dl_h_{comp}")
            with t_cpp:
                c = res.get("cpp_code", "")
                st.code(c or "— not generated —", language="cpp")
                if c:
                    st.download_button(f"⬇ {comp}.cpp", c,
                                        file_name=f"{comp}.cpp", mime="text/plain",
                                        key=f"dl_cpp_{comp}")
            with t_test:
                t = res.get("test_code", "")
                st.code(t or "— not generated —", language="cpp")
                if t:
                    st.download_button(f"⬇ {comp}_test.ino", t,
                                        file_name=f"{comp}_test.ino", mime="text/plain",
                                        key=f"dl_ino_{comp}")

            # Upload & Test
            st.markdown("""<div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #30363d">
              <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.1em;color:#8b949e;margin-bottom:.75rem">
                🚀 Upload & Test
              </div>
            </div>""", unsafe_allow_html=True)

            pc1, pc2, pc3 = st.columns([3, 2, 1])
            with pc1:
                up_port = st.text_input("Serial Port", value=port,
                                         key=f"p_{comp}", placeholder="COM3")
            with pc2:
                up_board = st.selectbox("Board", [
                    "esp32:esp32:esp32s3","esp32:esp32:esp32",
                    "esp32:esp32:esp32c3","esp32:esp32:esp32s2",
                ], key=f"b_{comp}")
            with pc3:
                st.markdown("<div style=\'margin-top:1.6rem\'></div>", unsafe_allow_html=True)
                do_upload = st.button("📤 Upload", type="primary",
                                       key=f"up_{comp}", use_container_width=True,
                                       disabled=not bool(res.get("test_path")))

            if do_upload and res.get("test_path"):
                build_log = []
                def _cb(kind, msg): build_log.append(str(msg))
                with st.spinner(f"Compiling & uploading {comp}..."):
                    ok, msg, _ = compile_and_upload_arduino_cli(
                        ino_file_path=res["test_path"],
                        port=up_port,
                        board_fqbn=up_board,
                        progress_callback=_cb,
                        makegpt_version=ver,
                    )
                if ok:
                    st.success(f"✅ {comp} uploaded!")
                else:
                    st.error(f"❌ Upload failed: {msg}")
                if build_log:
                    with st.expander("📋 Build Log"):
                        st.text("\\n".join(build_log))

    # Footer
    st.markdown("""
    <div style="text-align:center;padding:2.5rem 0 1rem;color:#484f58;font-size:.75rem">
      ⚡ MedGPT HAL Generator &nbsp;·&nbsp; ESP32-S3 Arduino HAL &nbsp;·&nbsp; Powered by Claude AI
    </div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
'''

new_content = keep + new_main
target.write_text(new_content, encoding="utf-8")
print(f"Written: {len(new_content)} chars, {new_content.count(chr(10))} lines")
