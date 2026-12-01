#!/usr/bin/env bash
# Deploy patched human-eval ingest on the PSU website host and smoke-test.
# Run on e5-cse-121rz01 only. Restarts website :8080; leaves GPU stack alone.
set -euo pipefail

WEB_DIR="${WEB_DIR:-/home/ugrads/qxl5189/echo-ai-website}"
BOT_DIR="${BOT_DIR:-/home/ugrads/qxl5189/echo_merge_nested}"
SRC_SERVER="${SRC_SERVER:-}"
PORT="${PORT:-8080}"
DOMAIN="${DOMAIN:-chive-shrouded-gag.ngrok-free.dev}"

if [[ "$(hostname -s 2>/dev/null || hostname)" != *121rz* && "${FORCE_DEPLOY:-}" != "1" ]]; then
  echo "Refusing: hostname=$(hostname) is not the PSU lab host. Set FORCE_DEPLOY=1 to override." >&2
  exit 2
fi

if [[ -z "$SRC_SERVER" ]]; then
  HERE="$(cd "$(dirname "$0")" && pwd)"
  SRC_SERVER="$HERE/server.py"
fi
if [[ ! -f "$SRC_SERVER" ]]; then
  echo "Missing server.py at $SRC_SERVER" >&2
  exit 1
fi

mkdir -p "$WEB_DIR"
cp -a "$WEB_DIR/server.py" "$WEB_DIR/server.py.bak.$(date +%Y%m%dT%H%M%S)" 2>/dev/null || true
cp -a "$SRC_SERVER" "$WEB_DIR/server.py"
if [[ -f "$(dirname "$SRC_SERVER")/keep_alive.sh" ]]; then
  cp -a "$(dirname "$SRC_SERVER")/keep_alive.sh" "$WEB_DIR/keep_alive.sh"
fi

echo "Restarting website on :$PORT (not GPU stack)..."
fuser -k "${PORT}/tcp" >/dev/null 2>&1 || true
sleep 0.5
cd "$WEB_DIR"
set -a
if [[ -f "$BOT_DIR/.env" ]]; then
  # shellcheck disable=SC1090
  source <(grep -E '^(OPENREVIEW_INGEST_TOKEN|GITHUB_TOKEN|GH_TOKEN|OPENREVIEW_REPO|OPENREVIEW_BRANCH|HUMAN_EVAL_SUBMIT_SECRET|NGROK_AUTHTOKEN)=' "$BOT_DIR/.env" || true)
fi
set +a
nohup env PORT="$PORT" ECHO_API_BASE=http://127.0.0.1:3000 python3 -u server.py >>website.log 2>&1 </dev/null &
echo $! >"$WEB_DIR/.website.pid"
sleep 1.5

echo "Local status:"
curl -sS -m 5 "http://127.0.0.1:${PORT}/api/status" || true
echo

PAYLOAD='{"rater":"psu_gh_fix","scored":"1/25","csv":"item_num,rater_id,factual,grounding,evidence,safety,usability,error_tags,notes\n1,psu_gh_fix,5,5,5,5,5,,psu fix"}'
echo "Local POST /api/human-eval:"
curl -sS -m 30 -X POST "http://127.0.0.1:${PORT}/api/human-eval" \
  -H 'Content-Type: application/json' \
  -H 'Origin: https://238plutonium.github.io' \
  -d "$PAYLOAD"
echo
echo "Public POST https://${DOMAIN}/api/human-eval:"
curl -sS -m 30 -X POST "https://${DOMAIN}/api/human-eval" \
  -H 'Content-Type: application/json' \
  -H 'Origin: https://238plutonium.github.io' \
  -H 'ngrok-skip-browser-warning: true' \
  -d "$PAYLOAD"
echo
