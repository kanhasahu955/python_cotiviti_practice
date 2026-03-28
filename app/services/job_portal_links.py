"""Deep links to public job search pages (keywords + company). No scraping — opens the portal in a new tab."""

from __future__ import annotations

from urllib.parse import quote_plus


def search_keywords(company: str, role_track: str) -> str:
    c = (company or "").strip()
    if c == "Other":
        c = ""
    if role_track == "AI / ML":
        base = "python machine learning engineer artificial intelligence"
    elif role_track == "Python fullstack":
        base = "python full stack developer django react"
    else:
        # Python backend (default)
        base = "python developer backend"
    if c:
        return f"{base} {c}".strip()
    return base


def portal_urls(company: str, role_track: str) -> dict[str, str]:
    """
    Build search URLs. Sites change URLs occasionally — these are best-effort search entry points.
    """
    kw = search_keywords(company, role_track)
    q = quote_plus(kw)

    return {
        "Naukri (India)": f"https://www.naukri.com/python-jobs?k={q}",
        "Glassdoor": f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={q}",
        "LinkedIn Jobs": f"https://www.linkedin.com/jobs/search/?keywords={q}&origin=JOB_SEARCH_PAGE_SEARCH_BUTTON",
        "Indeed (India)": f"https://in.indeed.com/jobs?q={q}&l=India",
        "Indeed (global)": f"https://www.indeed.com/jobs?q={q}",
    }
