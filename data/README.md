# Dataset ESCO v1.2.1 (Cleaned for Neo4j `LOAD CSV`)

Berkas CSV di direktori ini dihasilkan oleh [`../scripts/prepare_esco_csv.py`](../scripts/prepare_esco_csv.py) dari arsip resmi:
- **Sumber:** European Commission — *ESCO dataset v1.2.1 (classification - en - csv)* (`https://esco.ec.europa.eu/en/use-esco/download`)

## Struktur Data

1. **`ict/`** — Subgraf fokus rumpun TIK (kode ISCO `25xx` dan `35xx`):
   - `occupations.csv`: 97 entitas `:Occupation` (`:ICTOccupation`)
   - `skills.csv`: 1.158 entitas `:Skill` (`:ICTSkill`) unik
   - `requires_skill.csv`: 5.959 relasi `REQUIRES_SKILL` (2.287 `essential` berbobot `1.0`, 3.672 `optional` berbobot `0.5`)
   - `related_skill.csv`: 378 relasi `RELATED_SKILL` internal
   - `isco_groups.csv` (23), `skill_groups.csv` (278), `broader_occ.csv` (118), `broader_skill.csv` (1.791)
2. **`full/`** — Dataset skala penuh hasil pembersihan dan deduplikasi `conceptUri`:
   - `occupations.csv`: 3.039 entitas `:Occupation` unik (dari 3.043 baris mentah; 4 duplikat dihapus)
   - `skills.csv`: 13.939 entitas `:Skill` unik (dari 13.960 baris mentah; 21 duplikat dihapus, termasuk 1 entri ganda pada `SQL`)
   - `requires_skill.csv`: 126.051 relasi `REQUIRES_SKILL` (67.600 `essential`, 58.451 `optional`)
   - `related_skill.csv`: 5.818 relasi `RELATED_SKILL`
   - `isco_groups.csv` (619), `skill_groups.csv` (640), `broader_occ.csv` (3.648), `broader_skill.csv` (20.819)
3. **`audit_summary.json`** — Ringkasan metrik audit dan deduplikasi otomatis.
