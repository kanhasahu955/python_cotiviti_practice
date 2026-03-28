#!/usr/bin/env bash
# Start local dev stack: capture API, proctor API, voice static server, then Streamlit (foreground).
# Usage: make dev   —   Logs: logs/dev/*.log
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

export APP_ENV="${APP_ENV:-development}"
export LOG_LEVEL="${LOG_LEVEL:-DEBUG}"
export LOG_FORMAT="${LOG_FORMAT:-text}"

mkdir -p "$ROOT/logs/dev"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="${PYTHON:-python3}"
fi

PIDS=()
cleanup() {
  echo ""
  echo "Stopping background dev services (PIDs: ${PIDS[*]:-none})..."
  for pid in "${PIDS[@]:-}"; do
    kill "$pid" 2>/dev/null || true
  done
}
trap cleanup EXIT INT TERM

CAP_PORT="${INTERVIEW_CAPTURE_PORT:-8777}"
PROC_PORT="${PROCTOR_OPENCV_PORT:-8778}"
VOICE_PORT="${VOICE_CLIENT_PORT:-8765}"

# macOS/Linux: listeners on TCP port (works better than -i :port on some systems)
port_listeners() {
  local p="$1"
  if command -v lsof >/dev/null 2>&1; then
    lsof -nP -iTCP:"$p" -sTCP:LISTEN 2>/dev/null || true
  fi
}

port_has_listener() {
  local p="$1"
  command -v lsof >/dev/null 2>&1 || return 1
  lsof -nP -iTCP:"$p" -sTCP:LISTEN -t >/dev/null 2>&1
}

kill_listeners_on() {
  local p="$1"
  local any=0
  while read -r pid; do
    [[ -n "$pid" ]] || continue
    any=1
    echo "  DEV_KILL_OCCUPIED_PORTS: stopping listener on :$p → PID $pid"
    kill "$pid" 2>/dev/null || true
  done < <(lsof -nP -iTCP:"$p" -sTCP:LISTEN -t 2>/dev/null | sort -u)
  if [[ "$any" -eq 1 ]]; then
    sleep 0.4
  fi
}

REQUIRED_PORTS=(8501 "$CAP_PORT" "$PROC_PORT" "$VOICE_PORT")

# Default: stop anything listening on dev ports (set DEV_KILL_OCCUPIED_PORTS=0 to only check and error).
if command -v lsof >/dev/null 2>&1; then
  if [[ "${DEV_KILL_OCCUPIED_PORTS:-1}" == "1" ]]; then
    echo "Freeing dev ports if occupied (8501, $CAP_PORT, $PROC_PORT, $VOICE_PORT) — DEV_KILL_OCCUPIED_PORTS=0 to disable…"
    for p in "${REQUIRED_PORTS[@]}"; do
      kill_listeners_on "$p"
    done
  fi

  for p in "${REQUIRED_PORTS[@]}"; do
    if port_has_listener "$p"; then
      echo ""
      echo "Port $p is still in use after kill attempt (permission denied or stubborn process)."
      echo ""
      echo "  Who is listening:"
      port_listeners "$p" | sed 's/^/    /' || true
      echo ""
      echo "  Options:"
      echo "    • kill <PID>   or   make dev-kill-ports"
      echo "    • Other ports:  make dev INTERVIEW_CAPTURE_PORT=8780 PROCTOR_OPENCV_PORT=8781 VOICE_CLIENT_PORT=8766"
      echo ""
      exit 1
    fi
  done
fi

echo "Starting capture API on :$CAP_PORT → logs/dev/capture-api.log"
(cd "$ROOT/app" && exec "$PYTHON" -m uvicorn interview_capture_api:app --host 127.0.0.1 --port "$CAP_PORT") >>"$ROOT/logs/dev/capture-api.log" 2>&1 &
PIDS+=($!)

echo "Starting proctor API on :$PROC_PORT → logs/dev/proctor-api.log"
(cd "$ROOT/app" && exec "$PYTHON" -m uvicorn proctor_opencv_api:app --host 127.0.0.1 --port "$PROC_PORT") >>"$ROOT/logs/dev/proctor-api.log" 2>&1 &
PIDS+=($!)

echo "Starting voice static on :$VOICE_PORT → logs/dev/voice-client.log"
(exec "$PYTHON" -m http.server "$VOICE_PORT" --directory "$ROOT/voice_client") >>"$ROOT/logs/dev/voice-client.log" 2>&1 &
PIDS+=($!)

sleep 1

echo ""
echo "======== AutoForge — development stack ========"
echo "  Streamlit (foreground): http://localhost:8501"
echo "  Voice UI:     http://localhost:$VOICE_PORT/index.html"
echo "  Capture API:  http://127.0.0.1:$CAP_PORT/api/health"
echo "  Proctor WS:   ws://127.0.0.1:$PROC_PORT/ws/proctor"
echo "  Log files:    $ROOT/logs/dev/"
echo ""
echo "  LiveKit agent (separate): make agent-dev"
echo "=============================================="
echo ""

exec "$PYTHON" -m streamlit run app/main.py --server.port=8501 --server.address=127.0.0.1
