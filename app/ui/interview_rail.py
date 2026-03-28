"""Right-hand panel: target company + interview month/year → suggested workspace folder name."""

from __future__ import annotations

import io
import zipfile
from datetime import datetime
from pathlib import Path

import streamlit as st

from repositories.workspace_repository import WorkspaceRepository
from services.workspace_export_service import (
    build_zip_for_subtree,
    find_folder_matching_suggestion,
    write_subtree_to_directory,
)
from ui.jobs_panel import render_latest_jobs_panel

# Full pool (alphabetical maintenance). "Other" is appended by _build_company_options.
_COMPANY_POOL = [
    "Accenture",
    "Adobe",
    "Airbnb",
    "Amazon",
    "Apple",
    "Atlassian",
    "Birlasoft",
    "Capgemini",
    "Cisco",
    "Cognizant",
    "Coinbase",
    "Cotiviti",
    "CRED",
    "Databricks",
    "Deloitte",
    "EPAM",
    "EY",
    "Flipkart",
    "Freshworks",
    "Genpact",
    "Globant",
    "Google",
    "HCL",
    "Hexaware",
    "IBM",
    "Infosys",
    "Intuit",
    "KPMG",
    "LinkedIn",
    "LTIMindtree",
    "Meesho",
    "Meta",
    "Microsoft",
    "Mphasis",
    "Nagarro",
    "Netflix",
    "Nvidia",
    "Ola",
    "Oracle",
    "PayPal",
    "Paytm",
    "Persistent",
    "PhonePe",
    "Publicis Sapient",
    "PwC",
    "Razorpay",
    "Salesforce",
    "SAP",
    "ServiceNow",
    "Snowflake",
    "Stripe",
    "Swiggy",
    "TCS",
    "Tech Mahindra",
    "Thoughtworks",
    "Uber",
    "Udaan",
    "VMware",
    "Walmart Global Tech",
    "Wipro",
    "Xebia",
    "Zensar",
    "Zoho",
    "Zomato",
]

# Fixed order: "trending" block for Python/backend hiring (India boards + global tech).
# Shown first in the dropdown; remaining pool names follow A–Z. Not live data.
_TRENDING_PRIORITY = [
    "Cotiviti",
    "Xebia",
    "Capgemini",
    "TCS",
    "Infosys",
    "Wipro",
    "Accenture",
    "Amazon",
    "Microsoft",
    "Google",
    "Cognizant",
    "HCL",
    "Meta",
    "LTIMindtree",
    "Tech Mahindra",
    "Walmart Global Tech",
    "Flipkart",
    "Nagarro",
    "Thoughtworks",
]


def _build_company_options() -> tuple[list[str], frozenset[str]]:
    pool = set(_COMPANY_POOL)
    trending: list[str] = []
    for name in _TRENDING_PRIORITY:
        if name in pool:
            trending.append(name)
    rest = sorted(pool - set(trending))
    options = trending + rest + ["Other"]
    return options, frozenset(trending)


PRODUCT_COMPANIES, TRENDING_COMPANY_SET = _build_company_options()


def _company_select_label(name: str) -> str:
    if name == "Other":
        return "— Other —"
    if name in TRENDING_COMPANY_SET:
        return f"★ Trending · {name}"
    return name


def _render_export_panel(*, user_id: int, practice_set_id: int | None, suggestion: str) -> None:
    st.markdown("**Save this folder to your machine**")
    st.caption(
        "Browsers cannot pick a write folder like a desktop app. "
        "**Download ZIP** opens your system save dialog (choose any folder). "
        "**Server path** only works when Streamlit runs on your computer — paste the parent directory where the interview folder should be created."
    )
    if practice_set_id is None:
        st.warning("Select a practice set in the sidebar first.")
        return

    nodes = WorkspaceRepository.list_by_practice_set(practice_set_id, user_id)
    root = find_folder_matching_suggestion(nodes, suggestion)
    if root is None:
        st.info(
            f"No workspace folder named **`{suggestion}`** yet. "
            "Open **➕ New folder** in the sidebar, create it, add files — then export again."
        )
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(
                f"{suggestion}/README.txt",
                "Create this folder in the app sidebar first, then use Export again to include your files.\n",
            )
        st.download_button(
            label="Download empty folder stub (ZIP)",
            data=buf.getvalue(),
            file_name=f"{suggestion}_stub.zip",
            mime="application/zip",
            use_container_width=True,
            key="iv_dl_stub_zip",
        )
        return

    zip_bytes = build_zip_for_subtree(nodes, root, archive_root_name=suggestion)
    st.download_button(
        label="Download folder as ZIP (choose save location)",
        data=zip_bytes,
        file_name=f"{suggestion}.zip",
        mime="application/zip",
        use_container_width=True,
        key="iv_dl_workspace_zip",
    )

    st.divider()
    parent = st.text_input(
        "Parent directory on the server (absolute path)",
        key="iv_export_parent_dir",
        placeholder="/Users/you/Documents/interviews",
        help="Folder must already exist. The app creates `{name}` inside it with the same files as in the workspace.",
    )
    if st.button("Write folder to this path on server", use_container_width=True, key="iv_write_disk"):
        raw = (parent or "").strip()
        if not raw:
            st.error("Enter a parent directory path.")
        else:
            try:
                p = Path(raw)
                out = write_subtree_to_directory(nodes, root, p)
                st.success(f"Wrote **`{out}`**")
            except Exception as e:
                st.error(str(e))


def render_interview_rail(user_id: int, practice_set_id: int | None) -> None:
    h1, h2 = st.columns([0.9, 0.1])
    with h1:
        st.markdown("### Interview targets")
    with h2:
        st.markdown('<div style="height:1.5rem"></div>', unsafe_allow_html=True)
        if st.button("◀", key="iv_rail_collapse_btn", help="Collapse panel — editor uses full width (like the sidebar)"):
            st.session_state.iv_rail_collapsed = True
            st.rerun()

    st.caption(
        "Pick a company and month — folder name becomes `Company_YYYY_MM_interview`. "
        "**★ Trending** = fixed priority list for Python/backend roles (then A–Z). "
        "Curated, not a live Naukri/Glassdoor feed."
    )

    now = datetime.utcnow()
    c = st.selectbox(
        "Company",
        PRODUCT_COMPANIES,
        format_func=_company_select_label,
        key="iv_company",
    )
    y1, y2 = st.columns(2)
    with y1:
        y = st.number_input("Year", min_value=2000, max_value=now.year + 1, value=now.year, step=1, key="iv_year")
    with y2:
        m = st.selectbox(
            "Month",
            list(range(1, 13)),
            index=now.month - 1,
            format_func=lambda x: f"{x:02d}",
            key="iv_month",
        )

    sug = f"{str(c).replace(' ', '_')}_{int(y)}_{int(m):02d}_interview"
    st.session_state.interview_folder_suggestion = sug

    st.markdown("**Suggested workspace folder**")
    st.code(sug, language=None)
    if st.button("Use this name for the next new folder", use_container_width=True, key="copy_iv_sug"):
        st.session_state.folder_name_prefill = sug
        st.session_state._iv_export_panel_open = True
        st.rerun()

    if st.session_state.get("_iv_export_panel_open"):
        st.markdown("---")
        _render_export_panel(user_id=user_id, practice_set_id=practice_set_id, suggestion=sug)
        if st.button("Close save panel", use_container_width=True, key="iv_close_export_panel"):
            st.session_state._iv_export_panel_open = False
            st.rerun()
        st.caption("Sidebar: **➕ New folder** still has the name prefilled when you open it.")
        st.markdown("---")

    render_latest_jobs_panel(c)
