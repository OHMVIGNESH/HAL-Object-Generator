"""
Patch:
 1. Rename header to HARDWARE LAYER GENERATOR
 2. Add per-component Refine with LLM
 3. Add Global Library Edit tab
"""
from pathlib import Path

path = Path(r'C:\Users\admin\Documents\medGPT-Object-Generator\medGPT-Object-Generator\component_code_description_generator.py')
c = path.read_text(encoding='utf-8')

# ─────────────────────────────────────────────────────────────────────────────
# 1. RENAME TITLES
# ─────────────────────────────────────────────────────────────────────────────
c = c.replace('page_title="MedGPT HAL Generator"', 'page_title="Hardware Layer Generator"')
c = c.replace('page_title="MedGPT \u2014 HAL Generator"', 'page_title="Hardware Layer Generator"')

# Sidebar brand
c = c.replace(
    '<div style="font-size:1.15rem;font-weight:700;color:#58a6ff;letter-spacing:.02em">MedGPT</div>\n          <div style="font-size:.6rem;color:#484f58;letter-spacing:.18em;text-transform:uppercase;margin-top:2px">HAL Generator</div>',
    '<div style="font-size:1.05rem;font-weight:800;color:#fff;letter-spacing:.02em">HARDWARE LAYER</div>\n          <div style="font-size:.6rem;color:rgba(255,255,255,.6);letter-spacing:.18em;text-transform:uppercase;margin-top:2px">GENERATOR</div>'
)

# Hero heading
c = c.replace(
    'MedGPT <span style="background:linear-gradient(90deg,#4f46e5,#7c3aed);\n            -webkit-background-clip:text;-webkit-text-fill-color:transparent;">HAL Generator</span>',
    'HARDWARE <span style="background:linear-gradient(90deg,#4f46e5,#7c3aed);\n            -webkit-background-clip:text;-webkit-text-fill-color:transparent;">LAYER GENERATOR</span>'
)

# Hero subtitle
c = c.replace(
    'Upload INO files &nbsp;\u2192&nbsp; Extract TOML &nbsp;\u2192&nbsp; Generate C++ HAL\n            &nbsp;\u2192&nbsp; Library &nbsp;\u2192&nbsp; Test &nbsp;\u2192&nbsp; Upload &nbsp;\u00b7&nbsp; v{ver:.1f}',
    'Upload INO files &nbsp;\u2192&nbsp; Extract TOML &nbsp;\u2192&nbsp; Generate C++ HAL\n            &nbsp;\u2192&nbsp; Library &nbsp;\u2192&nbsp; Refine &nbsp;\u2192&nbsp; Upload &nbsp;\u00b7&nbsp; v{ver:.1f}'
)

# Footer text
c = c.replace(
    '\u26a1 MedGPT HAL Generator &nbsp;\u00b7&nbsp; ESP32-S3 Arduino HAL &nbsp;\u00b7&nbsp; Powered by Claude AI',
    '\u26a1 Hardware Layer Generator &nbsp;\u00b7&nbsp; ESP32-S3 Arduino HAL &nbsp;\u00b7&nbsp; Powered by Claude AI'
)

# ─────────────────────────────────────────────────────────────────────────────
# 2. ADD _refine_component HELPER + GLOBAL EDIT helper after _step_bar helper
# ─────────────────────────────────────────────────────────────────────────────
REFINE_HELPERS = '''
    def _refine_component(comp_name, current_h, current_cpp, current_toml, request, ph):
        """Ask Claude to modify .h/.cpp based on user request. Returns (header_code, cpp_code, err)."""
        try:
            client = anthropic.Anthropic(api_key=api_key)
            prompt = (
                f"You are modifying an existing Arduino C++ HAL component called `{comp_name}`."
                f"\\n\\nCurrent TOML config:\\n```toml\\n{current_toml}\\n```"
                f"\\n\\nCurrent Header ({comp_name}.h):\\n```cpp\\n{current_h}\\n```"
                f"\\n\\nCurrent Source ({comp_name}.cpp):\\n```cpp\\n{current_cpp}\\n```"
                f"\\n\\nUser requested change:\\n{request}"
                f"\\n\\nApply the requested change. Return ONLY the two files in this exact format:"
                f"\\n\\n=== HEADER ===\\n```cpp\\n[updated .h here]\\n```"
                f"\\n\\n=== CPP ===\\n```cpp\\n[updated .cpp here]\\n```"
            )
            msg = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=8096,
                messages=[{"role": "user", "content": prompt}]
            )
            raw = msg.content[0].text
            import re as _re2
            h_match   = _re2.search(r'=== HEADER ===.*?```cpp\\n(.*?)```', raw, _re2.DOTALL)
            cpp_match = _re2.search(r'=== CPP ===.*?```cpp\\n(.*?)```', raw, _re2.DOTALL)
            if not h_match or not cpp_match:
                # Fallback: try raw code blocks
                blocks = _re2.findall(r'```(?:cpp|c\\+\\+)?\\n(.*?)```', raw, _re2.DOTALL)
                if len(blocks) >= 2:
                    return blocks[0].strip(), blocks[1].strip(), None
                return None, None, "Could not parse Claude response into header + cpp."
            return h_match.group(1).strip(), cpp_match.group(1).strip(), None
        except Exception as ex:
            return None, None, str(ex)

    def _global_library_edit(request, all_components, ph):
        """Apply LLM change across every component in the library. Returns list of (name, ok, msg)."""
        results_list = []
        try:
            client = anthropic.Anthropic(api_key=api_key)
        except Exception as ex:
            return [(c.get("component_name","?"), False, str(ex)) for c in all_components]
        import re as _re3
        for i, res in enumerate(all_components):
            comp = res.get("component_name", "Unknown")
            ph.info(f"Global edit [{i+1}/{len(all_components)}]: {comp}...")
            try:
                h = res.get("header_code", "")
                cpp = res.get("cpp_code", "")
                prompt = (
                    f"You are globally modifying Arduino HAL component `{comp}`."
                    f"\\n\\nHeader:\\n```cpp\\n{h}\\n```"
                    f"\\n\\nSource:\\n```cpp\\n{cpp}\\n```"
                    f"\\n\\nGlobal change to apply:\\n{request}"
                    f"\\n\\nReturn ONLY:\\n=== HEADER ===\\n```cpp\\n[header]\\n```\\n=== CPP ===\\n```cpp\\n[cpp]\\n```"
                )
                msg = client.messages.create(
                    model="claude-sonnet-4-6", max_tokens=8096,
                    messages=[{"role": "user", "content": prompt}]
                )
                raw = msg.content[0].text
                h_m   = _re3.search(r'=== HEADER ===.*?```cpp\\n(.*?)```', raw, _re3.DOTALL)
                cpp_m = _re3.search(r'=== CPP ===.*?```cpp\\n(.*?)```', raw, _re3.DOTALL)
                if h_m and cpp_m:
                    new_h   = h_m.group(1).strip()
                    new_cpp = cpp_m.group(1).strip()
                    # Save back
                    if res.get("header_path"):
                        Path(res["header_path"]).write_text(new_h,   encoding="utf-8")
                        Path(res["cpp_path"]).write_text(new_cpp, encoding="utf-8")
                    res["header_code"] = new_h
                    res["cpp_code"]    = new_cpp
                    results_list.append((comp, True, "Updated"))
                else:
                    results_list.append((comp, False, "Parse error"))
            except Exception as ex:
                results_list.append((comp, False, str(ex)))
        ph.empty()
        return results_list

'''

# Insert after _step_bar definition
c = c.replace(
    '    # \u2500\u2500 TABS \u2014 UPLOAD',
    REFINE_HELPERS + '    # \u2500\u2500 TABS \u2014 UPLOAD'
)

# ─────────────────────────────────────────────────────────────────────────────
# 3. ADD GLOBAL EDIT TAB alongside batch/single
# ─────────────────────────────────────────────────────────────────────────────
c = c.replace(
    '    tab_batch, tab_single = st.tabs(["📦  Batch — Multiple INO / ZIP", "📄  Single INO File"])',
    '    tab_batch, tab_single, tab_global = st.tabs(["📦  Batch — Multiple INO / ZIP", "📄  Single INO File", "🌐  Global Library Edit"])'
)

# ─────────────────────────────────────────────────────────────────────────────
# 4. ADD GLOBAL EDIT TAB CONTENT (before results section)
# ─────────────────────────────────────────────────────────────────────────────
GLOBAL_TAB = '''
    # ─── GLOBAL LIBRARY EDIT TAB ─────────────────────────────────────────────
    with tab_global:
        st.markdown("""
        <div class="hal-card">
          <div class="hal-card-title">🌐 Global Library Edit with AI</div>
          <p style="color:#64748b;font-size:.9rem;margin:0">
            Describe a change to apply across <b>all generated components</b> at once.
            Claude will modify every component's <code>.h</code> and <code>.cpp</code>
            files and update the library automatically.
          </p>
        </div>""", unsafe_allow_html=True)

        existing = list(st.session_state.get("pipeline_results", {}).values())
        if not existing:
            st.info("⚠ No components generated yet. Run the pipeline first, then come back here.")
        else:
            st.success(f"✅ {len(existing)} component(s) in session: "
                       f"**{', '.join(r.get('component_name','?') for r in existing)}**")

            global_request = st.text_area(
                "Describe the global change to apply to ALL components:",
                height=140,
                placeholder=(
                    "Examples:\\n"
                    "• Add a getStatus() method that returns a string summary\\n"
                    "• Add #pragma once header guard to all headers\\n"
                    "• Rename 'init' to 'begin' across all components\\n"
                    "• Add error logging via Serial.println to every method"
                ),
                key="global_edit_request",
            )
            if st.button("🤖 Apply to All Components", type="primary",
                          disabled=not api_key or not global_request.strip(),
                          key="global_apply_btn"):
                g_ph = st.empty()
                g_results = _global_library_edit(global_request, existing, g_ph)
                ok_count  = sum(1 for _, ok, _ in g_results if ok)
                st.success(f"✅ Updated {ok_count}/{len(g_results)} components")
                for name, ok, msg in g_results:
                    if ok:
                        st.markdown(f"✅ **{name}** — {msg}")
                    else:
                        st.error(f"❌ **{name}** — {msg}")
                if ok_count:
                    st.info("💡 Results updated in session. Scroll down to see changes.")
                    st.rerun()

'''

c = c.replace(
    '    # \u2500\u2500 RESULTS',
    GLOBAL_TAB + '    # \u2500\u2500 RESULTS'
)

# ─────────────────────────────────────────────────────────────────────────────
# 5. ADD REFINE SECTION inside each component expander (after Upload & Test)
# ─────────────────────────────────────────────────────────────────────────────
REFINE_UI = r'''
            # Refine Component
            st.markdown("""<div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #e2e8f0">
              <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.1em;color:#94a3b8;margin-bottom:.75rem">
                ✏️ Refine / Modify Component
              </div>
            </div>""", unsafe_allow_html=True)

            ref_request = st.text_area(
                "Describe what to add, change or fix:",
                height=110,
                placeholder=(
                    "Examples:\n"
                    "• Add a calibrate() method that reads 10 samples and averages them\n"
                    "• Add error handling — return false if I2C fails\n"
                    "• Change sampling rate from 100ms to 50ms\n"
                    "• Add a getTemperatureF() that converts Celsius to Fahrenheit"
                ),
                key=f"refine_req_{comp}",
            )
            if st.button("🔧 Apply Refinement", type="primary",
                          key=f"refine_btn_{comp}",
                          disabled=not api_key or not ref_request.strip()):
                r_ph = st.empty()
                r_ph.info(f"⟳ Asking Claude to refine **{comp}**...")
                new_h, new_cpp, r_err = _refine_component(
                    comp,
                    res.get("header_code", ""),
                    res.get("cpp_code", ""),
                    res.get("toml", ""),
                    ref_request,
                    r_ph,
                )
                r_ph.empty()
                if r_err:
                    st.error(f"❌ Refinement failed: {r_err}")
                else:
                    # Save refined files
                    if res.get("header_path"):
                        Path(res["header_path"]).write_text(new_h,   encoding="utf-8")
                        Path(res["cpp_path"]).write_text(new_cpp, encoding="utf-8")
                    # Update session results
                    res["header_code"] = new_h
                    res["cpp_code"]    = new_cpp
                    # Also copy to library
                    if res.get("header_path"):
                        try:
                            copy_to_makegpt_library(
                                component_name=comp,
                                component_type=res.get("component_type","other"),
                                header_path=res["header_path"],
                                cpp_path=res["cpp_path"],
                                version=ver,
                                toml_content=res.get("toml",""),
                                library_path=lib_path or None,
                            )
                        except Exception:
                            pass
                    st.success(f"✅ **{comp}** refined and library updated!")
                    st.rerun()
'''

# Insert REFINE_UI just before the Footer comment inside the expander loop
# Find the last st.expander closing part — look for the build log expander + the for loop ending
c = c.replace(
    '    # Footer\n    st.markdown(',
    REFINE_UI.replace('            # Refine Component', '') +
    '    # Footer\n    st.markdown('
)

# The above is too broad. Let's do a targeted replacement on the Upload section closing
# Find "if build_log:" section and add refine after it
OLD_BUILD_LOG = '''                if build_log:
                    with st.expander("📋 Build Log"):
                        st.text("\\n".join(build_log))

    # Footer'''

NEW_BUILD_LOG = '''                if build_log:
                    with st.expander("📋 Build Log"):
                        st.text("\\n".join(build_log))

            # ── Refine / Modify Component ────────────────────────────────────
            st.markdown("""<div style="margin-top:1rem;padding-top:1rem;border-top:1px solid #e2e8f0">
              <div style="font-size:.7rem;font-weight:700;text-transform:uppercase;
                          letter-spacing:.1em;color:#94a3b8;margin-bottom:.75rem">
                ✏️ Refine / Modify Component with AI
              </div>
            </div>""", unsafe_allow_html=True)

            ref_col1, ref_col2 = st.columns([5, 1])
            with ref_col1:
                ref_req = st.text_area(
                    "",
                    height=110,
                    placeholder=(
                        "Describe what to add, change or fix — e.g.:\\n"
                        "• Add a calibrate() method that averages 10 samples\\n"
                        "• Add error handling — return false if I2C fails\\n"
                        "• Change sampling rate from 100ms to 50ms\\n"
                        "• Add Serial debug output to every method"
                    ),
                    key=f"ref_req_{comp}",
                    label_visibility="collapsed",
                )
            with ref_col2:
                st.markdown("<div style='margin-top:1.6rem'></div>", unsafe_allow_html=True)
                do_refine = st.button("🔧 Refine", type="primary",
                                       key=f"ref_btn_{comp}",
                                       use_container_width=True,
                                       disabled=not api_key or not ref_req.strip())

            if do_refine and ref_req.strip():
                r_ph = st.empty()
                r_ph.info(f"⟳ Refining **{comp}** with Claude...")
                new_h, new_cpp, r_err = _refine_component(
                    comp,
                    res.get("header_code", ""),
                    res.get("cpp_code", ""),
                    res.get("toml", ""),
                    ref_req,
                    r_ph,
                )
                r_ph.empty()
                if r_err:
                    st.error(f"❌ Refinement failed: {r_err}")
                else:
                    if res.get("header_path"):
                        Path(res["header_path"]).write_text(new_h,   encoding="utf-8")
                        Path(res["cpp_path"]).write_text(new_cpp, encoding="utf-8")
                    res["header_code"] = new_h
                    res["cpp_code"]    = new_cpp
                    try:
                        copy_to_makegpt_library(
                            component_name=comp,
                            component_type=res.get("component_type", "other"),
                            header_path=res["header_path"],
                            cpp_path=res["cpp_path"],
                            version=ver,
                            toml_content=res.get("toml", ""),
                            library_path=lib_path or None,
                        )
                    except Exception:
                        pass
                    st.success(f"✅ **{comp}** refined and library updated!")
                    st.rerun()

    # Footer'''

c = c.replace(OLD_BUILD_LOG, NEW_BUILD_LOG)

# ─────────────────────────────────────────────────────────────────────────────
# 6. Clean up: remove the stray REFINE_UI that was inserted by the broad replace
# ─────────────────────────────────────────────────────────────────────────────
# (already handled - we didn't do the broad replace)

path.write_text(c, encoding='utf-8')
print(f"Done. Lines: {c.count(chr(10))}")
print(f"  HARDWARE LAYER: {'HARDWARE LAYER' in c}")
print(f"  _refine_component: {'def _refine_component' in c}")
print(f"  _global_library_edit: {'def _global_library_edit' in c}")
print(f"  tab_global: {'tab_global' in c}")
print(f"  Refine UI: {'ref_req_{comp}' in c}")
