"""Aggregate run history per user for the Analytics page (UTC dates)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

from models.execution_log import ExecutionLog
from repositories.execution_repository import ExecutionRepository
from repositories.practice_set_repository import PracticeSetRepository
from utils.code_complexity_hint import batch_avg_complexity, heuristic_complexity_score


def _is_success(log: ExecutionLog) -> bool:
    return log.return_code == 0 and (log.status or "").lower() == "success"


def _day_utc(dt: datetime) -> date:
    if dt.tzinfo is not None:
        return dt.astimezone(tz=None).date()
    return dt.date()


@dataclass
class PeriodStats:
    total_runs: int = 0
    successful_runs: int = 0
    distinct_exercises_ok: int = 0
    """Distinct titles with at least one successful run in window."""


@dataclass
class AnalyticsReport:
    generated_at_utc: datetime
    today: PeriodStats
    last_7_days: PeriodStats
    last_30_days: PeriodStats
    growth_vs_prior_week_pct: float | None
    complexity_recent_avg: float
    complexity_last_run: int | None
    daily_series: list[dict[str, Any]] = field(default_factory=list)
    practice_breakdown: list[dict[str, Any]] = field(default_factory=list)
    hourly_last_24h: list[dict[str, Any]] = field(default_factory=list)
    """24 hourly slots (rolling window ending now): {slot, label, total, ok}."""
    weekly_series: list[dict[str, Any]] = field(default_factory=list)
    """Eight 7-day buckets ending at `generated_at_utc`: {label, ok, total}."""
    status_breakdown_30d: dict[str, int] = field(default_factory=dict)
    avg_execution_ms_7d: float = 0.0
    avg_execution_ms_30d: float = 0.0
    success_rate_7d: float = 0.0
    success_rate_30d: float = 0.0
    code_kind_breakdown_30d: list[dict[str, Any]] = field(default_factory=list)
    last_run_at: datetime | None = None


def _period_stats(logs: list[ExecutionLog], start: datetime, end: datetime) -> PeriodStats:
    ps = PeriodStats()
    titles_ok: set[str] = set()
    for log in logs:
        t = log.created_at
        if t < start or t >= end:
            continue
        ps.total_runs += 1
        if _is_success(log):
            ps.successful_runs += 1
            title = (log.title or "").strip() or "Untitled"
            titles_ok.add(title)
    ps.distinct_exercises_ok = len(titles_ok)
    return ps


def build_report(user_id: int, *, lookback_days: int = 62) -> AnalyticsReport:
    """
    Pull logs since lookback_days ago (UTC) and compute windows.
    lookback_default covers 30d chart + prior week comparison.
    """
    now = datetime.utcnow()
    since = now - timedelta(days=lookback_days)
    logs = ExecutionRepository.list_for_user_since(user_id, since)

    day_start = datetime(now.year, now.month, now.day)
    today = _period_stats(logs, day_start, day_start + timedelta(days=1))
    w7 = _period_stats(logs, now - timedelta(days=7), now)
    w30 = _period_stats(logs, now - timedelta(days=30), now)

    last7_ok = w7.successful_runs
    prev7_ok = _period_stats(logs, now - timedelta(days=14), now - timedelta(days=7)).successful_runs
    if prev7_ok == 0:
        growth = None if last7_ok == 0 else 100.0
    else:
        growth = (last7_ok - prev7_ok) / prev7_ok * 100.0

    # Daily buckets for chart (31 days ending today UTC)
    by_day: dict[date, list[ExecutionLog]] = defaultdict(list)
    chart_start_d = (day_start - timedelta(days=30)).date()
    today_d = day_start.date()
    for log in logs:
        d = _day_utc(log.created_at)
        if chart_start_d <= d <= today_d:
            by_day[d].append(log)

    daily_series: list[dict[str, Any]] = []
    cur = chart_start_d
    while cur <= today_d:
        day_logs = by_day.get(cur, [])
        ok = sum(1 for x in day_logs if _is_success(x))
        titles = {((x.title or "").strip() or "Untitled") for x in day_logs if _is_success(x)}
        daily_series.append(
            {
                "day": cur.isoformat(),
                "total_runs": len(day_logs),
                "ok_runs": ok,
                "distinct_ok": len(titles),
            }
        )
        cur += timedelta(days=1)

    sets = {s.id: s.name for s in PracticeSetRepository.list_all()}
    pb: dict[int | None, dict[str, int]] = defaultdict(lambda: {"total": 0, "ok": 0})
    for log in logs:
        if log.created_at < now - timedelta(days=30):
            continue
        pid = log.practice_set_id
        pb[pid]["total"] += 1
        if _is_success(log):
            pb[pid]["ok"] += 1
    practice_breakdown = []
    for pid, counts in sorted(pb.items(), key=lambda x: (-x[1]["ok"], x[0] if x[0] is not None else -1)):
        name = sets.get(pid, "Unknown track") if pid is not None else "Scratch / no track"
        practice_breakdown.append({"name": name, "total": counts["total"], "ok": counts["ok"]})

    success_logs = [x for x in logs if _is_success(x)]
    success_logs.sort(key=lambda x: x.created_at, reverse=True)
    recent_src = [x.source_code for x in success_logs[:25]]
    complexity_recent_avg = batch_avg_complexity(recent_src)
    complexity_last = heuristic_complexity_score(success_logs[0].source_code) if success_logs else None

    last_run_at = max((x.created_at for x in logs), default=None)

    # Rolling last 24h — 24 one-hour buckets (for “live” rhythm)
    window_start = now - timedelta(hours=24)
    hour_slot: dict[int, dict[str, int]] = defaultdict(lambda: {"total": 0, "ok": 0})
    for log in logs:
        if log.created_at < window_start:
            continue
        slot = int((log.created_at - window_start).total_seconds() // 3600)
        slot = min(23, max(0, slot))
        hour_slot[slot]["total"] += 1
        if _is_success(log):
            hour_slot[slot]["ok"] += 1
    hourly_last_24h = []
    for s in range(24):
        t0 = window_start + timedelta(hours=s)
        label = t0.strftime("%H:%M")
        hourly_last_24h.append(
            {
                "slot": s,
                "label": label,
                "total": hour_slot[s]["total"],
                "ok": hour_slot[s]["ok"],
            }
        )

    # Eight rolling 7-day windows (oldest → newest for charts)
    weekly_series: list[dict[str, Any]] = []
    for i in range(7, -1, -1):
        chunk_end = now - timedelta(days=7 * i)
        chunk_start = chunk_end - timedelta(days=7)
        ok_c = sum(1 for log in logs if chunk_start <= log.created_at < chunk_end and _is_success(log))
        tot_c = sum(1 for log in logs if chunk_start <= log.created_at < chunk_end)
        label = f"{chunk_start.strftime('%b %d')} – {(chunk_end - timedelta(seconds=1)).strftime('%b %d')}"
        weekly_series.append({"label": label, "ok": ok_c, "total": tot_c, "start": chunk_start.isoformat()})

    status_breakdown_30d: dict[str, int] = defaultdict(int)
    logs_30 = [x for x in logs if x.created_at >= now - timedelta(days=30)]
    for log in logs_30:
        if _is_success(log):
            status_breakdown_30d["success"] += 1
            continue
        st_key = (log.status or "unknown").lower()
        if st_key == "timeout":
            status_breakdown_30d["timeout"] += 1
        elif st_key in ("error", "system_error"):
            status_breakdown_30d["error"] += 1
        else:
            status_breakdown_30d[st_key or "other"] += 1

    def _avg_ms(window_logs: list[ExecutionLog]) -> float:
        if not window_logs:
            return 0.0
        return sum(x.execution_time_ms or 0 for x in window_logs) / len(window_logs)

    logs_7 = [x for x in logs if x.created_at >= now - timedelta(days=7)]
    avg_execution_ms_7d = _avg_ms(logs_7)
    avg_execution_ms_30d = _avg_ms(logs_30)

    def _rate(tot: int, okc: int) -> float:
        return (okc / tot) if tot else 0.0

    success_rate_7d = _rate(len(logs_7), sum(1 for x in logs_7 if _is_success(x)))
    success_rate_30d = _rate(len(logs_30), sum(1 for x in logs_30 if _is_success(x)))

    ck: dict[str | None, dict[str, int]] = defaultdict(lambda: {"total": 0, "ok": 0})
    for log in logs_30:
        k = log.code_kind or "(default)"
        ck[k]["total"] += 1
        if _is_success(log):
            ck[k]["ok"] += 1
    code_kind_breakdown_30d = [
        {"kind": k, "total": v["total"], "ok": v["ok"]}
        for k, v in sorted(ck.items(), key=lambda x: (-x[1]["total"], str(x[0])))
    ]

    return AnalyticsReport(
        generated_at_utc=now,
        today=today,
        last_7_days=w7,
        last_30_days=w30,
        growth_vs_prior_week_pct=growth,
        daily_series=daily_series,
        practice_breakdown=practice_breakdown,
        complexity_recent_avg=complexity_recent_avg,
        complexity_last_run=complexity_last,
        hourly_last_24h=hourly_last_24h,
        weekly_series=weekly_series,
        status_breakdown_30d=dict(status_breakdown_30d),
        avg_execution_ms_7d=avg_execution_ms_7d,
        avg_execution_ms_30d=avg_execution_ms_30d,
        success_rate_7d=success_rate_7d,
        success_rate_30d=success_rate_30d,
        code_kind_breakdown_30d=code_kind_breakdown_30d,
        last_run_at=last_run_at,
    )
