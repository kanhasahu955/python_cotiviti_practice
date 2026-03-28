"""Per-user analytics: live refresh, Plotly charts, dashboard styling."""

from __future__ import annotations

import html
from datetime import timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from services.analytics_service import AnalyticsReport, build_report

_ANALYTICS_CSS = """
<style>
.analytics-dash-wrap { animation: analytics-fade-in 0.7s cubic-bezier(0.22, 1, 0.36, 1) both; }
@keyframes analytics-fade-in {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}
.analytics-hero-v2 {
  text-align: center;
  padding: 0.5rem 0 1.25rem;
  margin-bottom: 0.5rem;
}
.analytics-badge-live {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: #22c55e;
  margin-bottom: 0.65rem;
}
.analytics-badge-live span.dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: #22c55e;
  box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.5);
  animation: analytics-live-pulse 2s ease-in-out infinite;
}
@keyframes analytics-live-pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.45); }
  50% { box-shadow: 0 0 0 8px rgba(34, 197, 94, 0); }
}
.analytics-title-v2 {
  font-size: clamp(1.5rem, 3vw, 2rem);
  font-weight: 800;
  letter-spacing: -0.04em;
  margin: 0 0 0.35rem;
  background: linear-gradient(95deg, #f8fafc, #7dd3fc, #a78bfa);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: analytics-title-shimmer 12s ease infinite;
}
@keyframes analytics-title-shimmer {
  0%, 100% { background-position: 0% center; }
  50% { background-position: 100% center; }
}
.analytics-sub-v2 { color: #94a3b8; font-size: 0.95rem; margin: 0; line-height: 1.55; }
.analytics-meta {
  font-size: 0.78rem;
  color: #64748b;
  margin-top: 0.5rem;
}
.metric-card-row { margin-bottom: 0.35rem; }
div[data-testid="stMetric"] {
  background: linear-gradient(165deg, rgba(30, 41, 59, 0.5) 0%, rgba(15, 23, 42, 0.85) 100%) !important;
  border: 1px solid rgba(148, 163, 184, 0.12) !important;
  border-radius: 14px !important;
  padding: 0.65rem 0.5rem !important;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25);
}
.analytics-section-title {
  font-size: 1.05rem;
  font-weight: 750;
  color: #e2e8f0;
  margin: 1.25rem 0 0.5rem;
  letter-spacing: -0.02em;
}
.analytics-section-caption { font-size: 0.8rem; color: #64748b; margin-bottom: 0.65rem; }
@media (prefers-reduced-motion: reduce) {
  .analytics-dash-wrap, .analytics-title-v2, .analytics-badge-live span.dot { animation: none !important; }
}
</style>
"""


def _plot_layout(**kwargs):
    base = dict(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.45)",
        font=dict(family="Inter, system-ui, sans-serif", color="#e2e8f0", size=12),
        margin=dict(l=48, r=24, t=48, b=48),
        hoverlabel=dict(bgcolor="#1e293b", font_size=12),
    )
    base.update(kwargs)
    return base


def _fig_daily_area(r: AnalyticsReport) -> go.Figure:
    if not r.daily_series:
        fig = go.Figure()
        fig.add_annotation(text="No runs yet — code on Practice to see trends", showarrow=False, font=dict(size=14, color="#64748b"))
        fig.update_layout(**_plot_layout(height=280, xaxis=dict(visible=False), yaxis=dict(visible=False)))
        return fig
    df = pd.DataFrame(r.daily_series)
    df["date"] = pd.to_datetime(df["day"])
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["total_runs"],
            name="All runs",
            mode="lines",
            line=dict(width=0),
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.12)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["ok_runs"],
            name="Successful",
            mode="lines",
            line=dict(color="#38bdf8", width=2.5, shape="spline"),
            fill="tonexty",
            fillcolor="rgba(56, 189, 248, 0.22)",
        )
    )
    fig.update_layout(
        **_plot_layout(height=340, title=dict(text="Daily activity (31 days, UTC)", font=dict(size=15))),
        xaxis=dict(showgrid=False, gridcolor="rgba(148,163,184,0.1)"),
        yaxis=dict(showgrid=True, gridcolor="rgba(148,163,184,0.08)", zeroline=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def _fig_hourly(r: AnalyticsReport) -> go.Figure:
    h = r.hourly_last_24h
    labels = [x["label"] for x in h]
    totals = [x["total"] for x in h]
    oks = [x["ok"] for x in h]
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=labels, y=totals, name="All runs", marker_color="rgba(56, 189, 248, 0.35)", marker_line_width=0),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=oks,
            name="Successful",
            mode="lines+markers",
            line=dict(color="#22d3ee", width=2.8, shape="spline"),
            marker=dict(size=6, color="#a5f3fc", line=dict(width=1, color="#0891b2")),
        ),
        secondary_y=True,
    )
    fig.update_layout(
        **_plot_layout(height=340, title=dict(text="Last 24 hours (rolling window, UTC)", font=dict(size=15))),
        xaxis=dict(tickangle=55, showgrid=False, tickfont=dict(size=10)),
        yaxis=dict(showgrid=True, gridcolor="rgba(148,163,184,0.08)", title="Runs", zeroline=False),
        yaxis2=dict(showgrid=False, title="OK", overlaying="y", side="right", zeroline=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        barmode="overlay",
    )
    return fig


def _fig_weekly(r: AnalyticsReport) -> go.Figure:
    ws = r.weekly_series
    if not ws:
        fig = go.Figure()
        fig.update_layout(**_plot_layout(height=260))
        return fig
    fig = go.Figure(
        data=[
            go.Bar(
                x=[w["label"] for w in ws],
                y=[w["ok"] for w in ws],
                name="Successful",
                marker=dict(color="rgba(56, 189, 248, 0.85)", line=dict(width=0)),
            ),
            go.Bar(
                x=[w["label"] for w in ws],
                y=[w["total"] - w["ok"] for w in ws],
                name="Other",
                marker=dict(color="rgba(148, 163, 184, 0.35)", line=dict(width=0)),
            ),
        ]
    )
    fig.update_layout(
        **_plot_layout(height=340, title=dict(text="Eight-week stack (successful vs rest)", font=dict(size=15))),
        barmode="stack",
        xaxis=dict(tickangle=-25, showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(148,163,184,0.08)"),
        legend=dict(orientation="h", y=1.05),
    )
    return fig


def _fig_practice(r: AnalyticsReport) -> go.Figure:
    pb = r.practice_breakdown
    if not pb:
        fig = go.Figure()
        fig.update_layout(**_plot_layout(height=220))
        return fig
    names = [x["name"] for x in pb]
    ok = [x["ok"] for x in pb]
    tot = [x["total"] for x in pb]
    fig = go.Figure(
        go.Bar(
            y=names,
            x=ok,
            orientation="h",
            name="OK",
            marker=dict(color="rgba(34, 211, 238, 0.75)", line=dict(width=0)),
        )
    )
    fig.add_trace(
        go.Bar(
            y=names,
            x=[t - o for t, o in zip(tot, ok)],
            orientation="h",
            name="Not OK",
            marker=dict(color="rgba(148, 163, 184, 0.35)", line=dict(width=0)),
        )
    )
    fig.update_layout(
        **_plot_layout(height=max(220, 60 + len(names) * 36), title=dict(text="Practice track (30 days)", font=dict(size=15))),
        barmode="stack",
        xaxis=dict(showgrid=True, gridcolor="rgba(148,163,184,0.08)"),
        yaxis=dict(showgrid=False),
        legend=dict(orientation="h", y=1.05),
    )
    return fig


def _fig_status_pie(r: AnalyticsReport) -> go.Figure:
    sd = r.status_breakdown_30d
    if not sd:
        fig = go.Figure()
        fig.add_annotation(text="No status data (30d)", showarrow=False, font=dict(color="#64748b"))
        fig.update_layout(**_plot_layout(height=300))
        return fig
    labels = list(sd.keys())
    values = list(sd.values())
    colors = ["#22c55e" if k == "success" else "#f59e0b" if k == "timeout" else "#ef4444" if k == "error" else "#94a3b8" for k in labels]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.62,
                marker=dict(colors=colors, line=dict(color="rgba(15,23,42,0.9)", width=2)),
                textinfo="percent+label",
                textposition="outside",
            )
        ]
    )
    fig.update_layout(
        **_plot_layout(height=360, title=dict(text="Run outcomes (30 days)", font=dict(size=15))),
        showlegend=True,
        legend=dict(orientation="h", y=-0.1),
    )
    return fig


def _fig_code_kind(r: AnalyticsReport) -> go.Figure:
    ck = r.code_kind_breakdown_30d
    if not ck:
        fig = go.Figure()
        fig.update_layout(**_plot_layout(height=240))
        return fig
    fig = go.Figure(
        go.Bar(
            x=[x["kind"] for x in ck],
            y=[x["ok"] for x in ck],
            name="OK",
            marker=dict(color="rgba(167, 139, 250, 0.8)", line=dict(width=0)),
        )
    )
    fig.add_trace(
        go.Bar(
            x=[x["kind"] for x in ck],
            y=[x["total"] - x["ok"] for x in ck],
            name="Rest",
            marker=dict(color="rgba(148, 163, 184, 0.35)", line=dict(width=0)),
        )
    )
    fig.update_layout(
        **_plot_layout(height=300, title=dict(text="Code kind (30 days)", font=dict(size=15))),
        barmode="stack",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(148,163,184,0.08)"),
        legend=dict(orientation="h", y=1.05),
    )
    return fig


def _fig_gauges(r: AnalyticsReport) -> go.Figure:
    fig = make_subplots(
        rows=1,
        cols=2,
        specs=[[{"type": "indicator"}, {"type": "indicator"}]],
        horizontal_spacing=0.15,
    )
    fig.add_trace(
        go.Indicator(
            mode="gauge+number",
            value=round(r.success_rate_7d * 100, 1),
            title={"text": "7-day success rate", "font": {"size": 14, "color": "#94a3b8"}},
            number={"suffix": "%", "font": {"size": 36, "color": "#e2e8f0"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#475569"},
                "bar": {"color": "#38bdf8"},
                "bgcolor": "rgba(15,23,42,0.6)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 40], "color": "rgba(239, 68, 68, 0.15)"},
                    {"range": [40, 70], "color": "rgba(245, 158, 11, 0.12)"},
                    {"range": [70, 100], "color": "rgba(34, 197, 94, 0.12)"},
                ],
                "threshold": {"line": {"color": "#f8fafc", "width": 2}, "thickness": 0.8, "value": 85},
            },
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Indicator(
            mode="gauge+number",
            value=round(r.success_rate_30d * 100, 1),
            title={"text": "30-day success rate", "font": {"size": 14, "color": "#94a3b8"}},
            number={"suffix": "%", "font": {"size": 36, "color": "#e2e8f0"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#475569"},
                "bar": {"color": "#a78bfa"},
                "bgcolor": "rgba(15,23,42,0.6)",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 40], "color": "rgba(239, 68, 68, 0.15)"},
                    {"range": [40, 70], "color": "rgba(245, 158, 11, 0.12)"},
                    {"range": [70, 100], "color": "rgba(34, 197, 94, 0.12)"},
                ],
                "threshold": {"line": {"color": "#f8fafc", "width": 2}, "thickness": 0.8, "value": 85},
            },
        ),
        row=1,
        col=2,
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0"),
        height=320,
        margin=dict(l=30, r=30, t=40, b=30),
    )
    return fig


def _render_dashboard_body(user_id: int, display_name: str) -> None:
    try:
        r = build_report(user_id)
    except Exception as e:
        st.error(f"Could not load analytics: {e}")
        return

    safe_name = html.escape(display_name)
    st.markdown(
        f"""
        <div class="analytics-dash-wrap">
        <div class="analytics-hero-v2">
          <div class="analytics-badge-live"><span class="dot"></span> Live data</div>
          <h2 class="analytics-title-v2">Your analytics</h2>
          <p class="analytics-sub-v2">Everything below is computed from <strong>your</strong> runs — refreshed every ~45s while this page is open.</p>
          <p class="analytics-meta">Signed in as <strong>{safe_name}</strong> · UTC clock · last activity: {r.last_run_at.strftime("%Y-%m-%d %H:%M") if r.last_run_at else "—"}</p>
        </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("OK today", r.today.successful_runs, delta=None)
    with c2:
        st.metric("OK (7d)", r.last_7_days.successful_runs)
    with c3:
        st.metric("OK (30d)", r.last_30_days.successful_runs)
    with c4:
        g = r.growth_vs_prior_week_pct
        st.metric("Week vs week", f"{g:+.0f}%" if g is not None else "—")
    with c5:
        st.metric("Avg ms (7d)", f"{r.avg_execution_ms_7d:.0f}")

    st.caption(
        f"Snapshot UTC: **{r.generated_at_utc.strftime('%Y-%m-%d %H:%M:%S')}** · "
        "**Successful** = exit code 0 and clean completion."
    )

    r1, r2 = st.columns(2)
    with r1:
        st.plotly_chart(_fig_daily_area(r), use_container_width=True)
    with r2:
        st.plotly_chart(_fig_hourly(r), use_container_width=True)

    r3, r4 = st.columns(2)
    with r3:
        st.plotly_chart(_fig_weekly(r), use_container_width=True)
    with r4:
        st.plotly_chart(_fig_gauges(r), use_container_width=True)

    r5, r6 = st.columns(2)
    with r5:
        st.plotly_chart(_fig_practice(r), use_container_width=True)
    with r6:
        st.plotly_chart(_fig_status_pie(r), use_container_width=True)

    st.plotly_chart(_fig_code_kind(r), use_container_width=True)

    st.markdown("#### Distinct exercises (≥1 success)")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.metric("Today", r.today.distinct_exercises_ok)
    with d2:
        st.metric("7 days", r.last_7_days.distinct_exercises_ok)
    with d3:
        st.metric("30 days", r.last_30_days.distinct_exercises_ok)

    st.markdown("#### Heuristic intensity (recent OK runs)")
    st.caption("1–10 surface score — trend only, not Big-O.")
    h1, h2, h3 = st.columns(3)
    with h1:
        st.metric("Avg (≤25 OK)", f"{r.complexity_recent_avg:.2f}" if r.complexity_recent_avg else "—")
    with h2:
        st.metric("Latest OK run", str(r.complexity_last_run) if r.complexity_last_run is not None else "—")
    with h3:
        st.metric("Avg ms (30d)", f"{r.avg_execution_ms_30d:.0f}")

    with st.expander("How metrics are computed", expanded=False):
        st.markdown(
            """
            - **Live data**: this page uses `st.fragment` with a ~45s refresh to re-query your execution history.
            - **Success** requires `return_code == 0` and status **success** (timeouts/errors are tracked separately).
            - **24h chart**: rolling window ending at refresh time (UTC).
            - **Weekly bars**: eight non-overlapping 7-day buckets back from now.
            """
        )


def render_analytics_tab(user_id: int, display_name: str) -> None:
    st.markdown(_ANALYTICS_CSS, unsafe_allow_html=True)

    frag = getattr(st, "fragment", None)
    if frag is None:
        _render_dashboard_body(user_id, display_name)
        return

    try:
        decorator = frag(run_every=timedelta(seconds=45))
    except TypeError:
        decorator = frag

    @decorator
    def _analytics_fragment() -> None:
        _render_dashboard_body(user_id, display_name)

    _analytics_fragment()
