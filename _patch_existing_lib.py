"""
Add:
 1. Existing Library tab (load .h/.cpp from disk, refine, test, upload)
 2. Test All button in results
 3. Generate Test for existing-lib components
 4. Modify option for existing-lib components
"""
from pathlib import Path

# Base classes to skip when scanning library
BASE_FILES = {
    "medgpt", "Node", "SensorNode", "ActuatorNode",
    "CommunicationNode", "ControllerNode", "NodeManager",
    "AutomationController",
}

path = Path(r'C:\Users\admin\Documents\medGPT-Object-Generator\medGPT-Object-Generator\component_code_description_generator.py')
c = path.read_text(encoding='utf-8')

# ─────────────────────────────────────────────────────────────────────────────
# 1. Add 4th tab
# ─────────────────────────────────────────────────────────────────────────────
c = c.replace(
    '    tab_batch, tab_single, tab_global = st.tabs(["📦  Batch — Multiple INO / ZIP", "📄  Single INO File", "🌐  Global Library Edit"])',
    '    tab_batch, tab_single, tab_lib, tab_global = st.tabs([\n'
    '        "📦  Batch — Multiple INO / ZIP",\n'
    '        "📄  Single INO File",\n'
    '        "📚  Existing Library",\n'
    '        "🌐  Global Library Edit",\n'
    '    ])'
)

# ─────────────────────────────────────────────────────────────────────────────
# 2. Insert EXISTING LIBRARY TAB content before the Global Edit tab
# ─────────────────────────────────────────────────────────────────────────────
EXISTING_LIB_TAB = '''
    # ─── EXISTING LIBRARY TAB ────────────────────────────────────────────────
    with tab_lib:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">📚 Existing Library Components</div>
          <p style="color:#64748b;font-size:.9rem;margin:0">
            Browse and edit <code>.h</code>/<code>.cpp</code> files already in your
            Arduino library. Refine code with AI, generate / re-generate tests,
            and upload directly to your board.
          </p>
        </div>""", unsafe_allow_html=True)

        # Determine lib src path
        _lib_src = Path(lib_path) if lib_path else (
            Path.home() / "Arduino" / "libraries" / f"medgpt_v{ver:.1f}" / "src"
        )

        if not _lib_src.exists():
            st.warning(f"Library path not found: `{_lib_src}`  \\n"
                       f"Click **Bootstrap Library** in the sidebar first.")
        else:
            # Scan for component .h files (skip base classes)
            _base = {"medgpt","Node","SensorNode","ActuatorNode","CommunicationNode",
                     "ControllerNode","NodeManager","AutomationController"}
            _h_files = [f for f in sorted(_lib_src.glob("*.h"))
                        if f.stem not in _base]

            if not _h_files:
                st.info(f"No component files found in `{_lib_src}`.  \\n"
                        "Generate some components first or check the library path.")
            else:
                st.success(f"✅ Found **{len(_h_files)}** component(s) in `{_lib_src}`")

                # "Test All" top-level button
                ta_col1, ta_col2 = st.columns([5, 1])
                with ta_col2:
                    test_all_lib = st.button("🧪 Test All", type="primary",
                                              use_container_width=True, key="lib_test_all",
                                              disabled=not api_key)

                if test_all_lib:
                    ta_ph = st.empty()
                    ta_prog = st.progress(0, text="Running tests...")
                    ta_log = []
                    for _i, _hf in enumerate(_h_files):
                        _cn = _hf.stem
                        ta_ph.info(f"⟳ Testing **{_cn}** ({_i+1}/{len(_h_files)})...")
                        # Check if test .ino already exists
                        _base_dir = Path(__file__).resolve().parent
                        _test_ino = _base_dir / "workdirectory_v1" / "objects" / _cn / f"{_cn}.ino"
                        if not _test_ino.exists():
                            # Generate test first
                            _h_code = _hf.read_text(encoding="utf-8")
                            _ok_t, _tc, _cc = generate_test_ino_code(
                                _cn, "sensor", ver, str(_hf))
                            if _ok_t:
                                save_test_ino_to_workspace(_cn, _tc, _cc or "")
                        if _test_ino.exists():
                            _ok_u, _um, _ = compile_and_upload_arduino_cli(
                                ino_file_path=str(_test_ino),
                                port=port, board_fqbn=board, makegpt_version=ver)
                            ta_log.append(f"{'✅' if _ok_u else '❌'} {_cn}: {_um}")
                        else:
                            ta_log.append(f"⚠ {_cn}: no test sketch")
                        ta_prog.progress((_i+1)/len(_h_files))
                    ta_ph.success("✅ Test All complete")
                    with st.expander("📋 Test All Results"):
                        st.text("\\n".join(ta_log))

                st.markdown("---")

                for _hf in _h_files:
                    _cn   = _hf.stem
                    _cf   = _lib_src / f"{_cn}.cpp"
                    _h_code   = _hf.read_text(encoding="utf-8")
                    _cpp_code = _cf.read_text(encoding="utf-8") if _cf.exists() else ""

                    with st.expander(f"📄  {_cn}", expanded=False):
                        # Code tabs
                        _lt1, _lt2, _lt3 = st.tabs(["📄 Header .h", "⚙️ Source .cpp", "✏️ Refine / Modify"])

                        with _lt1:
                            st.code(_h_code, language="cpp")
                            st.download_button(f"⬇ {_cn}.h", _h_code,
                                                file_name=f"{_cn}.h", mime="text/plain",
                                                key=f"lib_dl_h_{_cn}")

                        with _lt2:
                            st.code(_cpp_code or "— .cpp not found —", language="cpp")
                            if _cpp_code:
                                st.download_button(f"⬇ {_cn}.cpp", _cpp_code,
                                                    file_name=f"{_cn}.cpp", mime="text/plain",
                                                    key=f"lib_dl_cpp_{_cn}")

                        with _lt3:
                            st.markdown("""<div style="font-size:.8rem;color:#64748b;margin-bottom:.75rem">
                              Describe the change you want — Claude will modify the .h and .cpp files
                              and save directly to the library.
                            </div>""", unsafe_allow_html=True)

                            _lib_req = st.text_area(
                                "Change request:",
                                height=120,
                                placeholder=(
                                    "Examples:\\n"
                                    "• Add a calibrate() method\\n"
                                    "• Add error handling — return false if I2C fails\\n"
                                    "• Add getTemperatureF() converting Celsius to Fahrenheit\\n"
                                    "• Add Serial.println debug logging to every method"
                                ),
                                key=f"lib_ref_req_{_cn}",
                                label_visibility="collapsed",
                            )
                            _lr1, _lr2 = st.columns(2)
                            with _lr1:
                                _do_lib_refine = st.button(
                                    "🔧 Apply Modification", type="primary",
                                    key=f"lib_ref_btn_{_cn}",
                                    use_container_width=True,
                                    disabled=not api_key or not _lib_req.strip()
                                )
                            with _lr2:
                                _do_lib_test_gen = st.button(
                                    "🧪 Generate Test", type="secondary",
                                    key=f"lib_gen_test_{_cn}",
                                    use_container_width=True,
                                    disabled=not api_key
                                )

                            if _do_lib_refine and _lib_req.strip():
                                _rph = st.empty()
                                _rph.info(f"⟳ Refining **{_cn}** with Claude...")
                                _nh, _nc, _rerr = _refine_component(
                                    _cn, _h_code, _cpp_code, "", _lib_req, _rph)
                                _rph.empty()
                                if _rerr:
                                    st.error(f"❌ {_rerr}")
                                else:
                                    _hf.write_text(_nh, encoding="utf-8")
                                    if _cf.exists():
                                        _cf.write_text(_nc, encoding="utf-8")
                                    st.success(f"✅ **{_cn}** modified and saved to library!")
                                    st.rerun()

                            if _do_lib_test_gen:
                                with st.spinner(f"Generating test for {_cn}..."):
                                    _tok, _tc, _tcc = generate_test_ino_code(
                                        _cn, "sensor", ver, str(_hf))
                                if _tok:
                                    save_test_ino_to_workspace(_cn, _tc, _tcc or "")
                                    st.success(f"✅ Test sketch generated for **{_cn}**!")
                                    st.session_state[f"lib_test_ready_{_cn}"] = True
                                    st.rerun()
                                else:
                                    st.error(f"❌ Test generation failed: {_tc}")

                        # Upload & Test section
                        st.markdown("""<div style="margin-top:1rem;padding-top:1rem;
                            border-top:1px solid #e2e8f0">
                          <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                                      letter-spacing:.1em;color:#94a3b8;margin-bottom:.75rem">
                            🚀 Upload & Test
                          </div>
                        </div>""", unsafe_allow_html=True)

                        _base_dir2 = Path(__file__).resolve().parent
                        _test_ino_path = _base_dir2 / "workdirectory_v1" / "objects" / _cn / f"{_cn}.ino"
                        _test_exists = _test_ino_path.exists()

                        _up1, _up2, _up3, _up4 = st.columns([3, 2, 1, 1])
                        with _up1:
                            _lp = st.text_input("Port", value=port,
                                                 key=f"lib_port_{_cn}",
                                                 placeholder="COM3")
                        with _up2:
                            _lb = st.selectbox("Board", [
                                "esp32:esp32:esp32s3","esp32:esp32:esp32",
                                "esp32:esp32:esp32c3","esp32:esp32:esp32s2",
                            ], key=f"lib_board_{_cn}")
                        with _up3:
                            st.markdown("<div style='margin-top:1.6rem'></div>", unsafe_allow_html=True)
                            _do_gen_and_upload = st.button(
                                "🧪 Test", type="secondary",
                                key=f"lib_test_{_cn}", use_container_width=True,
                                disabled=not _test_exists
                            )
                        with _up4:
                            st.markdown("<div style='margin-top:1.6rem'></div>", unsafe_allow_html=True)
                            _do_upload = st.button(
                                "📤 Upload", type="primary",
                                key=f"lib_upload_{_cn}", use_container_width=True,
                                disabled=not _test_exists
                            )

                        if not _test_exists:
                            st.caption("⚠ Generate test first using the **🧪 Generate Test** button above.")

                        if _do_gen_and_upload and _test_exists:
                            _ul = []
                            def _lcb(k, m): _ul.append(str(m))
                            with st.spinner(f"Compiling {_cn}..."):
                                _ok2, _msg2, _ = compile_and_upload_arduino_cli(
                                    ino_file_path=str(_test_ino_path),
                                    port=_lp, board_fqbn=_lb, makegpt_version=ver,
                                    progress_callback=_lcb)
                            if _ok2:
                                st.success(f"✅ {_cn} compiled & running!")
                            else:
                                st.error(f"❌ {_msg2}")
                            if _ul:
                                with st.expander("📋 Build Log"):
                                    st.text("\\n".join(_ul))

                        if _do_upload and _test_exists:
                            _ul2 = []
                            def _lcb2(k, m): _ul2.append(str(m))
                            with st.spinner(f"Uploading {_cn}..."):
                                _ok3, _msg3, _ = compile_and_upload_arduino_cli(
                                    ino_file_path=str(_test_ino_path),
                                    port=_lp, board_fqbn=_lb, makegpt_version=ver,
                                    progress_callback=_lcb2)
                            if _ok3:
                                st.success(f"✅ {_cn} uploaded!")
                            else:
                                st.error(f"❌ {_msg3}")
                            if _ul2:
                                with st.expander("📋 Build Log"):
                                    st.text("\\n".join(_ul2))

'''

c = c.replace(
    '    # ─── GLOBAL LIBRARY EDIT TAB',
    EXISTING_LIB_TAB + '    # ─── GLOBAL LIBRARY EDIT TAB'
)

# ─────────────────────────────────────────────────────────────────────────────
# 3. Add "Test All" button in the main RESULTS section
# ─────────────────────────────────────────────────────────────────────────────
c = c.replace(
    '''    st.divider()
    total = len(results)
    done  = sum(1 for r in results.values() if r.get("done"))
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📦 Components", total)
    m2.metric("✅ Successful", done)
    m3.metric("❌ Errors", total - done)
    m4.metric("📚 Library", f"v{ver:.1f}")

    st.markdown("### 🔧 Generated Components")''',

    '''    st.divider()
    total = len(results)
    done  = sum(1 for r in results.values() if r.get("done"))
    _mc1, _mc2, _mc3, _mc4, _mc5 = st.columns([2,2,2,2,2])
    _mc1.metric("📦 Components", total)
    _mc2.metric("✅ Successful", done)
    _mc3.metric("❌ Errors", total - done)
    _mc4.metric("📚 Library", f"v{ver:.1f}")
    with _mc5:
        st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)
        if st.button("🧪 Test All", type="primary",
                      use_container_width=True, key="test_all_btn",
                      disabled=not api_key):
            _ta_ph = st.empty()
            _ta_log = []
            _items = list(results.values())
            _ta_prog = st.progress(0, text="Running all tests...")
            for _ti, _tr in enumerate(_items):
                _tc_name = _tr.get("component_name", "?")
                _ta_ph.info(f"⟳ Testing **{_tc_name}** ({_ti+1}/{len(_items)})...")
                _tp = _tr.get("test_path")
                if not _tp:
                    # Try to generate test
                    if _tr.get("header_path"):
                        _tok, _tcode, _tcc = generate_test_ino_code(
                            _tc_name, _tr.get("component_type","sensor"),
                            ver, _tr["header_path"], toml_content=_tr.get("toml",""))
                        if _tok:
                            _saved_tp, _ = save_test_ino_to_workspace(_tc_name, _tcode, _tcc or "")
                            _tp = str(_saved_tp) if _saved_tp else None
                            _tr["test_path"] = _tp
                            _tr["test_code"] = _tcode
                if _tp:
                    _tok2, _tm2, _ = compile_and_upload_arduino_cli(
                        ino_file_path=_tp, port=port, board_fqbn=board,
                        makegpt_version=ver)
                    _ta_log.append(f"{'✅' if _tok2 else '❌'} {_tc_name}: {_tm2}")
                else:
                    _ta_log.append(f"⚠ {_tc_name}: no test sketch")
                _ta_prog.progress((_ti+1)/len(_items))
            _ta_ph.success("✅ All tests complete!")
            with st.expander("📋 Test All Results", expanded=True):
                st.text("\\n".join(_ta_log))

    st.markdown("### 🔧 Generated Components")'''
)

path.write_text(c, encoding='utf-8')
print(f"Done. Lines: {c.count(chr(10))}")
print(f"  tab_lib: {'tab_lib' in c}")
print(f"  EXISTING LIBRARY TAB: {'Existing Library Components' in c}")
print(f"  Test All (results): {'test_all_btn' in c}")
print(f"  lib_test_all: {'lib_test_all' in c}")
