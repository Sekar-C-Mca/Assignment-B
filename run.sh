#!/usr/bin/env bash
# ============================================================
#  RAG Golden Dataset Builder — Run Script
# ============================================================

set -e

GREEN='\033[0;32m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

echo ""
echo -e "${BOLD}${CYAN}============================================${RESET}"
echo -e "${BOLD}${CYAN}   RAG Golden Dataset Builder — Running${RESET}"
echo -e "${BOLD}${CYAN}============================================${RESET}"
echo ""

# Activate virtual environment
if [ -d "venv" ]; then
    echo -e "  ${GREEN}✓${RESET} Activating virtual environment..."
    source venv/bin/activate
elif [ -d ".venv" ]; then
    echo -e "  ${GREEN}✓${RESET} Activating virtual environment..."
    source .venv/bin/activate
else
    echo -e "  ${GREEN}✓${RESET} No virtual environment found, using system Python..."
fi

# Run the main application
echo -e "  ${GREEN}✓${RESET} Running evaluation and export..."
echo ""

python main.py evaluate --input data/golden_dataset.json
python main.py export --input data/golden_dataset.json

echo ""
echo -e "${BOLD}${CYAN}============================================${RESET}"
echo -e "${BOLD}${GREEN}   ✓ Application completed successfully!${RESET}"
echo -e "${BOLD}${CYAN}============================================${RESET}"
echo ""
echo "Output files generated:"
echo -e "  ${GREEN}✓${RESET} data/golden_dataset.json"
echo -e "  ${GREEN}✓${RESET} data/golden_dataset.csv"
echo -e "  ${GREEN}✓${RESET} data/golden_dataset.md"
echo -e "  ${GREEN}✓${RESET} data/methodology.md"
echo ""
