"""DSA lab: DB seeds, extended JSON catalog, Codeforces API, custom problems."""

from __future__ import annotations

import time
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

from config.settings import settings
from repositories.practice_set_repository import PracticeSetRepository
from repositories.problem_repository import ProblemRepository
from services.codeforces_api import sample_problems_for_practice
from services.dsa_catalog_loader import fetch_catalog_from_url, get_extended_catalog
from ui.interview_rail import render_interview_rail


def _render_dsa_timer_controls() -> None:
    st.markdown("#### Timer")
    if "dsa_timer_start" not in st.session_state:
        st.session_state.dsa_timer_start = None
    _timer_html(st.session_state.dsa_timer_start)
    t1, t2 = st.columns(2)
    with t1:
        if st.button("Start / reset timer", use_container_width=True, key="dsa_t_start"):
            st.session_state.dsa_timer_start = time.time()
            st.rerun()
    with t2:
        if st.button("Stop timer", use_container_width=True, key="dsa_t_stop"):
            st.session_state.dsa_timer_start = None
            st.rerun()


def _timer_html(started_at: float | None) -> None:
    if started_at is None:
        st.caption("Start a timer when you load a problem — useful for mock interviews.")
        return
    components.html(
        f"""
        <div style="font-family:system-ui,Segoe UI,sans-serif;color:#7dd3fc;font-size:1.35rem;font-weight:700;padding:4px 0;">
          <span id="autoforge_timer">0:00</span>
          <span style="color:#94a3b8;font-size:0.85rem;font-weight:500;margin-left:10px;">elapsed</span>
        </div>
        <script>
          const start = {int(started_at * 1000)};
          const el = document.getElementById('autoforge_timer');
          function tick() {{
            const s = Math.floor((Date.now() - start) / 1000);
            const m = Math.floor(s / 60);
            const r = s % 60;
            el.textContent = m + ':' + (r < 10 ? '0' : '') + r;
          }}
          tick();
          setInterval(tick, 500);
        </script>
        """,
        height=56,
    )


def _load_into_practice(
    *,
    title: str,
    starter: str,
    sample_out: str | None,
    user_id: int,
) -> None:
    st.session_state.workspace_code = starter
    st.session_state.form_title = title
    st.session_state.language = "python"
    st.session_state.editor_rev = st.session_state.get("editor_rev", 0) + 1
    st.session_state.selected_file_id = None
    st.session_state._explorer_sel_key = None
    st.session_state.expected_sample_output = (sample_out or "").strip() or None
    st.session_state.output_narrative = ""
    # Sidebar selectbox owns key practice_set_idx_* — set only before sidebar runs (see main.py).
    st.session_state._pending_dsa_practice_set = True
    st.session_state.nav_page = "practice"
    st.session_state.dsa_timer_start = time.time()
    st.rerun()


def _render_problem_detail(p: Any, *, from_dict: bool) -> None:
    if from_dict:
        title = p.get("title") or "Problem"
        st.subheader(title)
        st.caption(" · ".join(p.get("tags") or []) or "")
        st.markdown(p.get("description") or "")
        if p.get("url"):
            st.markdown(f"[Open original / statement ↗]({p['url']})")
        si, so = p.get("sample_input"), p.get("sample_output")
        if si:
            st.markdown("**Sample input**")
            st.code(si, language="text")
        if so:
            st.markdown("**Expected output (stdout)**")
            st.code(str(so), language="text")
        st.markdown("**Starter**")
        st.code(p.get("starter_code") or "", language="python")
    else:
        st.subheader(p.title)
        st.markdown(p.description)
        if p.sample_input:
            st.markdown("**Sample input**")
            st.code(p.sample_input, language="text")
        if p.sample_output:
            st.markdown("**Expected output (stdout)**")
            st.code(p.sample_output, language="text")
        st.markdown("**Starter**")
        st.code(p.starter_code, language="python")


def render_dsa_tab(user_id: int) -> None:
    st.markdown("### DSA lab")
    st.caption(
        "Practice from **database seeds**, bundled + optional **JSON catalog**, or **Codeforces** (free public API). "
        "Load a question → title becomes the exercise name → solve on **Practice** with Run."
    )

    ps = PracticeSetRepository.get_by_slug("dsa")
    if ps is None:
        st.warning("DSA practice set missing — run DB seed.")
        return

    iv_collapsed = st.session_state.get("iv_rail_collapsed", False)
    if iv_collapsed:
        left = st.container()
        with left:
            _, reopen = st.columns([2.5, 1])
            with reopen:
                if st.button(
                    "Interview & jobs ▸",
                    key="iv_rail_expand_dsa",
                    use_container_width=True,
                    help="Show Interview targets and Latest jobs",
                ):
                    st.session_state.iv_rail_collapsed = False
                    st.rerun()
            with st.expander("Timer", expanded=False):
                _render_dsa_timer_controls()
    else:
        left, right = st.columns([1.65, 1])

        with right:
            render_interview_rail(user_id, ps.id)
            st.divider()
            _render_dsa_timer_controls()

    with left:
        tab_db, tab_json, tab_cf = st.tabs(["Database (seed + yours)", "Extended catalog (JSON)", "Codeforces (API)"])

        with tab_db:
            problems = ProblemRepository.list_for_user_and_track(ps.id, user_id)
            if not problems:
                st.info("No DB problems yet — use **Extended catalog** or add your own below.")
            else:
                labels = [f"{p.title} · {p.difficulty}" + (" · yours" if p.user_id else "") for p in problems]
                idx = st.selectbox("Choose a problem", range(len(problems)), format_func=lambda i: labels[i], key="dsa_pick_db")
                p = problems[idx]
                _render_problem_detail(p, from_dict=False)
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Load into editor + go to Practice", type="primary", key=f"dsa_load_db_{p.id}"):
                        _load_into_practice(
                            title=p.title,
                            starter=p.starter_code,
                            sample_out=p.sample_output,
                            user_id=user_id,
                        )
                with b2:
                    if st.button("Only set expected output check", key=f"dsa_exp_db_{p.id}"):
                        st.session_state.expected_sample_output = (p.sample_output or "").strip() or None
                        st.success("Expected stdout registered for next Run.")

        with tab_json:
            st.caption(
                "Loads `app/data/dsa_catalog.json` plus optional `DSA_CATALOG_URL` "
                '(JSON array or {"problems": [...]}). Env: '
                f"`{settings.dsa_catalog_url or '(not set)'}`"
            )
            if st.button("Refresh catalog from env / disk", key="dsa_refresh_json"):
                st.session_state.dsa_json_cache = get_extended_catalog()
                st.rerun()
            if "dsa_json_cache" not in st.session_state:
                st.session_state.dsa_json_cache = get_extended_catalog()
            cat: list[dict[str, Any]] = st.session_state.dsa_json_cache or []
            url_in = st.text_input("Fetch catalog from HTTPS URL (optional)", value=settings.dsa_catalog_url or "", key="dsa_json_url_input")
            if st.button("Fetch remote JSON now", key="dsa_fetch_remote_json"):
                rows, err = fetch_catalog_from_url(url_in.strip())
                if err:
                    st.error(err)
                else:
                    st.session_state.dsa_json_cache = rows
                    st.success(f"Loaded {len(rows)} problem(s).")
                    st.rerun()
            if not cat:
                st.warning("Empty catalog — check `dsa_catalog.json` or remote URL.")
            else:
                labels_j = [f"{x.get('title')} · {x.get('difficulty', '?')}" for x in cat]
                jidx = st.selectbox("Choose problem", range(len(cat)), format_func=lambda i: labels_j[i], key="dsa_pick_json")
                jd = cat[jidx]
                _render_problem_detail(jd, from_dict=True)
                if st.button("Load into editor + go to Practice", type="primary", key="dsa_load_json"):
                    _load_into_practice(
                        title=str(jd.get("title") or "Problem"),
                        starter=str(jd.get("starter_code") or ""),
                        sample_out=str(jd.get("sample_output") or "") or None,
                        user_id=user_id,
                    )

        with tab_cf:
            st.markdown(
                "Uses the **public** [Codeforces API](https://codeforces.com/api/docs) (no key). "
                "First fetch may take a few seconds."
            )
            mn, mx = st.slider("Rating range", 800, 2400, (900, 1600), key="cf_rating_range")
            lim = st.number_input("Max problems", min_value=10, max_value=200, value=60, step=10, key="cf_limit")
            tag_filter = st.text_input("Optional tag filter (exact CF tag, e.g. `dp` or `greedy`)", value="", key="cf_tag")
            tags = [t.strip().lower() for t in tag_filter.split(",") if t.strip()]

            if st.button("Fetch problemset sample", type="primary", key="cf_fetch"):
                with st.spinner("Calling Codeforces API…"):
                    rows = sample_problems_for_practice(
                        min_rating=int(mn),
                        max_rating=int(mx),
                        limit=int(lim),
                        tags=tags if tags else None,
                    )
                st.session_state.cf_problems = rows
                st.session_state.cf_fetch_err = None if rows else "No rows — widen rating range or remove tag filter."
                st.rerun()

            err = st.session_state.get("cf_fetch_err")
            rows = st.session_state.get("cf_problems") or []
            if err and not rows:
                st.warning(err)
            if rows:
                labs = [f"{r.get('title')} · {r.get('difficulty')}" for r in rows]
                cidx = st.selectbox("Pick a problem", range(len(rows)), format_func=lambda i: labs[i], key="dsa_pick_cf")
                cp = rows[cidx]
                _render_problem_detail(cp, from_dict=True)
                if st.button("Load starter + go to Practice", type="primary", key="dsa_load_cf"):
                    _load_into_practice(
                        title=str(cp.get("title") or "CF"),
                        starter=str(cp.get("starter_code") or ""),
                        sample_out=None,
                        user_id=user_id,
                    )

        st.divider()
        st.markdown("#### Add a custom problem (LeetCode-style)")
        st.caption("Describe **input** and **expected stdout**; your solution should `print()` that result.")
        with st.form("add_user_problem"):
            ut = st.text_input("Title", placeholder="Merge K sorted lists")
            ud = st.text_area("Description", height=100, placeholder="Problem statement…")
            ui = st.text_area("Sample input (stdin)", height=70, placeholder="1 2 3\\n4 5 6")
            uo = st.text_area("Expected output (stdout)", height=70, placeholder="0")
            ust = st.text_area(
                "Starter code",
                height=140,
                value='def solve() -> None:\n    pass\n\n\nif __name__ == "__main__":\n    solve()\n',
            )
            diff = st.selectbox("Difficulty", ["easy", "medium", "hard"])
            sub = st.form_submit_button("Save problem")
            if sub:
                if not ut.strip():
                    st.error("Title required.")
                else:
                    ProblemRepository.create_user_problem(
                        practice_set_id=ps.id,
                        user_id=user_id,
                        title=ut.strip(),
                        description=ud.strip() or "(no description)",
                        starter_code=ust,
                        sample_input=ui.strip() or None,
                        sample_output=uo.strip() or None,
                        difficulty=diff,
                    )
                    st.success("Saved — open **Database** tab to load it.")
                    st.rerun()
