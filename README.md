# Troop 930 Advancement Focus Analysis

Reads a Scoutbook CSV export and produces a PDF report that ranks advancement topics by "bang-for-the-buck" — which subject areas, if taught in a troop or patrol session, would complete the most requirements for the most scouts.

## Usage

1. Export from Scoutbook: **Report Builder → Advancement → Requirements Status**, filtered to Scout rank through First Class.
2. Drop the CSV in `input/`, then run:

```bash
./run.sh
```

Or pass the CSV path directly:

```bash
./run.sh path/to/export.csv
```

Output: `output/troop930_advancement_analysis.pdf`

On first run, `run.sh` creates a virtualenv and installs `pandas` and `reportlab` automatically.

## Report Structure

| Section | Contents |
|---------|----------|
| 1 | Topic Priority Ranking — all 10 subject areas ranked by BftB score |
| 2 | Topic Detail Pages — per-topic requirement list with affected scouts |
| 3 | Scout Pages by Patrol — each patrol opens with its own priority ranking, followed by one page per scout |

## Scoring

**BftB = Weighted Completions ÷ Teachable Requirements**

Each completion is weighted by `1/√(rank distance)` — requirements in a scout's immediate next rank count fully; requirements several ranks away count less. See [METHODOLOGY.md](METHODOLOGY.md) for the full specification.

## Configuration

Edit `build_data.py` to change:
- `EXCLUDE_SCOUTS` — scouts to omit entirely
- `TOPIC_GROUPS` / `GROUPINGS` — how requirements are grouped into subject areas
- `OTHER_REQS` — requirements shown on scout pages but excluded from scoring
