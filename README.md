# ESCO Career Knowledge Graph & Skill Gap Analysis

A career path recommendation and skill gap analysis system built with **ESCO v1.2.1**, **Neo4j 5**, and **Neo4j Graph Data Science (GDS 2.13.14)**. Developed for the Knowledge-Based Systems Engineering (RSBP) course at the Department of Informatics, Institut Teknologi Sepuluh Nopember (ITS), Surabaya (2026).

- **Course Lecturer:** Dr. Ir. Adhatus Solichah A., S.Kom., M.Sc.
- **Final Report (PDF):** [`docs/report/Final_Report_ESCO_KG.pdf`](docs/report/Final_Report_ESCO_KG.pdf)
- **End-to-End Test Report:** [`results/e2e_stage1_to_7_report.md`](results/e2e_stage1_to_7_report.md)

## Team Roles (Knowledge-Based Engineering Lifecycle)

All three members executed all four KBE phases (Acquisition, Representation, Inference, Evaluation) on their assigned modules, while designing the graph schema and running integration checks together:

| Member | Student ID | GitHub | Module Focus | Core Responsibilities |
|---|---|---|---|---|
| **Farikh Muhammad Fauzan** | `5025241135` | [@Reiii0-0](https://github.com/Reiii0-0) | Career Recommendation & Similarity | Weighted `REQUIRES_SKILL` scoring, Weighted Coverage, Jaccard `nodeSimilarity`, Louvain clustering, and `Precision@K` evaluation |
| **Muhammad Zaky Zein** | `5025241148` | [@Ctrl-Zack](https://github.com/Ctrl-Zack) | Skill Gap Analysis | `essential` (`1.0`) vs `optional` (`0.5`) modeling, `RELATED_SKILL` graph links, `OWNED`/`MISSING` partitioning, and Skill Coverage |
| **Naufaldi Faqih Abimanyu** | `5025241184` | [@xaldinzz](https://github.com/xaldinzz) | Career Exploration & Pathfinding | `BROADER_THAN` taxonomy (`:ISCOGroup`, `:SkillGroup`), bipartite and monopartite GDS projections, centrality metrics, PageRank, density, and Dijkstra paths |

## Repository Structure

```text
.
├── .gitignore
├── README.md
├── docker-compose.yml               # Neo4j 5 + GDS 2.13.14 container setup
├── run_cypher.sh                    # Bash helper to run Cypher files inside Docker
├── app/
│   ├── server.py                    # Zero-dependency HTTP API wrapping Neo4j
│   └── index.html                   # Four-tab Career Explorer web interface
├── scripts/
│   ├── neo4j_client.py              # Shared Neo4j Transactional HTTP Cypher client
│   ├── prepare_esco_csv.py          # Stage 1: ESCO v1.2.1 extraction & deduplication
│   ├── run_cypher.py                # Cross-platform Cypher runner (Windows & Linux)
│   ├── verify_neo4j_platform.py     # Stage 5: 4-layer live Neo4j verification
│   └── test_e2e_stages_1_to_7.py    # Stages 1-7 automated end-to-end test suite
├── data/
│   ├── README.md                    # Cleaned ICT and full dataset documentation
│   ├── audit_summary.json           # Row counts and URI deduplication audit
│   ├── ict/                         # ICT subgraph (ISCO 25xx & 35xx: 97 roles, 1,158 skills)
│   └── full/                        # Full ESCO graph (3,039 roles, 13,939 skills)
├── cypher/
│   ├── 01_schema.cypher             # Stage 2: uniqueness constraints and indexes
│   ├── 02_import_full.cypher        # Stage 2: full import + :ICTOccupation / :ICTSkill labels
│   ├── 02_import_ict.cypher         # Stage 2: lightweight ICT-only import option
│   ├── 03_verify_integrity.cypher   # Stage 2: node, edge, and weight integrity check
│   ├── 04_queries_4_features.cypher # Stage 3: parameterized 4-feature Cypher queries
│   ├── 05_gds_analysis.cypher       # Stage 4: 8 Neo4j GDS algorithms and projections
│   └── 06_browser_visualizations.cypher # Stage 6: Neo4j Browser visualization queries
├── results/
│   ├── stage2_integrity.txt         # Neo4j node/edge verification output
│   ├── stage3_queries.txt           # Stage 3 Cypher query execution output
│   ├── stage4_gds.txt               # Stage 4 GDS 8-metric execution output
│   ├── stage5_evaluation.json       # Stage 5 4-layer machine-readable evidence
│   ├── stage5_evaluation.md         # Stage 5 claim verdicts and profile table
│   ├── e2e_stage1_to_7_report.json  # End-to-end Stage 1-7 test report (JSON)
│   └── e2e_stage1_to_7_report.md    # End-to-end Stage 1-7 test report (Markdown)
└── docs/
    ├── proposal/                    # Archived Indonesian course proposal
    └── report/
        ├── figures/                 # Seven verified Neo4j Browser and Explorer UI screenshots
        ├── main.typ                 # Stage 7 Typst source (English)
        └── Final_Report_ESCO_KG.pdf # Compiled Stage 7 final report PDF
```

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.10+ (stdlib only, no third-party Python packages required)
- Typst CLI (only if recompiling `docs/report/main.typ`)

### Reproduce Stages 1 to 7 (Linux, macOS, and Windows)

Use `python` instead of `python3` on Windows if `python3` is not aliased. These commands work in Linux Bash, macOS Terminal, and Windows PowerShell or CMD (`./run_cypher.sh` remains available for Bash users).

```bash
# 1. Start Neo4j 5 with Graph Data Science
docker compose up -d

# 2. Apply schema, import full ESCO graph, and verify integrity (Stage 2)
python3 scripts/run_cypher.py cypher/01_schema.cypher
python3 scripts/run_cypher.py cypher/02_import_full.cypher
python3 scripts/run_cypher.py cypher/03_verify_integrity.cypher

# 3. Run the 4-feature Cypher queries (Stage 3)
python3 scripts/run_cypher.py cypher/04_queries_4_features.cypher

# 4. Run GDS projections and 8 topology metrics (Stage 4)
python3 scripts/run_cypher.py cypher/05_gds_analysis.cypher

# 5. Run live 4-layer Neo4j verification and profile evaluation (Stage 5)
python3 scripts/verify_neo4j_platform.py

# 6. Launch the Career Explorer web interface (Stage 6)
python3 app/server.py --port 8080

# 7. Run the full Stage 1-7 end-to-end verification suite
python3 scripts/test_e2e_stages_1_to_7.py
```

Neo4j Browser is available at `http://localhost:7474` (`neo4j` / `password123`), and the interactive explorer runs at `http://127.0.0.1:8080`.

## Verified Results Summary

- **Integrity (`results/stage2_integrity.txt`):** `3,039` `:Occupation` (`97` `:ICTOccupation`), `13,939` `:Skill` (`1,158` `:ICTSkill`), `619` `:ISCOGroup`, `640` `:SkillGroup`, `126,051` `REQUIRES_SKILL` (`5,959` ICT), `5,818` `RELATED_SKILL`, `24,467` `BROADER_THAN`, and `0` invalid weights.
- **Four-Layer Live Verification (`results/stage5_evaluation.md`):** `L1-INTEGRITY`, `L2-FUNCTIONAL-CSV`, `L3-GDS-CONSISTENCY`, and `L4-SCENARIO-EVAL` all pass (`VERIFIED`).
- **GDS Topology (`results/stage4_gds.txt`):** Monopartite ICT occupation network forms `1` connected component with density `0.6757` (vs `0.0531` bipartite ICT and `0.0030` full ESCO), Louvain modularity `0.2344` across `5` communities, and exact Jaccard agreement (`0.7304` between `software developer` and `ICT application developer`).
- **Student Profile Evaluation (`Precision@5`):** Software Engineering `1.00`, Web Development `0.80`, Data Science & Database `1.00`, and Network & Cyber Security `1.00`.

## Graph Schema & Explorer API

- **Node Labels:** `:Occupation` (`3,039`, `97` labeled `:ICTOccupation`), `:Skill` (`13,939`, `1,158` labeled `:ICTSkill`), `:ISCOGroup` (`619`), and `:SkillGroup` (`640`).
- **Relationship Types:** `:REQUIRES_SKILL` (`126,051`, weighted `1.0` for `essential` and `0.5` for `optional`), `:RELATED_SKILL` (`5,818`), and `:BROADER_THAN` (`24,467`).
- **Explorer Endpoints (`app/server.py`):**

| Method & Path | Purpose | Backing Cypher / GDS |
|---|---|---|
| `GET /api/health` | Live Neo4j node count check | Cypher node counts (`:Occupation`, `:ICTOccupation`, `:ICTSkill`) |
| `GET /api/metadata` | Occupation and skill dropdown catalog | `ictCommunityId`, `ictDegreeOut`, and `ictDegreeIn` |
| `GET /api/explore?occupation=...` | Role profile, ISCO parent chain, and skill list | Parameterized `1A-1C` traversal |
| `POST /api/recommend` | Weighted role ranking from input skills | `2A-2B` Weighted Coverage and Jaccard similarity |
| `POST /api/gap` | `OWNED` vs `MISSING` skill breakdown | `3A-3B` gap prioritization and `RELATED_SKILL` |
| `GET /api/path?from=...&to=...` | Conceptual shortest path between ICT roles | `4A-4B` shared bridges and shortest path traversal |

## Stage Completion Checklist

- [x] **Stage 1 (Week 12):** ESCO v1.2.1 extraction, URI deduplication, and CSV audit
- [x] **Stage 2 (Week 12-13):** Neo4j schema, full import with ICT labels, and integrity checks
- [x] **Stage 3 (Week 14):** Four-feature parameterized Cypher implementation
- [x] **Stage 4 (Week 14):** Five GDS projections and eight topology/similarity/path metrics
- [x] **Stage 5 (Week 14-15):** Four-layer live Neo4j verification and profile evaluation
- [x] **Stage 6 (Week 15):** Neo4j Browser visualization pack and web Career Explorer UI
- [x] **Stage 7 (Week 15-16):** Final English Typst report PDF and Stage 1-7 end-to-end test suite

## Visual Evidence

All seven verified screenshots live under `docs/report/figures/` and appear in [`docs/report/Final_Report_ESCO_KG.pdf`](docs/report/Final_Report_ESCO_KG.pdf).

### Neo4j Browser Visualizations

**Software Developer Ego Network (24 Essential Skills and 3 ISCO Hops)**

![Software developer ego network in Neo4j Browser](docs/report/figures/fig1_neo4j_software_dev_graph.png)

**Shared Essential Skill Bridges (`software developer` and `web developer`)**

![Shared essential skill bridges in Neo4j Browser](docs/report/figures/fig2_neo4j_shared_bridges.png)

**Weighted 2-Hop Career Transition (`ICT network engineer` to `cyber incident responder`)**

![Weighted two-hop career path in Neo4j Browser](docs/report/figures/fig3_neo4j_career_path.png)

### ESCO Career Knowledge Graph Explorer UI

**Career Exploration View (`software developer`)**

![Career exploration view in Explorer UI](docs/report/figures/fig4_explorer_explore.png)

**Weighted Career Recommendation View**

![Weighted career recommendation view in Explorer UI](docs/report/figures/fig5_explorer_recommend.png)

**Prioritized Skill Gap Analysis (`5 / 108`, `4.63%`, `6.06%`)**

![Skill gap analysis view in Explorer UI](docs/report/figures/fig6_explorer_gap.png)

**Weighted Shortest Career Path View**

![Weighted shortest career path in Explorer UI](docs/report/figures/fig7_explorer_path.png)
