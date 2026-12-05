# End-to-End Test Report (Stages 1 to 7)

| Stage | Verdict | Key Evidence |
|---|---|---|
| Stage 1 (CSV Extraction & Audit) | **PASS** | `{"full": {"occupations": 3039, "skills": 13939, "requires_skill": 126051, "invalid_weights": 0, "ok": true}, "ict": {...` |
| Stage 2 (Neo4j Schema & Integrity) | **PASS** | `{"schema_rc": 0, "verify_rc": 0, "stdout_tail": ["totalOcc, ictOcc, totalSkill, ictSkill, iscoGroup, skillGroup", "30...` |
| Stage 3 (4-Feature Cypher Queries) | **PASS** | `{"rc": 0, "lines": 90, "stderr": ""}` |
| Stage 4 (GDS 8 Metrics & Projections) | **PASS** | `{"rc": 0, "lines": 146, "stderr": ""}` |
| Stage 5 (Live Neo4j 4-Layer Verification) | **PASS** | `{"rc": 0, "verdicts": {"L1-INTEGRITY": "VERIFIED", "L2-FUNCTIONAL-CSV": "VERIFIED", "L3-GDS-CONSISTENCY": "VERIFIED",...` |
| Stage 6 (Visualizations & Explorer UI) | **PASS** | `{"viz_cypher_ok": true, "neo4j_ping": true, "health": {"status": "ok", "occ": 3039, "ictOcc": 97, "ictSkill": 1158}, ...` |
| Stage 7 (Final English PDF Report & Prose Audit) | **PASS** | `{"typst_rc": 0, "pdf_pages": 13, "em_dash_hits": {}, "prohibited_slop_hits": {}}` |
