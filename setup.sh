#!/usr/bin/env bash
# Sets this project up from scratch on macOS / Linux: checks the tools, makes .venv, installs every pipeline
# requirement, installs the dashboard, writes dashboard/.env.local from the example, and (optional) pushes a
# NAME=value file of secrets and variables to the GitHub repo with the gh CLI.
#
# The workflows on GitHub need none of this; it is for running the pipelines and the dashboard on your PC and for
# entering all the repo secrets in one go. Safe to run again: every step skips what already exists.
#
# usage: ./setup.sh [--secrets secrets.env] [--repo owner/name] [--meta-ai] [--skip-dashboard] [--python python3.12]
#
#   --secrets FILE   NAME=value lines (# comments allowed). Each becomes a repo secret (gh secret set), except the five
#                    repo variables AZURE_SPEECH_REGION, ACTIONS_INCLUDED_MINUTES, ACTIONS_ALLOW_OVERAGE, IG_GRAPH_HOST,
#                    DASHBOARD_ACCOUNTS (gh variable set). Needs `gh auth login` first. secrets.env is git-ignored;
#                    delete it afterwards.
#   --repo OWNER/NAME  repo for --secrets (default: the origin remote of this checkout)
#   --meta-ai        also install the Meta AI browser stack (agent-browser 0.45.0 + Chromium, Playwright Chromium),
#                    only needed to run the fact / mythology pipelines or the Learn notes locally
#   --skip-dashboard do not run npm install in dashboard/
#   --python EXE     interpreter for the venv (default: first of python3.12, python3.11, python3 that is 3.11+)
set -euo pipefail
cd "$(dirname "$0")"

SECRETS=""; REPO=""; META_AI=0; SKIP_DASH=0; PY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --secrets) SECRETS="$2"; shift 2 ;;
    --repo) REPO="$2"; shift 2 ;;
    --meta-ai) META_AI=1; shift ;;
    --skip-dashboard) SKIP_DASH=1; shift ;;
    --python) PY="$2"; shift 2 ;;
    -h|--help) sed -n '2,20p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

VARIABLES=" AZURE_SPEECH_REGION ACTIONS_INCLUDED_MINUTES ACTIONS_ALLOW_OVERAGE IG_GRAPH_HOST DASHBOARD_ACCOUNTS "
MISSING=(); NOTES=()
step() { printf '\n\033[36m== %s\033[0m\n' "$*"; }
ok()   { printf '   \033[32mok\033[0m   %s\n' "$*"; }
warn() { printf '   \033[33m--\033[0m   %s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }
ver_ge() { # "text with x.y" major minor
  local v; v=$(printf '%s' "$1" | grep -oE '[0-9]+\.[0-9]+' | head -1); [ -n "$v" ] || return 1
  local M=${v%%.*} m=${v##*.}; [ "$M" -gt "$2" ] || { [ "$M" -eq "$2" ] && [ "$m" -ge "$3" ]; }
}

# ---------------------------------------------------------------- 1. tools
step "Tools"
if have git; then ok "$(git --version)"; else MISSING+=("git"); fi
if have node; then
  nv=$(node --version); if ver_ge "$nv" 20 0; then ok "node $nv"; else MISSING+=("node 20+ (found $nv): https://nodejs.org"); fi
else MISSING+=("node 20+: https://nodejs.org (needed for the dashboard and the Meta AI browser)"); fi
if have ffmpeg; then ok "$(ffmpeg -version 2>&1 | head -1)"; else MISSING+=("ffmpeg: apt install ffmpeg / brew install ffmpeg"); fi
if have gh; then
  ok "$(gh --version | head -1)"
  gh auth status >/dev/null 2>&1 || NOTES+=("gh is installed but not signed in: run 'gh auth login' before using --secrets")
else NOTES+=("gh CLI not found (optional; only --secrets needs it): https://cli.github.com"); fi

for c in ${PY:+"$PY"} python3.12 python3.11 python3 python; do
  have "$c" || continue
  v=$("$c" --version 2>&1) || continue
  if ver_ge "$v" 3 11; then PY="$c"; ok "$v ($c)"; break; fi
  PY=""
done
[ -n "$PY" ] || MISSING+=("Python 3.11+ (python3.12 / python3.11 on PATH): apt install python3.12-venv / brew install python@3.12")

if [ ${#MISSING[@]} -gt 0 ]; then
  printf '\n\033[31mInstall these first, then run setup.sh again:\033[0m\n'; printf '   - %s\n' "${MISSING[@]}"; exit 1
fi

# ---------------------------------------------------------------- 2. python venv + requirements
step "Python environment (.venv)"
venv_python() { if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo .venv/Scripts/python.exe; fi; }  # Scripts/ = Git Bash on Windows
if [ -x "$(venv_python)" ]; then ok ".venv exists"; else "$PY" -m venv .venv; ok "created .venv"; fi
VENV_PY=$(venv_python)
"$VENV_PY" -m pip install --quiet --upgrade pip
REQ_ARGS=(); REQ_LIST=""
for r in pipeline/requirements.txt pipeline/folk/requirements.txt pipeline/stick/requirements.txt pipeline/mythology/requirements.txt pipeline/metaai/requirements.txt; do
  [ -f "$r" ] && { REQ_ARGS+=(-r "$r"); REQ_LIST="$REQ_LIST $r"; }
done
"$VENV_PY" -m pip install --quiet ${REQ_ARGS[@]+"${REQ_ARGS[@]}"}
ok "pipeline requirements:$REQ_LIST"
# the helpers the docs tell you to run on your PC (tokens, uploads, the NotebookLM CLI)
"$VENV_PY" -m pip install --quiet "notebooklm-py[headless,browser]" google-api-python-client google-auth google-auth-oauthlib pyyaml
ok "notebooklm-py, google-api-python-client, google-auth-oauthlib (token helpers)"

if [ "$META_AI" = 1 ]; then
  step "Meta AI browser stack (agent-browser + Chromium, Playwright Chromium)"
  npm install -g --silent agent-browser@0.45.0
  agent-browser install --with-deps
  "$VENV_PY" -m pip install --quiet playwright
  "$VENV_PY" -m playwright install --with-deps chromium
  ok "agent-browser 0.45.0 + Playwright Chromium"
else
  NOTES+=("Meta AI stack not installed (add --meta-ai to run the fact / mythology pipelines or the Learn notes locally)")
fi

# ---------------------------------------------------------------- 3. dashboard
if [ "$SKIP_DASH" = 0 ]; then
  step "Dashboard (npm install + .env.local)"
  (
    cd dashboard
    [ -d node_modules ] && ok "node_modules exists (running npm install to sync)"
    npm install --no-audit --no-fund --loglevel=error
    ok "npm install"
    if [ -f .env.local ]; then ok ".env.local exists (left as it is)"; else
      cp .env.example .env.local
      hex=$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')
      # a real signing secret instead of change-me (portable in-place edit: write a temp file)
      awk -v s="$hex" -v r="$REPO" '
        /^AUTH_SECRET=/ { print "AUTH_SECRET=" s; next }
        /^GITHUB_REPO=/ && r != "" { print "GITHUB_REPO=" r; next }
        { print }' .env.local > .env.local.tmp && mv .env.local.tmp .env.local
      ok "wrote .env.local from .env.example (AUTH_SECRET filled in)"
      NOTES+=("dashboard/.env.local: set GITHUB_TOKEN (fine-grained token: Actions read+write, Secrets / Variables / Contents / Issues / Metadata read) and DASHBOARD_USERS")
    fi
  )
fi

# ---------------------------------------------------------------- 4. secrets file -> GitHub
if [ -n "$SECRETS" ]; then
  step "Repo secrets and variables from $SECRETS"
  have gh || { echo "gh CLI is needed for --secrets: https://cli.github.com, then gh auth login" >&2; exit 1; }
  gh auth status >/dev/null 2>&1 || { echo "run 'gh auth login' first" >&2; exit 1; }
  [ -f "$SECRETS" ] || { echo "no such file: $SECRETS" >&2; exit 1; }
  if [ -z "$REPO" ]; then
    origin=$(git remote get-url origin 2>/dev/null || true)
    REPO=$(printf '%s' "$origin" | sed -nE 's#.*[:/]([^/:]+/[^/]+?)(\.git)?$#\1#p')
  fi
  [ -n "$REPO" ] || { echo "could not work out the repo; pass --repo owner/name" >&2; exit 1; }
  echo "   repo $REPO"
  set_n=0; skip_n=0
  while IFS= read -r line || [ -n "$line" ]; do
    t=$(printf '%s' "$line" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
    [ -z "$t" ] && continue; case "$t" in \#*) continue ;; esac
    case "$t" in *=*) ;; *) warn "skipped (no =): $t"; skip_n=$((skip_n+1)); continue ;; esac
    name=${t%%=*}; value=${t#*=}
    name=$(printf '%s' "$name" | sed -e 's/[[:space:]]*$//'); value=$(printf '%s' "$value" | sed -e 's/^[[:space:]]*//')
    case "$value" in \"*\") value=${value#\"}; value=${value%\"} ;; \'*\') value=${value#\'}; value=${value%\'} ;; esac
    [ -n "$value" ] || { warn "skipped (empty): $name"; skip_n=$((skip_n+1)); continue; }
    printf '%s' "$name" | grep -qE '^[A-Z][A-Z0-9_]*$' || { warn "skipped (not a secret name): $name"; skip_n=$((skip_n+1)); continue; }
    case "$VARIABLES" in *" $name "*) kind=variable ;; *) kind=secret ;; esac
    # the value goes in on stdin (gh strips the trailing newline), so quotes and JSON survive and nothing lands in a command line
    if printf '%s' "$value" | gh "$kind" set "$name" --repo "$REPO" >/dev/null 2>&1; then ok "$kind $name"; set_n=$((set_n+1)); else warn "failed: $kind $name"; skip_n=$((skip_n+1)); fi
  done < "$SECRETS"
  echo "   $set_n set, $skip_n skipped"
  NOTES+=("delete $SECRETS now that the values are on GitHub")
fi

# ---------------------------------------------------------------- 5. next steps
step "Done"
cat <<'EOF'
   Run things locally
     .venv/bin/python pipeline/notebooklm/yt_get_refresh_token.py --client-id ID --client-secret SECRET   # YouTube token per channel
     .venv/bin/notebooklm login --master-token --account you@gmail.com                                   # NotebookLM token
     cd dashboard && npm run dev                                                                          # dashboard on http://localhost:3000
   Repo secrets without this script: GitHub > Settings > Secrets and variables > Actions (every name is listed in
   dashboard/content/docs/overview.md, "All secrets and variables", and drawn on the dashboard's Wiring page).
EOF
if [ ${#NOTES[@]} -gt 0 ]; then printf '   \033[33mTo do:\033[0m\n'; printf '   - %s\n' "${NOTES[@]}"; fi
