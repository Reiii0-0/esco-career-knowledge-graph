# Hasil Pengujian Platform Neo4j & Evaluasi Tahap 5

## Ringkasan Verifikasi (Falsifiable Claims)

| ID | Klaim | Vonis |
|---|---|---|
| `L1-INTEGRITY` | Neo4j node/edge counts, uniqueness constraints (>=4), and weights match CSV audit_summary.json with 0 invalid weights. | **VERIFIED** |
| `L2-FUNCTIONAL-CSV` | All 6 core Cypher scenarios match exact Python reference computations from ESCO CSVs. | **VERIFIED** |
| `L3-GDS-CONSISTENCY` | GDS Degree matches Cypher count() across all 97 ICT occupations & 1,158 skills, WCC=1, and GDS Jaccard matches Cypher top-5. | **VERIFIED** |
| `L4-SCENARIO-EVAL` | All 4 Informatics test profiles achieve Precision@5 >= 0.80, valid Skill/Weighted Coverage, and connected GDS career paths. | **VERIFIED** |

## Evaluasi Skenario Profil Mahasiswa Informatika

| Profil | Precision@5 | Precision@10 | Target Karier | Skill Coverage | Weighted Coverage | Jalur Karier GDS |
|---|---:|---:|---|---:|---:|---|
| Software Engineering | 1.00 | 1.00 | `software developer` | 5.56% | 9.09% | software developer -> ICT system analyst |
| Web Development | 0.80 | 0.50 | `web developer` | 5.83% | 6.2% | web developer -> user interface developer |
| Data Science & Database | 1.00 | 0.70 | `data scientist` | 3.09% | 3.13% | data scientist -> database administrator |
| Network & Cyber Security | 1.00 | 1.00 | `cyber incident responder` | 6.67% | 7.14% | ICT network engineer -> ICT security technician -> cyber incident responder |
