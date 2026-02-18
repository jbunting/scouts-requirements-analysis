# Troop 930 Advancement Focus Analysis — Methodology & Report Specification

This document captures the full methodology, data rules, and report format for the Troop 930 Advancement Focus Analysis. Feed this back to Claude along with a fresh data export to regenerate or iterate on the report.

---

## 1. Data Source

**Input file:** `ReportBuilder_Advancement_Requirements_Status_Up_to_1st_Class__*.csv`

Exported from Scoutbook's Report Builder → Advancement → Requirements Status, filtered to Scout rank through First Class. The first column (unnamed in the export, renamed to `Name`) contains scout names. Each subsequent requirement column contains either `Approved`, `Awarded`, or is blank/NaN.

**Key columns used:**
- `Name` — scout name
- `Sub Unit` — patrol name
- `Current Rank` — scout's current rank
- One column per requirement, named exactly as it appears in Scoutbook (some have trailing tabs, e.g. `3b. Hike 5 miles\t`)

A requirement counts as **complete** if its value is `Approved` or `Awarded`. All other values (blank, NaN) count as **incomplete**.

---

## 2. Scout Exclusions

Scouts excluded entirely from all calculations and output:
- **Tommy Troy** — excluded by request

To add/remove exclusions, update the `EXCLUDE_SCOUT` set in the data-build script.

---

## 3. Requirement Exclusions

Requirements are divided into three buckets:

### 3a. Topic Requirements
Requirements that can be completed in a troop or patrol environment. These are the core of the scoring and topic detail pages.

### 3b. "Other" Requirements
Requirements that are real advancement requirements but cannot be completed in a troop/patrol setting — excluded from scoring but shown in a separate section on each scout's page:

| Key | Reason excluded |
|-----|----------------|
| Scout `1b. Scout Spirit` | Scout spirit — subjective/ongoing |
| Tenderfoot `9. Scout spirit` | Scout spirit |
| Second Class `10. Scout spirit` | Scout spirit |
| Second Class `1a. Participation` | Participation (attend 5 events) |
| First Class `1a. Participate in 10 events` | Participation (attend 10 events) |
| First Class `10. Invite a friend to Scouts` | Individual action, can't do as group |
| Scout `6a. Protection from Child Abuse` | Requires parent/guardian |
| Scout `6b. Personal Safety Awareness` | Requires parent/guardian |
| Second Class `8c. Plan an earning goal` | Requires parent/guardian |

### 3c. Silently Excluded (not shown anywhere)
Requirements that are process steps, not skill demonstrations:

- All **Scoutmaster Conference** requirements (`7. Scoutmaster conference`, `10. Scoutmaster conference`, `11. Scoutmaster conference`)
- All **Board of Review** requirements (`11. Board of review`, `12. Board of review`)

---

## 4. Topic Groupings

Requirements are grouped into 10 subject areas. Each group lists requirements by rank tier. **Rank eligibility is enforced:** a scout only "needs" a requirement if it belongs to a rank above their current rank.

### Citizenship & Scout Values
| Rank | Requirements |
|------|-------------|
| Scout | 1a. Scout Oath & Law, 1c. Salute & Sign, 1d. First Class Badge, 1f. Pledge of Allegiance, 2a. Describe Youth Leadership, 2b. Describe Advancement, 2c. Describe Ranks, 2d. Describe Merit Badges, 3a. Patrol Method, 3b. Patrol Spirit |
| Tenderfoot | 7a. Flag basics |
| Second Class | 8a. Flag ceremony, 8b. Flag respect, 8d. Compare 3 prices, 9a. Personal Safety, 9b. Understand bullying |
| First Class | 9a. Discuss citizenship, 9b. Study an environmental issue |

### First Aid & Safety
| Rank | Requirements |
|------|-------------|
| Scout | 5. Knife safety |
| Tenderfoot | 4a. First Aid, 4b. Poisonous plants, 4c. Injury prevention, 4d. First-aid kit |
| Second Class | 6a. First aid, 6b. Hurry case actions, 6c. Injury prevention, 6d. Emergency responses, 6e. Car accident response |
| First Class | 7a. Bandages, 7b. Transport others, 7c. Heart attack, 7d. Utility hazards, 7e. Emergency plan, 7f. Potable water |

### Swimming & Water Safety
| Rank | Requirements |
|------|-------------|
| Second Class | 5a. Know safe swim, 5b. Beginner swim test, 5c. Water rescues, 5d. Swimming rescues |
| First Class | 6a. BSA swim test, 6b. Safety Afloat, 6c. Boat parts, 6d. Show boating body position, 6e. Line rescue |

### Cooking & Fire
| Rank | Requirements |
|------|-------------|
| Tenderfoot | 2a. Help cook a meal, 2b. Show cooking safety, 2c. Explain patrol eating |
| Second Class | 2a. Explain cooking fires, 2b. Prepare cooking fire, 2c. Build a fire, 2d. Camp stove, 2e. Plan & Cook Meal |
| First Class | 2a. Plan a campout menu |

### Knots & Lashings
| Rank | Requirements |
|------|-------------|
| Scout | 4a. Knots (3), 4b. Whip and fuse rope |
| Tenderfoot | 3a. Square knot, 3b. Two half-hitches, 3c. Taut-line hitch, 3d. Wood tools, 8. EDGE method |
| Second Class | 2f. Sheet bend, 2g. Bowline |
| First Class | 3a. Know lashing uses, 3b. Demonstrate knots, 3c. Demonstrate lashings, 3d. Lash camp gadget |

### Navigation & Hiking
| Rank | Requirements |
|------|-------------|
| Tenderfoot | 5a. Buddy system, 5b. Explain actions if lost, 5c. Safe Hiking Rules, 5d. Why it is important to hike on trails |
| Second Class | 3a. Orient a map, 3c. Describe hike hazards, 3d. Demonstrate navigation |
| First Class | 4a. Orienteering course, 4b. GPS use |

### Fitness & Health
| Rank | Requirements |
|------|-------------|
| Tenderfoot | 6a. Fitness benchmark, 6b. Improvement plan, 6c. Test fitness plan |
| Second Class | 7a. Be physically active, 7b. Reflection & Goal Setting, 7c. Substance Abuse Risks |
| First Class | 8a. Be physically active, 8b. Reflection & Goal Setting |

### Nature & Environment
| Rank | Requirements |
|------|-------------|
| Tenderfoot | 4b. Poisonous plants |
| Second Class | 4. Identify wild animals |
| First Class | 5a. Identify native plants, 5b. Weather forecasts, 5c. Hazardous weather, 5d. Local weather |

### Camping & Outdoor Ethics
| Rank | Requirements |
|------|-------------|
| Scout | 1e. Outdoor Code |
| Tenderfoot | 1a. Prepare to camp, 1b. Sleep in tent, 1c. Outdoor Code |
| Second Class | 1b. Leave No Trace Seven Principles, 1c. Select patrol camp site, 3b. Hike 5 miles |
| First Class | 1b. Tread Lightly! |

> Note: `1a. Participation` (Second Class) and `1a. Participate in 10 events` (First Class) are in the **Other** bucket.

### Service Projects
| Rank | Requirements |
|------|-------------|
| Tenderfoot | 7b. Service project (1 hour) |
| Second Class | 8e. 2 Hours of Service |
| First Class | 9d. Complete service project(s) (3 hours) |

---

## 5. Scoring: Bang-for-the-Buck (BftB)

### Formula

```
BftB = Weighted Completions ÷ Unique Active Requirements
```

Where:
- **Weighted Completions** = sum across all active requirements of the *weighted* count of scouts who still need that requirement (see rank-distance weighting below)
- **Unique Active Requirements** = number of requirements in the topic where at least one scout still needs it
- **Active requirement** = a requirement that at least one scout still needs (requirements that no one needs are excluded from scoring and topic detail pages)

### Rank-Distance Weighting

Each (scout, requirement) completion is weighted by:

```
weight = 1 / √(rank_distance)
```

Where `rank_distance` = requirement's rank level − scout's current rank level, using:

| Rank | Level |
|------|-------|
| (none) | 0 |
| Scout | 1 |
| Tenderfoot | 2 |
| Second Class | 3 |
| First Class | 4 |

A scout always needs a requirement at least one rank above their own (enforced by eligibility rules), so `rank_distance` is always ≥ 1.

| Distance | Weight |
|----------|--------|
| 1 (next rank) | 1.00 |
| 2 | 0.71 |
| 3 | 0.58 |
| 4 | 0.50 |

**Rationale:** A requirement that is far above a scout's current rank is still completable and counts toward advancement, but it is less immediately actionable than a requirement in their very next rank. The `1/√(distance)` discount is intentionally mild — a First Class requirement for a brand-new scout still counts at half value rather than being ignored.

### Why this formula?

This formula rewards two things simultaneously:

1. **Breadth** — topics where many scouts need requirements score higher
2. **Overlap** — topics where scouts share the *same* requirements score higher than topics where each scout needs *different* requirements

The rank-distance weighting adds a third factor:

3. **Immediacy** — topics where the requirements are close to scouts' current rank score higher than topics where scouts are working far ahead

### What BftB does NOT capture

- Time/effort required per requirement
- Whether requirements are prerequisites for each other
- Rank completion proximity (a scout with 2 remaining requirements to next rank might warrant extra prioritization)

These are potential future enhancements.

---

## 6. Report Structure

The output is a PDF (US Letter, portrait) generated with Python's `reportlab` library.

### Page Layout
- Top header bar (dark): troop name, report title, page number
- Bottom footer: "Patrol Leaders & Senior Patrol Leader Reference"
- Margins: ~0.55" left/right, ~0.6" top, ~0.5" bottom

### Color Scheme
| Element | Color |
|---------|-------|
| Axolotl patrol | Deep magenta `#AA3377` |
| Catfish patrol | Vermillion `#D55E00` |
| Shark patrol | Deep blue `#0072B2` |
| Scout rank | Orange `#E69F00` |
| Tenderfoot rank | Sky blue `#56B4E9` |
| Second Class rank | Bluish green `#009E73` |
| First Class rank | Deep purple `#5C2D91` |
| Topic accent / BftB | Gold `#C8880D` |

**Color selection guidelines:**
1. **No color reuse between patrols and ranks.** Patrol colors and rank colors must be distinct — no same or visually similar hues shared across the two groups.
2. **Colorblind accessibility.** Colors are drawn from the Okabe-Ito and Paul Tol colorblind-safe palettes, which are validated to be distinguishable under deuteranopia, protanopia, and tritanopia. When adding or changing colors, verify the full set remains distinguishable under colorblindness simulations.

---

### Section 1: Topic Priority Ranking (summary table)

One table listing all 10 topics ranked by BftB score. Columns:
- Rank (#)
- Subject Area (top 3 in gold/bold)
- Scouts Reached
- Teachable Reqs (active reqs only)
- Wtd. Completions (weighted by rank distance, 1 decimal)
- % of All Work (this topic's completions ÷ all completions across all topics)
- BftB Score

### Section 2: Topic Detail Pages (one page break per topic, topics in BftB order)

Each topic opens with:
- A header block showing topic name, scout count, req count, total completions, BftB score
- A "Most Affected →" row listing scouts sorted by how many requirements in this topic they still need (most → least), color-coded by patrol

Then for each active requirement (sorted in rank order: Scout → Tenderfoot → Second Class → First Class):
- Rank color dot + rank label + requirement label + "N scouts" count + "X% of topic"
- Full requirement text (italic)
- "NEEDS:" line with scout names, color-coded by patrol, patrol initial in parentheses

**Excluded from topic pages:**
- Requirements that nobody needs
- The "Done" count and done scout list (not needed for planning purposes)

### Section 3: Scout Pages (one page per scout, scouts grouped by patrol)

Scout order: Axolotl patrol → Catfish patrol → Shark patrol. Within each patrol, scouts appear in CSV order.

**Patrol divider page:** Before each patrol's scouts, a full-page patrol header shows a Topic Priority Ranking table filtered to that patrol's scouts only. BftB is computed the same way as Section 1 but counting only completions and scouts within the patrol. Topics with zero completions for the patrol are omitted. The "% of Patrol Work" column shows each topic's share of that patrol's total weighted completions.

**Page header:** Scout name (large), patrol name and color, current rank, topic req count, other req count.

**Main content:** Two-column spatial grid. Topics are ordered by BftB priority (highest-value first). Topics are balanced left/right by requirement count. No full requirement text — just:
- Topic name (gold, uppercase)
- Per requirement: colored dot (rank color) + label + rank initial (S / T / 2C / FC)

**Other section** (below the grid, if applicable): Simple list of excluded requirements the scout still needs — no scoring, no text. Labeled "OTHER (complete independently)". Includes scout spirit, participation, parent/guardian reqs, invite-a-friend.

---

## 7. Future Methodology Iterations to Consider

The following ideas were discussed but not yet implemented:

- **Rank completion proximity weighting** — weight scouts who are closer to completing their next rank more heavily (e.g., a scout with 5 remaining requirements to next rank is worth more BftB than one with 40). Distinct from rank-distance weighting (§5), which discounts individual requirements; this would adjust per-scout contribution based on overall rank progress.
- **Session-based planning view** — given a 2-hour meeting, which combination of requirements can be taught together (same physical setup, same instructor skills)?
- **Prerequisite chains** — some requirements explicitly require earlier ones (6c fitness before 7a fitness). Surface these dependencies in the per-scout view.
- **Summer camp integration** — mark requirements that are typically completed at summer camp as lower priority for troop meetings
- **Rank completion proximity** — a per-scout view showing "X requirements away from next rank" to identify scouts who just need a push

---

## 8. Regeneration Instructions

To regenerate the report with new data:

1. Export a new CSV from Scoutbook (same report settings, Scout through First Class)
2. Place the CSV in the `input/` directory (or pass it as an argument)
3. Run `./run.sh` from the project root — it handles environment setup, dependencies, and both pipeline steps automatically

```bash
./run.sh                          # auto-detects CSV in input/
./run.sh path/to/export.csv       # explicit path
```

Output is written to `output/troop930_advancement_analysis.pdf`.

**Manual steps** (if needed):
```bash
python3 build_data.py <csv> <group_data.json> <scout_data.json>
python3 build_pdf.py  <group_data.json> <scout_data.json> <output.pdf>
```

The full Python data-build script (`build_data.py`) and PDF-generation script (`build_pdf.py`) are the canonical implementation of this methodology.

To iterate on methodology, describe the change you want and reference the relevant section above. For example: "Update Section 5 to add rank completion proximity weighting" or "Add a new topic group for Leadership requirements."
