#!/usr/bin/env bash
# ============================================================
#  RAG Golden Dataset Builder — Setup & Health Check Script
# ============================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

ok()   { echo -e "  ${GREEN}✓${RESET} $1"; }
warn() { echo -e "  ${YELLOW}⚠${RESET} $1"; }
fail() { echo -e "  ${RED}✗${RESET} $1"; }
info() { echo -e "  ${CYAN}→${RESET} $1"; }

echo ""
echo -e "${BOLD}============================================${RESET}"
echo -e "${BOLD}   RAG Golden Dataset Builder — Setup       ${RESET}"
echo -e "${BOLD}============================================${RESET}"
echo ""

# ─── 1. CHECK PYTHON ────────────────────────────────────────
echo -e "${BOLD}[1/5] Checking Python...${RESET}"

if ! command -v python3 &>/dev/null; then
    fail "Python 3 not found."
    echo "      Install it: https://www.python.org/downloads/"
    exit 1
fi

PYVER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PYMAJ=$(python3 -c "import sys; print(sys.version_info.major)")
PYMIN=$(python3 -c "import sys; print(sys.version_info.minor)")

if [ "$PYMAJ" -lt 3 ] || { [ "$PYMAJ" -eq 3 ] && [ "$PYMIN" -lt 8 ]; }; then
    fail "Python $PYVER found — need 3.8 or higher."
    exit 1
fi
ok "Python $PYVER"

# ─── 2. CHECK / CREATE VIRTUAL ENVIRONMENT ──────────────────
echo ""
echo -e "${BOLD}[2/5] Virtual Environment...${RESET}"

if [ ! -d ".venv" ]; then
    info "Creating .venv..."
    python3 -m venv .venv
    ok "Created .venv/"
else
    ok ".venv/ already exists"
fi

PYTHON=".venv/bin/python"
PIP=".venv/bin/pip"

# ─── 3. CHECK / INSTALL PACKAGES ────────────────────────────
echo ""
echo -e "${BOLD}[3/5] Checking Python packages...${RESET}"

MISSING=()

check_pkg() {
    local pkg=$1
    local import_name=${2:-$1}
    if $PYTHON -c "import $import_name" 2>/dev/null; then
        local ver=$($PYTHON -c "import $import_name; print(getattr($import_name, '__version__', 'ok'))" 2>/dev/null || echo "ok")
        ok "$pkg ($ver)"
    else
        warn "$pkg — not installed"
        MISSING+=("$pkg")
    fi
}

check_pkg "youtube-transcript-api"  "youtube_transcript_api"
check_pkg "pandas"                  "pandas"
check_pkg "rich"                    "rich"
check_pkg "python-dotenv"           "dotenv"
check_pkg "requests"                "requests"

if [ ${#MISSING[@]} -gt 0 ]; then
    echo ""
    info "Installing missing packages: ${MISSING[*]}"
    $PIP install --quiet "${MISSING[@]}"
    ok "All packages installed"
else
    ok "All packages present"
fi

# ─── 4. CHECK DATA DIRECTORIES & FILES ──────────────────────
echo ""
echo -e "${BOLD}[4/5] Checking project files & data...${RESET}"

# Required source files
FILES=("main.py" "config.py" "src/fetcher.py" "src/chunker.py" "src/qa_generator.py" "src/evaluator.py" "src/exporter.py")
ALL_OK=true
for f in "${FILES[@]}"; do
    if [ -f "$f" ]; then
        ok "$f"
    else
        fail "$f — MISSING"
        ALL_OK=false
    fi
done

# Data directories
mkdir -p data/transcripts
ok "data/transcripts/ ready"

# Check if transcripts already fetched
TRANSCRIPT_COUNT=$(ls data/transcripts/*.json 2>/dev/null | wc -l)
if [ "$TRANSCRIPT_COUNT" -ge 4 ]; then
    ok "Transcripts already fetched ($TRANSCRIPT_COUNT files)"
else
    warn "Transcripts not fetched yet ($TRANSCRIPT_COUNT/4) — run: python main.py fetch"
fi

# Check golden dataset
if [ -f "data/golden_dataset.json" ]; then
    QA_COUNT=$($PYTHON -c "import json; d=json.load(open('data/golden_dataset.json')); print(len(d))" 2>/dev/null || echo "?")
    ok "data/golden_dataset.json ($QA_COUNT QA pairs)"
else
    warn "data/golden_dataset.json not found"
fi

if [ "$ALL_OK" = false ]; then
    echo ""
    fail "Some source files are missing. Please re-clone the project."
    exit 1
fi

# ─── 5. QUICK SMOKE TEST ────────────────────────────────────
echo ""
echo -e "${BOLD}[5/5] Running smoke test...${RESET}"

if $PYTHON -c "
import config
from src.fetcher import fetch_all_transcripts, load_transcript
from src.chunker import chunk_transcript, TranscriptChunk
from src.qa_generator import load_qa_pairs, save_qa_pairs, print_chunks_for_authoring
from src.evaluator import evaluate_dataset
from src.exporter import export_dataset, generate_methodology
print('All imports OK')
" 2>/dev/null; then
    ok "All modules import successfully"
else
    fail "Import error — check src/ files"
    $PYTHON -c "from src.fetcher import fetch_all_transcripts"
    exit 1
fi

# ─── DONE — USAGE GUIDE ─────────────────────────────────────
echo ""
echo -e "${BOLD}============================================${RESET}"
echo -e "${GREEN}${BOLD}  ✓ Setup complete — everything looks good!${RESET}"
echo -e "${BOLD}============================================${RESET}"
echo ""
echo -e "${BOLD}How to run the pipeline:${RESET}"
echo ""
echo -e "  ${CYAN}Step 1${RESET} — Fetch transcripts from YouTube (all 4 videos)"
echo -e "  ${BOLD}.venv/bin/python main.py fetch${RESET}"
echo ""
echo -e "  ${CYAN}Step 2${RESET} — Chunk transcripts into ~60-second segments"
echo -e "  ${BOLD}.venv/bin/python main.py chunk${RESET}"
echo ""
echo -e "  ${CYAN}Step 3${RESET} — Evaluate the 6 QA pairs for quality"
echo -e "  ${BOLD}.venv/bin/python main.py evaluate${RESET}"
echo ""
echo -e "  ${CYAN}Step 4${RESET} — Export to JSON, CSV, and Markdown"
echo -e "  ${BOLD}.venv/bin/python main.py export${RESET}"
echo ""
echo -e "${BOLD}Output files:${RESET}"
echo -e "  data/golden_dataset.json   ← Full QA dataset"
echo -e "  data/golden_dataset.csv    ← Tabular export"
echo -e "  data/golden_dataset.md     ← Human-readable"
echo -e "  data/methodology.md        ← Methodology notes"
echo ""
echo -e "${BOLD}Run everything at once:${RESET}"
echo -e "  ${BOLD}.venv/bin/python main.py fetch && \\"
echo -e "  .venv/bin/python main.py chunk && \\"
echo -e "  .venv/bin/python main.py evaluate && \\"
echo -e "  .venv/bin/python main.py export${RESET}"
echo ""
