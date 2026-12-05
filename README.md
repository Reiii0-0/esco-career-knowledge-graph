# ESCO Career Knowledge Graph & Skill Gap Analysis

Sistem rekomendasi jalur karier dan analisis kesenjangan keterampilan (*skill gap analysis*) berbasis *Knowledge Graph* **ESCO v1.2.1** dan **Neo4j 5 Graph Data Science (GDS)**. Proyek ini dikembangkan sebagai Final Project mata kuliah **Rekayasa Sistem Berbasis Pengetahuan (RSBP) — Kelas A**, Departemen Teknik Informatika, Institut Teknologi Sepuluh Nopember (ITS), Surabaya (2026).

- **Dosen Pengampu:** Dr. Ir. Adhatus Solichah A., S.Kom., M.Sc.

## Tim Pengusul & Pembagian Tugas (Siklus KBE)

Setiap anggota mengeksekusi siklus *Knowledge-Based Engineering* (*Acquisition*, *Representation*, *Inference*, dan *Evaluation*) pada modul masing-masing, dengan *Knowledge Modeling* serta integrasi *end-to-end* dikerjakan bersama:

| Anggota | NRP | Fokus Modul | Ruang Lingkup Utama |
|---|---|---|---|
| **Farikh Muhammad Fauzan** | `5025241135` | *Career Recommendation & Similarity* | Bobot kecocokan `REQUIRES_SKILL`, rekomendasi karier berbobot, *Weighted Coverage*, *Node Similarity* (*Jaccard*), komunitas *Louvain*, dan evaluasi *Precision\@K* |
| **Muhammad Zaky Zein** | `5025241148` | *Skill Gap Analysis* | Pembedaan `essential` (`1.0`) vs `optional` (`0.5`), relasi `RELATED_SKILL`, pemisahan `OWNED`/`MISSING`, *Skill Coverage*, dan saran keterampilan terkait |
| **Naufaldi Faqih Abimanyu** | `5025241184` | *Career Exploration & Pathfinding* | Hierarki `BROADER_THAN` (`:ISCOGroup`, `:SkillGroup`), proyeksi graf bipartit dan monopartit GDS, metrik sentralitas, *PageRank*, *Graph Density*, dan *Shortest Path* |

---

## Struktur Repositori

```text
.
├── .gitignore
├── README.md
├── docker-compose.yml               # Neo4j 5 + Graph Data Science (GDS 2.13.14)
├── run_cypher.sh                    # Helper eksekusi skrip Cypher ke kontainer
├── scripts/
│   ├── prepare_esco_csv.py          # Tahap 1: ekstraksi, deduplikasi URI, dan pembersihan ESCO v1.2.1
│   └── verify_neo4j_platform.py     # Tahap 5: uji langsung ke Neo4j HTTP API & validasi silang CSV
├── data/
│   ├── README.md                    # Dokumentasi dataset ICT vs skala penuh
│   ├── audit_summary.json           # Ringkasan angka audit & deduplikasi
│   ├── ict/                         # Subgraf ICT (ISCO 25xx & 35xx: 97 pekerjaan, 1.158 skill)
│   └── full/                        # Dataset penuh bersih (3.039 pekerjaan, 13.939 skill)
├── cypher/
│   ├── 01_schema.cypher             # Tahap 2: constraint keunikan URI & indeks
│   ├── 02_import_full.cypher        # Tahap 2: impor penuh + label sekunder :ICTOccupation & :ICTSkill
│   ├── 02_import_ict.cypher         # Tahap 2: alternatif impor subgraf ICT saja
│   ├── 03_verify_integrity.cypher   # Tahap 2: verifikasi jumlah simpul, sisi, dan bobot
│   ├── 04_queries_4_features.cypher # Tahap 3: kueri Cypher empat fitur utama
│   └── 05_gds_analysis.cypher       # Tahap 4: 8 algoritma & metrik Neo4j GDS
├── results/
│   ├── tahap2_integrity.txt         # Log verifikasi integritas Neo4j
│   ├── tahap3_queries.txt           # Hasil eksekusi kueri 4 fitur
│   ├── tahap4_gds.txt               # Hasil eksperimen 8 metrik GDS
│   ├── tahap5_evaluation.json       # Bukti pengujian 4 lapisan terhadap Neo4j hidup
│   └── tahap5_evaluation.md         # Ringkasan evaluasi profil & vonis klaim
└── docs/
    ├── proposal/
    │   ├── main.typ                 # Sumber Typst proposal pengajuan topik FP
    │   ├── Proposal_FP_RSBP_ESCO.pdf
    │   └── res/its-logo.png
    └── laporan/
        └── README.md                # Direktori laporan akhir (Tahap 7)
```

---

## Skema *Knowledge Graph* Neo4j

```text
(:Occupation) -[:REQUIRES_SKILL {relationType, skillType, weight}]-> (:Skill)
(:Occupation) -[:BROADER_THAN {sourcePillar: 'occ'}]->              (:ISCOGroup | :Occupation)
(:Skill)      -[:BROADER_THAN {sourcePillar: 'skill'}]->            (:SkillGroup | :Skill)
(:Skill)      -[:RELATED_SKILL {relationType}]->                    (:Skill)
```

- Pekerjaan rumpun ICT (`ISCO 25xx` dan `35xx`) diberi label sekunder `:ICTOccupation` (97 simpul), dan keterampilan yang dibutuhkan oleh kelompok tersebut diberi label `:ICTSkill` (1.158 simpul).
- Bobot relasi `REQUIRES_SKILL` bernilai `1.0` untuk `essential` dan `0.5` untuk `optional`.

---

## Cara Menjalankan

### Prasyarat
- Docker dan Docker Compose
- Python 3.10+ (opsional, hanya bila ingin mengekstrak ulang dari arsip ZIP resmi ESCO v1.2.1; berkas CSV bersih sudah tersedia di `data/`)

### Langkah Eksekusi

```bash
# 1. (Opsional) Ekstrak ulang & bersihkan CSV dari arsip ZIP ESCO v1.2.1
python3 scripts/prepare_esco_csv.py --zip-path "/path/to/ESCO dataset - v1.2.1 - classification - en - csv.zip"

# 2. Jalankan Neo4j 5 + plugin Graph Data Science
docker compose up -d

# 3. Pasang skema, impor data penuh, dan verifikasi integritas (Tahap 2)
./run_cypher.sh cypher/01_schema.cypher
./run_cypher.sh cypher/02_import_full.cypher
./run_cypher.sh cypher/03_verify_integrity.cypher

# 4. Jalankan kueri Cypher 4 fitur (Tahap 3)
./run_cypher.sh cypher/04_queries_4_features.cypher

# 5. Jalankan proyeksi & 8 algoritma/metrik GDS (Tahap 4)
./run_cypher.sh cypher/05_gds_analysis.cypher

# 6. Jalankan verifikasi otomatis 4 lapisan di platform Neo4j (Tahap 5)
python3 scripts/verify_neo4j_platform.py
```

Buka **Neo4j Browser** pada `http://localhost:7474` dengan kredensial bawaan `neo4j` / `password123`.

---

## Ringkasan Hasil Terverifikasi (Tahap 1–5)

- **Integritas Data ([`results/tahap2_integrity.txt`](results/tahap2_integrity.txt)):**
  - Skala penuh: `3.039` `:Occupation`, `13.939` `:Skill`, `619` `:ISCOGroup`, `640` `:SkillGroup`, `126.051` `REQUIRES_SKILL` (`67.600` essential, `58.451` optional), `5.818` `RELATED_SKILL`, `3.648` `BROADER_THAN` (pekerjaan), `20.819` `BROADER_THAN` (keterampilan), `0` bobot tidak valid.
  - Subgraf ICT: `97` `:ICTOccupation`, `1.158` `:ICTSkill`, `5.959` `REQUIRES_SKILL` (`2.287` essential, `3.672` optional).
- **Kueri 4 Fitur ([`results/tahap3_queries.txt`](results/tahap3_queries.txt)):**
  - `software developer` (`2512.4`) memiliki `108` keterampilan (`24` essential, `84` optional, total bobot `66.0`) dan berbagi `78` keterampilan dengan `web developer` (`12` sama-sama essential).
  - Untuk profil uji 5 keterampilan (`computer programming`, `SQL`, `Python (computer programming)`, `ICT debugging tools`, `use software design patterns`), rekomendasi teratas adalah `ICT application developer` (`weightedScore: 4.0`, `weightedCoveragePct: 7.41%`) dan `software developer` (`4.0`, `6.06%`).
- **8 Metrik GDS ([`results/tahap4_gds.txt`](results/tahap4_gds.txt)):**
  - **Degree Centrality:** `computer programming` dan `JavaScript` menjangkau `39` dari `97` pekerjaan ICT; `database developer` memiliki kebutuhan terbanyak (`116` keterampilan).
  - **Betweenness & Closeness:** `occComponentCount = 1`; `numerical tool and process control programmer` memiliki *betweenness* tertinggi (`138.66`) dan `cyber incident responder` memiliki *closeness* tinggi (`0.8972`, *betweenness* `77.04`).
  - **PageRank:** `computer programming` menempati peringkat teratas (`2.8774` pada graf bipartit berbobot).
  - **Graph Density:** Bipartit ICT `0.0531`, Monopartit Pekerjaan ICT `0.6757`, Bipartit Penuh `0.003`.
  - **Louvain Community:** Terbentuk `5` komunitas pada proyeksi pekerjaan ICT berbobot dengan *modularity* `0.2344`.
  - **Node Similarity (*Jaccard*):** Pasangan termirip adalah `data warehouse designer` & `database designer` (`0.885`), sedangkan tetangga termirip `software developer` adalah `ICT application developer` (`0.7304`).
  - **Shortest Path (Dijkstra):** `ICT network engineer` terhubung ke `cyber incident responder` dalam `2` hop melalui `information security strategy`.
- **Pengujian Platform Neo4j 4 Lapisan ([`results/tahap5_evaluation.md`](results/tahap5_evaluation.md)):**
  - `L1-INTEGRITY`, `L2-FUNCTIONAL-CSV`, `L3-GDS-CONSISTENCY`, dan `L4-SCENARIO-EVAL` semuanya berstatus **`VERIFIED`**.
  - Evaluasi 4 profil uji menghasilkan `Precision@5`: Software Engineering `1.00`, Web Development `0.80`, Data Science & Database `1.00`, dan Network & Cyber Security `1.00`.

---

## Status Linimasa Proyek

- [x] **Tahap 1 (Minggu 12):** Eksplorasi, audit duplikat URI, dan pembersihan CSV ESCO v1.2.1
- [x] **Tahap 2 (Minggu 12–13):** Skema Neo4j, impor penuh + penandaan subgraf ICT, dan verifikasi integritas
- [x] **Tahap 3 (Minggu 14):** Implementasi dan pengujian kueri Cypher 4 fitur
- [x] **Tahap 4 (Minggu 14):** Proyeksi graf dan eksperimen 8 algoritma/metrik Neo4j GDS
- [x] **Tahap 5 (Minggu 14–15):** Pengujian platform Neo4j 4 lapisan (*Precision\@K*, validasi silang CSV, skenario profil)
- [ ] **Tahap 6 (Minggu 15):** Visualisasi Neo4j Bloom dan antarmuka demo
- [ ] **Tahap 7 (Minggu 15–16):** Laporan akhir PDF dan presentasi final
