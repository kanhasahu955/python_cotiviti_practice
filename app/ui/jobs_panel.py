"""Latest jobs: portal deep links + optional JSearch (RapidAPI) aggregated listings."""

from __future__ import annotations

import html

import streamlit as st

from config.settings import settings
from services.job_portal_links import portal_urls, search_keywords
from services.jsearch_client import fetch_jsearch_jobs

_ROLE_OPTIONS = ["Python backend", "AI / ML", "Python fullstack"]


def _map_role(ui: str) -> str:
    if ui == "AI / ML":
        return "AI / ML"
    if ui == "Python fullstack":
        return "Python fullstack"
    return "Python backend"


def _link_out(label: str, url: str, *, key: str | None = None, primary: bool = False) -> None:
    """Open in new tab. Uses HTML links — older Streamlit `link_button` has no `key` param."""
    su, sl = html.escape(url, quote=True), html.escape(label)
    # quote=True escapes & in URLs for attribute safety
    style = "display:inline-block;padding:0.45rem 0.85rem;border-radius:10px;text-decoration:none;font-weight:600;"
    if primary:
        style += "background:linear-gradient(135deg,#0ea5e9,#38bdf8);color:#0f172a;"
    else:
        style += "background:rgba(30,41,59,0.9);color:#e2e8f0;border:1px solid rgba(148,163,184,0.25);"
    st.markdown(
        f'<p style="margin:0.35rem 0;"><a href="{su}" target="_blank" rel="noopener noreferrer" style="{style}">{sl}</a></p>',
        unsafe_allow_html=True,
    )


def _effective_company(company: str) -> str:
    if company != "Other":
        return company.strip()
    return (st.session_state.get("jobs_company_other") or "").strip()


def render_latest_jobs_panel(company: str) -> None:
    if "jobs_api_results" not in st.session_state:
        st.session_state.jobs_api_results = []
    if "jobs_api_error" not in st.session_state:
        st.session_state.jobs_api_error = None

    st.markdown("---")
    st.markdown(
        """
        <div class="jobs-header">
          <span class="live-pulse" title="Opens live job search pages in your browser"></span>
          <span class="jobs-title">Latest jobs</span>
          <span class="jobs-sub">Python · AI · fullstack</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "We **cannot** scrape Naukri/Glassdoor/LinkedIn/Indeed inside the app (ToS). "
        "Use **Open** buttons to run the same searches on each portal. "
        "Optional **JSearch** (RapidAPI) shows aggregated listings if you set `RAPIDAPI_KEY` in `.env`."
    )

    with st.expander("Browse hiring — portals & optional API list", expanded=True):
        if company == "Other":
            st.text_input(
                "Company name for search (optional)",
                key="jobs_company_other",
                placeholder="e.g. Acme Corp",
            )

        eff_company = _effective_company(company)
        role_ui = st.selectbox("Role focus", _ROLE_OPTIONS, key="jobs_role_focus")
        role_track = _map_role(role_ui)

        urls = portal_urls(eff_company or "", role_track)

        st.markdown("##### Open official job search (new tab)")
        cols = st.columns(2)
        portal_items = list(urls.items())
        for i, (label, url) in enumerate(portal_items):
            with cols[i % 2]:
                _link_out(f"↗ {label}", url, key=f"jp_{i}")

        st.markdown("##### Aggregated listings (optional)")
        if not settings.rapidapi_key:
            st.info(
                "Add **`RAPIDAPI_KEY`** to `.env` and subscribe to **JSearch** on RapidAPI "
                "(free tier) to load job cards here. "
                "Host: `JSEARCH_RAPIDAPI_HOST=jsearch.p.rapidapi.com` (default)."
            )
        else:
            q = search_keywords(eff_company or "", role_track)
            st.caption(f"API query: `{q}`")
            if st.button("Load aggregated jobs (JSearch)", key="jobs_fetch_api"):
                jobs, err = fetch_jsearch_jobs(
                    query=q,
                    api_key=settings.rapidapi_key,
                    api_host=settings.jsearch_rapidapi_host,
                )
                st.session_state.jobs_api_results = jobs
                st.session_state.jobs_api_error = err
                st.rerun()

            err = st.session_state.get("jobs_api_error")
            jobs = st.session_state.get("jobs_api_results") or []
            if err:
                st.warning(err)
            if jobs:
                labels = []
                for j in jobs:
                    title = j.get("job_title") or "Untitled"
                    emp = j.get("employer_name") or ""
                    labels.append(f"{title} @ {emp}" if emp else title)

                pick = st.selectbox(
                    "Select a job for details",
                    range(len(labels)),
                    format_func=lambda i: labels[i],
                    key="jobs_row_select",
                )
                job = jobs[pick]

                title = html.escape(str(job.get("job_title") or "—"))
                emp = html.escape(str(job.get("employer_name") or "—"))
                city = html.escape(str(job.get("job_city") or job.get("job_country") or "—"))
                jtype = html.escape(str(job.get("job_employment_type") or "—"))
                apply_link = job.get("job_apply_link") or job.get("job_google_link") or ""

                st.markdown(f"### {title}")
                st.markdown(f"**Employer:** {emp}  \n**Location:** {city}  \n**Type:** {jtype}")

                desc = job.get("job_description") or ""
                if desc:
                    # truncate very long HTML from API
                    safe = html.escape(str(desc)[:12000])
                    st.markdown("**Description**")
                    st.markdown(f'<div class="job-desc-box"><pre class="job-desc-pre">{safe}</pre></div>', unsafe_allow_html=True)

                if apply_link:
                    _link_out("Apply / view posting", str(apply_link), key="job_apply_detail", primary=True)
