#!/usr/bin/env bash
# Usage: ./run.sh [path/to/scoutbook_export.csv]
#        ./run.sh          (auto-detects CSV in input/)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
INPUT_DIR="$SCRIPT_DIR/input"
OUTPUT_DIR="$SCRIPT_DIR/output"
GROUP_DATA="$SCRIPT_DIR/data/group_data.json"
SCOUT_DATA="$SCRIPT_DIR/data/scout_data.json"
PDF_OUT="$OUTPUT_DIR/troop930_advancement_analysis.pdf"

# ── Find CSV ──────────────────────────────────────────────────────────────────
if [[ $# -ge 1 ]]; then
    CSV_PATH="$1"
else
    CSV_PATH=$(ls "$INPUT_DIR"/*.csv 2>/dev/null | head -1 || true)
    if [[ -z "$CSV_PATH" ]]; then
        echo "Error: no CSV found. Either:"
        echo "  ./run.sh path/to/export.csv"
        echo "  or place a .csv file in input/"
        exit 1
    fi
    echo "Using: $CSV_PATH"
fi

# ── Set up virtualenv ─────────────────────────────────────────────────────────
if [[ ! -d "$VENV_DIR" ]]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"

# ── Install dependencies ──────────────────────────────────────────────────────
pip install --quiet --upgrade pip
pip install --quiet pandas reportlab

# ── Run ───────────────────────────────────────────────────────────────────────
mkdir -p "$OUTPUT_DIR" "$SCRIPT_DIR/data"

echo "Processing CSV..."
python3 "$SCRIPT_DIR/build_data.py" "$CSV_PATH" "$GROUP_DATA" "$SCOUT_DATA"

echo "Generating PDF..."
python3 "$SCRIPT_DIR/build_pdf.py" "$GROUP_DATA" "$SCOUT_DATA" "$PDF_OUT"

echo "Output: $PDF_OUT"
