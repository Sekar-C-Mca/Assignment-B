#!/bin/bash

# RAG Golden Dataset Builder - Interactive Demo
# This script demonstrates the complete workflow with visual feedback

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Helper functions
print_header() {
    echo -e "\n${BOLD}${BLUE}════════════════════════════════════════${NC}"
    echo -e "${BOLD}${BLUE}$1${NC}"
    echo -e "${BOLD}${BLUE}════════════════════════════════════════${NC}\n"
}

print_step() {
    echo -e "${CYAN}▶ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}ℹ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Main demo
main() {
    print_header "RAG Golden Dataset Builder - Live Demo"
    
    echo -e "${BOLD}This demo will:${NC}"
    echo "  1. Clean up previous outputs (transcripts & chunks)"
    echo "  2. Fetch fresh transcripts from 4 YouTube videos"
    echo "  3. Chunk transcripts into ~60-second segments"
    echo "  4. Load pre-curated QA pairs"
    echo "  5. Evaluate dataset quality"
    echo "  6. Export results to JSON and CSV"
    echo ""
    
    # Preserve original golden dataset files (if they exist)
    print_step "Checking for existing golden dataset..."
    GOLDEN_JSON_BACKUP=""
    GOLDEN_CSV_BACKUP=""
    
    if [ -f "data/golden_dataset.json" ]; then
        GOLDEN_JSON_BACKUP=$(mktemp)
        cp data/golden_dataset.json "$GOLDEN_JSON_BACKUP"
        print_info "Backed up original golden_dataset.json"
    fi
    
    if [ -f "data/golden_dataset.csv" ]; then
        GOLDEN_CSV_BACKUP=$(mktemp)
        cp data/golden_dataset.csv "$GOLDEN_CSV_BACKUP"
        print_info "Backed up original golden_dataset.csv"
    fi
    echo ""
    
    # Step 0: Clean existing outputs
    print_step "Cleaning up previous transcript and chunk files..."
    rm -rf data/transcripts/ 2>/dev/null || true
    rm -f data/chunks.json 2>/dev/null || true
    rm -f data/qa_template.json 2>/dev/null || true
    print_success "Cleaned up previous outputs"
    echo ""
    
    # Step 1: Fetch Transcripts
    print_header "Step 1: Fetching Transcripts"
    
    echo -e "${BOLD}Videos to fetch:${NC}"
    echo "  1️⃣  But what is a Neural Network? (3Blue1Brown)"
    echo "  2️⃣  Transformers, explained: the tech behind LLMs (3Blue1Brown)"
    echo "  3️⃣  What is Deep Learning? (CampusX - Hindi)"
    echo "  4️⃣  All About ML & Deep Learning (CodeWithHarry - Hindi)"
    echo ""
    
    print_step "Fetching transcripts from YouTube..."
    python main.py fetch
    
    print_success "All transcripts fetched"
    echo ""
    
    # Step 2: Chunk Transcripts
    print_header "Step 2: Chunking Transcripts"
    
    print_step "Splitting transcripts into ~60-second segments..."
    print_info "Removing filler words, preserving timestamps..."
    python main.py chunk
    
    print_success "Transcripts chunked successfully"
    
    # Show chunk statistics
    if [ -f data/chunks.json ]; then
        chunk_count=$(python -c "import json; print(len(json.load(open('data/chunks.json'))))" 2>/dev/null || echo "?")
        echo -e "${GREEN}Total chunks created: ${chunk_count}${NC}"
    fi
    echo ""
    
    # Step 3: Load Golden Dataset
    print_header "Step 3: Loading Golden Dataset"
    
    if [ -n "$GOLDEN_JSON_BACKUP" ] && [ -f "$GOLDEN_JSON_BACKUP" ]; then
        print_step "Restoring golden dataset from backup..."
        cp "$GOLDEN_JSON_BACKUP" data/golden_dataset.json
        print_success "Golden dataset restored"
    else
        print_info "No golden dataset backup found. Create one manually with:"
        print_info "  python main.py generate"
        print_info "  # Then edit data/qa_template.json and rename to golden_dataset.json"
    fi
    
    if [ -n "$GOLDEN_CSV_BACKUP" ] && [ -f "$GOLDEN_CSV_BACKUP" ]; then
        cp "$GOLDEN_CSV_BACKUP" data/golden_dataset.csv
    fi
    echo ""
    
    # Step 4: Evaluate Dataset
    if [ -f "data/golden_dataset.json" ]; then
        print_header "Step 4: Evaluating Dataset Quality"
        
        print_step "Validating QA pairs..."
        python main.py evaluate
        
        print_success "Dataset validation complete"
        
        # Show QA statistics
        if [ -f data/golden_dataset.json ]; then
            qa_count=$(python -c "import json; print(len(json.load(open('data/golden_dataset.json'))))" 2>/dev/null || echo "?")
            echo -e "${GREEN}Total QA pairs: ${qa_count}${NC}"
        fi
        echo ""
        
        # Step 5: Export Results
        print_header "Step 5: Exporting Results"
        
        print_step "Exporting dataset to multiple formats..."
        python main.py export
        
        print_success "Results exported"
        echo ""
    fi
    
    # Final summary
    print_header "Demo Complete! 🎉"
    
    echo -e "${BOLD}Generated Files:${NC}"
    echo ""
    
    if [ -f data/transcripts/aircAruvnKk.json ]; then
        echo -e "${GREEN}✓${NC} data/transcripts/ (4 videos fetched)"
    fi
    
    if [ -f data/chunks.json ]; then
        file_size=$(du -h data/chunks.json | cut -f1)
        echo -e "${GREEN}✓${NC} data/chunks.json (${file_size})"
    fi
    
    if [ -f data/golden_dataset.json ]; then
        file_size=$(du -h data/golden_dataset.json | cut -f1)
        echo -e "${GREEN}✓${NC} data/golden_dataset.json (${file_size})"
    fi
    
    if [ -f data/golden_dataset.csv ]; then
        file_size=$(du -h data/golden_dataset.csv | cut -f1)
        echo -e "${GREEN}✓${NC} data/golden_dataset.csv (${file_size})"
    fi
    
    if [ -f data/golden_dataset.md ]; then
        file_size=$(du -h data/golden_dataset.md | cut -f1)
        echo -e "${GREEN}✓${NC} data/golden_dataset.md (${file_size})"
    fi
    
    if [ -f data/methodology.md ]; then
        file_size=$(du -h data/methodology.md | cut -f1)
        echo -e "${GREEN}✓${NC} data/methodology.md (${file_size})"
    fi
    
    echo ""
    echo -e "${BOLD}Next Steps:${NC}"
    echo "  📖 View the golden dataset:"
    echo "     cat data/golden_dataset.json | jq '.[] | {question, answer}'"
    echo ""
    echo "  📝 View methodology:"
    echo "     cat data/methodology.md"
    echo ""
    echo "  📊 View as readable format:"
    echo "     cat data/golden_dataset.md"
    echo ""
    echo "  📈 Use CSV in Excel/Sheets:"
    echo "     open data/golden_dataset.csv"
    echo ""
    
    print_success "Demo workflow finished!"
    print_info "All transcripts and QA pairs are ready for RAG evaluation testing"
    
    # Cleanup temp files
    [ -n "$GOLDEN_JSON_BACKUP" ] && [ -f "$GOLDEN_JSON_BACKUP" ] && rm -f "$GOLDEN_JSON_BACKUP"
    [ -n "$GOLDEN_CSV_BACKUP" ] && [ -f "$GOLDEN_CSV_BACKUP" ] && rm -f "$GOLDEN_CSV_BACKUP"
}

# Run main function
main
