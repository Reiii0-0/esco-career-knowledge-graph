#let final-report(
  title: [],
  short-title: none,
  subtitle: [],
  doc-type: [FINAL PROJECT REPORT],
  module-code: [FP RSBP],
  course: [],
  lecturer: [],
  members: (),
  department: [],
  faculty: [],
  institution: [],
  year: [],
  city: [],
  logo-path: none,
  body,
) = {
  let hdr-title = if short-title != none { short-title } else { title }

  set page(
    paper: "a4",
    margin: (left: 2.5cm, right: 2cm, top: 2.5cm, bottom: 2.5cm),
    header: context {
      let page-num = counter(page).get().first()
      if page-num > 1 {
        set text(size: 8.5pt, font: ("Liberation Serif", "DejaVu Serif"), fill: black)
        grid(
          columns: (1fr, auto),
          align(left)[#module-code: #hdr-title],
          align(right)[5025241135 / 5025241148 / 5025241184],
        )
        v(-0.3em)
        line(length: 100%, stroke: 0.4pt + black)
      }
    },
    footer: context {
      let page-num = counter(page).get().first()
      if page-num > 1 {
        set text(size: 8.5pt, font: ("Liberation Serif", "DejaVu Serif"), fill: black)
        line(length: 100%, stroke: 0.4pt + black)
        v(0.3em)
        let total-page = counter(page).final().first()
        grid(
          columns: (1fr, auto),
          align(left)[Department of Informatics FTEIC ITS],
          align(right)[Page #page-num of #total-page],
        )
      }
    },
  )

  set text(
    font: ("Liberation Serif", "DejaVu Serif"),
    size: 10.5pt,
    fill: black,
    lang: "en",
  )

  set par(
    justify: true,
    leading: 0.68em,
    first-line-indent: 1.5em,
  )

  set heading(numbering: (..nums) => {
    let pos = nums.pos()
    if pos.len() == 1 {
      none
    } else {
      numbering("1.1", ..pos)
    }
  })

  show heading: set text(font: ("Liberation Serif", "DejaVu Serif"), fill: black)

  show heading.where(level: 1): it => [
    #pagebreak(weak: true)
    #block(width: 100%, above: 1.45em, below: 0.9em)[
      #set align(center)
      #set par(first-line-indent: 0pt)
      #set text(size: 12.8pt, weight: "bold")
      #if it.numbering != none [
        CHAPTER #context counter(heading).display("I") \
      ]
      #upper(it.body)
    ]
  ]

  show heading.where(level: 2): it => block(above: 1.05em, below: 0.5em)[
    #set par(first-line-indent: 0pt)
    #set text(size: 11pt, weight: "bold")
    #it
  ]

  show figure.where(kind: table): set figure.caption(position: top)
  show figure.where(kind: image): set figure.caption(position: bottom)
  show figure.caption: it => [
    #set text(size: 9.2pt, fill: black)
    #set par(first-line-indent: 0pt, justify: false)
    #text(weight: "bold")[#it.supplement #context it.counter.display(it.numbering).] #it.body
    #v(0.25em)
  ]

  show table: set text(size: 8.6pt, fill: black)
  show table.header: set text(weight: "bold")
  show table.cell: set par(justify: false, first-line-indent: 0pt, leading: 0.52em)

  show raw.where(block: true): it => block(
    breakable: false,
    width: 100%,
    fill: none,
    inset: (x: 9pt, y: 7pt),
    stroke: 0.45pt + black,
  )[
    #set par(first-line-indent: 0pt, justify: false)
    #set text(font: ("DejaVu Sans Mono", "Liberation Mono"), size: 7.9pt, fill: black)
    #it
  ]

  show raw.where(block: false): it => text(
    font: ("DejaVu Sans Mono", "Liberation Mono"),
    size: 0.87em,
    fill: black,
    it,
  )

  align(center)[
    #set par(first-line-indent: 0pt)
    #v(0.4cm)
    #text(size: 13.5pt, weight: "bold")[#upper(doc-type)] \
    #v(0.2cm)
    #text(size: 12pt, weight: "bold")[#upper(course)] \
    #v(0.9cm)
    #text(size: 14pt, weight: "bold")[#upper(title)] \
    #if subtitle != [] [
      #v(0.35cm)
      #text(size: 10.8pt, style: "italic")[#subtitle] \
    ]

    #v(1.6cm)
    #if logo-path != none [
      #image(logo-path, width: 108pt)
    ] else [
      #v(3.4cm)
    ]
    #v(1.6cm)

    #text(size: 10.8pt)[Submitted by:] \
    #v(0.3cm)
    #for m in members [
      #text(size: 11.2pt, weight: "bold")[#m.name] \
      #text(size: 10.2pt)[NRP. #m.nrp] \
      #v(0.1cm)
    ]

    #v(0.8cm)
    #text(size: 10.8pt)[Course Lecturer:] \
    #v(0.1cm)
    #text(size: 11pt, weight: "bold")[#lecturer] \

    #v(1.4cm)
    #text(size: 11pt, weight: "bold")[#upper(department)] \
    #text(size: 11pt, weight: "bold")[#upper(faculty)] \
    #text(size: 11.5pt, weight: "bold")[#upper(institution)] \
    #text(size: 10.8pt, weight: "bold")[#upper(city)] \
    #text(size: 10.8pt, weight: "bold")[#year]
  ]

  pagebreak()

  body
}

#show: final-report.with(
  title: [Career Path Recommendation and Skill Gap Analysis Using ESCO v1.2.1 Knowledge Graph and Neo4j Graph Data Science],
  short-title: [ESCO Career Knowledge Graph],
  subtitle: [Final Project Report for Knowledge-Based Systems Engineering (RSBP)],
  doc-type: [FINAL PROJECT REPORT],
  module-code: [FP RSBP],
  course: [Knowledge-Based Systems Engineering - Class A],
  lecturer: [Dr. Ir. Adhatus Solichah A., S.Kom., M.Sc.],
  members: (
    (name: [Farikh Muhammad Fauzan], nrp: [5025241135]),
    (name: [Muhammad Zaky Zein], nrp: [5025241148]),
    (name: [Naufaldi Faqih Abimanyu], nrp: [5025241184]),
  ),
  department: [Department of Informatics],
  faculty: [Faculty of Intelligent Electrical and Informatics Technology],
  institution: [Institut Teknologi Sepuluh Nopember],
  city: [Surabaya],
  year: [2026],
  logo-path: "res/its-logo.png",
)

#set table(
  inset: (x: 5pt, y: 3.5pt),
  stroke: (x, y) => if y == 0 {
    (top: 0.8pt + black, bottom: 0.6pt + black)
  } else {
    (bottom: 0.35pt + luma(180))
  },
)

#heading(level: 1, numbering: none)[Abstract]

Informatics students often choose target roles by job title without seeing which core skills are mandatory, which skills are optional, and how closely adjacent roles overlap. This project models the European Skills, Competences, Qualifications and Occupations (ESCO) v1.2.1 English classification inside Neo4j 5 and analyzes it with Neo4j Graph Data Science (GDS) 2.13.14. Deduplication removed 4 duplicate occupation URI rows and 21 duplicate skill URI rows. The cleaned graph contains 3,039 occupations, 13,939 skills, 619 ISCO groups, 640 skill groups, and 126,051 `REQUIRES_SKILL` edges weighted at `1.0` (`essential`) or `0.5` (`optional`). Deep evaluation targets the Information and Communications Technology (ICT) subgraph (`ISCO 25xx` and `35xx`), which holds 97 occupations, 1,158 unique skills, and 5,959 competency edges. Four parameterized Cypher modules handle career exploration, weighted recommendation, prioritized skill gap analysis, and career path traversal. Across eight GDS metrics, the monopartite ICT occupation network forms one connected component with density `0.6757` and Louvain modularity `0.2344` across five communities. GDS Jaccard similarity matches Cypher calculations exactly. Live four-layer verification against Neo4j confirmed zero weight anomalies, exact CSV parity across six functional scenarios, and `Precision@5` scores from `0.80` to `1.00` across four Informatics profiles.

#v(0.25em)
#par(first-line-indent: 0pt)[
  *Keywords:* career path, knowledge graph, ESCO v1.2.1, Neo4j Graph Data Science, skill gap analysis.
]

= Introduction

== Background and Problem Statement

Technical professions in Informatics share overlapping skill requirements across software engineering, web engineering, data science, database administration, networking, and cybersecurity. Students often know a target job title, yet they lack a structured breakdown of mandatory skills, optional skills, and conceptual transitions between adjacent roles.

Relational tables require repeated multi-way joins to evaluate hierarchy chains, weighted skill intersections, and multi-hop role transitions. A property graph represents occupations, skills, and taxonomy groups as nodes, and stores requirement types and weights directly on directed edges. This structure supports both Cypher pattern matching and graph algorithms on one unified knowledge base.

We selected the official ESCO v1.2.1 English CSV classification (European Commission, 2025) as our single source of truth. Unlike unstructured job postings, ESCO provides persistent URIs, explicit `skill/competence` versus `knowledge` labels, ISCO and ISCED-F parent hierarchies, and `essential` versus `optional` edge labels.

== Project Objectives and Scope

The system achieves four goals:
1. Clean and import ESCO v1.2.1 into Neo4j 5 with URI uniqueness constraints and weighted `REQUIRES_SKILL` edges.
2. Implement four Cypher reasoning modules covering career exploration, weighted career recommendation, prioritized skill gap analysis, and career path traversal.
3. Evaluate network centrality, graph density, Louvain clustering, Jaccard similarity, and weighted shortest paths using Neo4j GDS 2.13.14.
4. Verify database integrity, CSV cross-validation, GDS consistency, and scenario `Precision@K` directly against the live Neo4j instance, then expose the workflows through a local web explorer.

Detailed structural evaluation focuses on the ICT subgraph (`ISCO 25xx` and `35xx`), while the full 3,039-occupation ESCO graph serves as a scale reference.

= Theoretical Foundation

== Knowledge Graphs and Semantic Networks

Formal knowledge representation expresses domain concepts and typed relationships so automated queries reason over them consistently (Noy & McGuinness, 2001). Semantic networks organize taxonomic inheritance separately from associative relations (Sowa, 1991). Neo4j realizes this model as a labeled property graph where nodes and directed edges carry typed attributes for query filtering and graph analytics.

== ESCO v1.2.1 Taxonomy

ESCO v1.2.1 maps European occupations, skills, competences, and knowledge using the W3C Simple Knowledge Organization System (SKOS) model (European Commission, 2025). Each concept holds a unique `conceptUri`, a preferred label, a link to International Standard Classification of Occupations (ISCO) codes, and labeled `essential` or `optional` occupation-skill links.

== Graph Centrality and Community Metrics

Network topology evaluation combines local and global structural measures. Degree centrality counts direct connections, closeness centrality measures average shortest-path reachability, and betweenness centrality identifies bridge nodes along shortest paths (Freeman, 1978; Brandes, 2001). PageRank scores structural importance from weighted neighbor links (Brin & Page, 1998). Community detection partitions densely connected groups by optimizing modularity (Newman, 2006) via the Louvain algorithm (Blondel et al., 2008).

= Dataset Audit and Engineering Methodology

== Team Responsibilities Across the KBE Lifecycle

All three team members executed all four Knowledge-Based Engineering (KBE) phases on their assigned modules, while designing the schema and running integration tests together (@tbl-kbe-roles).

#figure(
  table(
    columns: (1.25fr, 1.45fr, 1.45fr, 1.45fr, 1.4fr),
    table.header([Member & Module], [Acquisition], [Representation], [Inference], [Evaluation]),
    [Farikh Muhammad Fauzan (`5025241135`), Recommendation & Similarity],
    [Extract `occupationSkill`#sym.zws`Relations_en.csv` and `occupations_en.csv`.],
    [Model weighted `REQUIRES_SKILL` profiles per `:Occupation`.],
    [Implement weighted recommendations, Weighted Coverage, Jaccard similarity, and Louvain clustering.],
    [Evaluate `Precision@K`, ISCO relevance, and similarity parity.],

    [Muhammad Zaky Zein (`5025241148`), Skill Gap Analysis],
    [Extract `skills_en.csv` and `skillSkill`#sym.zws`Relations_en.csv`.],
    [Model `1.0`/`0.5` weights, `skillType`, `reuseLevel`, and `RELATED_SKILL` edges.],
    [Implement prioritized `OWNED`/`MISSING` gap queries and related-skill suggestions.],
    [Verify gap counts, Skill Coverage, and profile scenarios against CSVs.],

    [Naufaldi Faqih Abimanyu (`5025241184`), Exploration & Pathfinding],
    [Extract ISCO and skill pillar hierarchy CSVs (`broader`#sym.zws`Relations*`, group CSVs).],
    [Model `BROADER_THAN`\ hierarchy, `:ISCOGroup`,\ `:SkillGroup`, and\ GDS projections.],
    [Implement career exploration, Dijkstra shortest paths, centrality, PageRank, and density.],
    [Verify zero dangling edges, path traversals, and GDS degree consistency.],
  ),
  caption: [Team task allocation across the four Knowledge-Based Engineering phases],
) <tbl-kbe-roles>

== CSV Audit and Deduplication Findings

Running `scripts/prepare_esco_csv.py` directly on the ESCO v1.2.1 archive uncovered duplicate concept URIs in the raw CSV files (@tbl-audit). Deduplicating by `conceptUri` prevented uniqueness constraint violations during Neo4j import and ensured exact graph counts. Missing `skillType` (5 rows) and `reuseLevel` (5 rows) entries were normalized to `unspecified`, and all `REQUIRES_SKILL` rows were assigned `weight = 1.0` (`essential`) or `0.5` (`optional`).

#figure(
  table(
    columns: (2.0fr, 1.0fr, 1.0fr, 1.2fr),
    table.header([Dataset Scope], [Raw Rows], [Unique / Loaded], [Notes]),
    [Full `:Occupation`], [3,043], [3,039], [4 duplicate URI rows removed],
    [Full `:Skill`], [13,960], [13,939], [21 duplicate URI rows removed (including `SQL`)],
    [Full `:ISCOGroup` / `:SkillGroup`], [619 / 640], [619 / 640], [0 duplicates],
    [Full `REQUIRES_SKILL`], [126,051], [126,051], [67,600 essential; 58,451 optional],
    [Full `RELATED_SKILL`], [5,818], [5,818], [189 essential; 5,629 optional],
    [Full `BROADER_THAN` (Occ / Skill)], [3,648 / 20,819], [3,648 / 20,819], [0 missing source or target URIs],
    [ICT `:ICTOccupation` (`25xx`, `35xx`)], [97], [97], [75 ISCO `25xx`; 22 ISCO `35xx`],
    [ICT `:ICTSkill` & `REQUIRES_SKILL`], [5,959 edges], [1,158 skills], [2,287 essential; 3,672 optional],
  ),
  caption: [Audit and deduplication summary of ESCO v1.2.1 full and ICT datasets],
) <tbl-audit>

== Property Graph Schema

The schema defines four primary node labels (`:Occupation`, `:Skill`, `:ISCOGroup`, `:SkillGroup`), four URI uniqueness constraints, six lookup indexes, and two secondary labels (`:ICTOccupation`, `:ICTSkill`) on the ICT subgraph:

```text
(:Occupation) -[:REQUIRES_SKILL {relationType, skillType, weight}]-> (:Skill)
(:Occupation) -[:BROADER_THAN {sourcePillar: 'occ'}]->              (:ISCOGroup | :Occupation)
(:Skill)      -[:BROADER_THAN {sourcePillar: 'skill'}]->            (:SkillGroup | :Skill)
(:Skill)      -[:RELATED_SKILL {relationType}]->                    (:Skill)
```

= System Implementation

== Cypher Reasoning Modules

Four parameterized Cypher workflows (`cypher/04_queries_4_features.cypher`) run on Neo4j 5:
1. *Career Exploration.* Lists required skills ordered by weight and traverses `BROADER_THAN*1..5` to parent `:ISCOGroup` nodes.
2. *Weighted Career Recommendation.* Scores `:ICTOccupation` nodes by matched `REQUIRES_SKILL` weights and computes both `Skill Coverage` and `Weighted Coverage`:
$ "Skill Coverage" = (|S_u inter S_t|) / (|S_t|) times 100%, quad "Weighted Coverage" = (sum_(s in S_u inter S_t) w(s)) / (sum_(s in S_t) w(s)) times 100% $
3. *Skill Gap Analysis.* Partitions target skills into `OWNED` and `MISSING`, orders missing items from `essential` to `optional`, and attaches up to five `RELATED_SKILL` recommendations.
4. *Career Path Exploration.* Computes direct shared bridges and shortest conceptual paths over `REQUIRES_SKILL` and `RELATED_SKILL` relationships.

== Neo4j GDS Projections and Algorithms

Five in-memory GDS projections (`cypher/05_gds_analysis.cypher`) separate bipartite and monopartite analytics:
- `ictBipartiteDir` (`NATURAL`): 1,255 nodes and 5,959 edges for degree centrality and Jaccard node similarity.
- `ictBipartiteUndir` (`UNDIRECTED`): 1,255 nodes and 11,918 edges for weighted PageRank and bipartite Dijkstra shortest paths.
- `ictOccMonopartite`: 97 `:ICTOccupation` nodes and 6,292 directed-representation edges (`3,146` undirected pairs with `sharedCount >= 1` and `distance = 1.0 / sharedCount`) for betweenness, closeness, Louvain clustering, and weighted transition paths.
- `ictSkillMonopartite`: 819 `:ICTSkill` nodes and 77,810 edges (`coOccurCount >= 2`) for skill bridge betweenness and monopartite PageRank.
- `fullBipartiteDir`: 16,978 nodes and 126,051 edges for full-scale degree comparison.

== Interactive Career Explorer Application

A zero-dependency Python HTTP server (`app/server.py`) wraps the Neo4j Transactional HTTP Cypher API (`/db/neo4j/tx/commit`) behind `CareerGraphService` and serves a four-tab web interface (`app/index.html`). The interface includes occupation and skill autocomplete lists, preset student skill profiles, prioritized gap badges, and an inline SVG path diagram for conceptual career hops (@fig-ui-explore, @fig-ui-recommend, @fig-ui-gap, and @fig-ui-path).

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig4_explorer_explore.png", width: 96%)),
  caption: [Career Exploration view showing `software developer` competency summary, ISCO taxonomy chain, and Jaccard neighbors],
) <fig-ui-explore>

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig5_explorer_recommend.png", width: 96%)),
  caption: [Weighted Career Recommendation view ranking ICT roles by matched essential and optional skills],
) <fig-ui-recommend>

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig6_explorer_gap.png", width: 96%)),
  caption: [Skill Gap Analysis view listing `OWNED` and `MISSING` competencies with `RELATED_SKILL` recommendations],
) <fig-ui-gap>

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig7_explorer_path.png", width: 96%)),
  caption: [Career Path view rendering the bipartite shortest hop diagram and GDS weighted transition chain],
) <fig-ui-path>

= Verification and Experimental Results

== Four-Layer Live Neo4j Verification

The automated verification script (`scripts/verify_neo4j_platform.py`) tests four falsifiable claims directly against the running `neo4j_fp_esco` container (@tbl-verdicts).

#figure(
  table(
    columns: (1.1fr, 3.6fr, 0.9fr),
    table.header([Claim ID], [Falsifiable Verification Scope], [Verdict]),
    [`L1-INTEGRITY`], [All 15 Neo4j node/edge counts match `audit_summary.json`, 4 URI constraints exist, and 0 weights fall outside `[0.5, 1.0]`.], [*VERIFIED*],
    [`L2-FUNCTIONAL-CSV`], [All 6 core Cypher scenarios (`software developer` exploration, reverse lookup, shared skills, weighted recommendation, gap coverage, shortest path) match Python CSV ground truth.], [*VERIFIED*],
    [`L3-GDS-CONSISTENCY`], [GDS `ictDegreeOut` (97 occupations) and `ictDegreeIn` (1,158 skills) match Cypher `count()` with 0 mismatches, `WCC = 1`, and GDS Jaccard top-5 matches Cypher.], [*VERIFIED*],
    [`L4-SCENARIO-EVAL`], [All 4 Informatics test profiles achieve `Precision@5 >= 0.80`, positive `Skill Coverage` and `Weighted Coverage`, and connected GDS transition paths.], [*VERIFIED*],
  ),
  caption: [Four-layer verification verdicts executed against live Neo4j 5 and GDS 2.13.14],
) <tbl-verdicts>

== Key Cypher and GDS Findings

Live execution logs (`results/stage3_queries.txt` and `results/stage4_gds.txt`) establish the following topological measurements:
- *Occupation Profiles & Bridges:* `software developer` (`2512.4`) requires 108 skills (24 essential, 84 optional, total weight `66.0`), shares 78 skills with `web developer` (12 mutually essential), and has Jaccard similarity `0.7304` with `ICT application developer`.
- *Degree Centrality:* `computer programming` and `JavaScript` each connect to 39 of 97 ICT occupations (`weightedReach` `29.0` and `21.0`). Across all 3,039 ESCO occupations, general transversal skills lead (`use different communication channels`: 340).
- *Betweenness & Closeness:* `ictOccMonopartite` forms 1 connected component. Top bridge roles include `numerical tool and process control programmer` (betweenness `138.66`, closeness `0.7328`) and `cyber incident responder` (betweenness `77.04`, closeness `0.8972`).
- *PageRank:* `computer programming` ranks highest on the weighted bipartite ICT graph (`2.8774`), followed by `define technical requirements` (`2.3416`) and `use an application-specific interface` (`2.2308`).
- *Graph Density:* Monopartite ICT occupation density (`0.6757`) exceeds bipartite ICT density (`0.0531`) and full ESCO bipartite density (`0.0030`).
- *Louvain Communities:* Weighted Louvain clustering produces 5 communities with modularity `0.2344`: Security & Infrastructure (29 roles), Software & Architecture (28), Data, AI & QA (25), Audio-Visual Technicians (13), and Web Content & SEO (2).
- *Shortest Paths:* `ICT network engineer` connects to `cyber incident responder` in 2 bipartite hops via `information security strategy`; on the weighted monopartite graph, `software developer` transitions to `data scientist` via `artificial intelligence engineer` with total inverse-shared distance `0.0797`.

== Neo4j Browser Graph Visualizations

Three Neo4j Browser views (`cypher/06_browser_visualizations.cypher`) confirm clean structural rendering without label collisions (@fig-neo4j-sd, @fig-neo4j-bridges, and @fig-neo4j-path).

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig1_neo4j_software_dev_graph.png", width: 96%)),
  caption: [Neo4j Browser ego-network of `software developer` showing 24 essential skills and 3 `ISCOGroup` hierarchy hops],
) <fig-neo4j-sd>

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig2_neo4j_shared_bridges.png", width: 96%)),
  caption: [Neo4j Browser bridge graph showing 12 shared essential skills connecting `software developer` and `web developer`],
) <fig-neo4j-bridges>

#figure(
  box(stroke: 0.45pt + luma(170), image("figures/fig3_neo4j_career_path.png", width: 96%)),
  caption: [Neo4j Browser two-hop conceptual path from `ICT network engineer` to `cyber incident responder`],
) <fig-neo4j-path>

== Informatics Student Profile Evaluation

Four representative Informatics skill profiles were evaluated live on Neo4j (`results/stage5_evaluation.json`), measuring `Precision@5`, `Precision@10`, gap coverage against a target role, and weighted GDS career transition paths (@tbl-profiles).

#figure(
  table(
    columns: (1.35fr, 0.75fr, 0.8fr, 1.25fr, 0.85fr, 0.9fr, 1.55fr),
    table.header([Profile], [P\@5], [P\@10], [Target Role], [Skill Cov.], [Weighted Cov.], [GDS Transition Path]),
    [Software Engineering], [1.00], [1.00], [`software developer`], [5.56%], [9.09%], [`software developer` -> `ICT system analyst`],
    [Web Development], [0.80], [0.50], [`web developer`], [5.83%], [6.20%], [`web developer` -> `user interface developer`],
    [Data Science & DB], [1.00], [0.70], [`data scientist`], [3.09%], [3.13%], [`data scientist` -> `database administrator`],
    [Network & Security], [1.00], [1.00], [`cyber incident responder`], [6.67%], [7.14%], [`ICT network engineer` -> `ICT security technician` -> `cyber incident responder`],
  ),
  caption: [Scenario evaluation metrics across four Informatics test profiles on live Neo4j],
) <tbl-profiles>

== End-to-End Stage 1 to 7 Verification

An automated suite (`scripts/test_e2e_stages_1_to_7.py`) validated every stage from raw CSV preparation to final PDF compilation. It verified Docker Neo4j schema and imports, all four Cypher feature scripts, all eight GDS metrics, and all four `verify_neo4j_platform.py` claims. It also ran Stage 6 browser visualization queries, tested every explorer HTTP endpoint, checked headless Brave CDP DOM rendering, and compiled this Typst report. All seven stages passed after fixing duplicate URIs in Stage 1, aligning ISCO evaluation prefixes in Stage 5, and fixing SVG connector spacing in Stage 6.

= Discussion, Limitations, and Conclusion

Weighted Cypher matching separated core mandatory competencies from peripheral optional skills, improving ranking relevance over unweighted overlap alone. Separating bipartite projections from monopartite projections ensured valid centrality, density, and similarity semantics across the ICT subgraph.

Three limitations remain. First, ESCO v1.2.1 encodes curated taxonomy relationships rather than regional labor-market demand or salary levels. Second, conceptual shortest paths measure shared competencies rather than formal seniority or work-experience prerequisites. Third, `Precision@K` evaluates four authored student skill profiles against ISCO groupings rather than longitudinal graduate placement outcomes.

Future work can enrich skill edges with local job-market frequency weights and add interactive path filtering by `reuseLevel` inside the web explorer.

#heading(level: 1, numbering: none)[References]
#set par(first-line-indent: 0pt)
#set text(size: 9pt)
1. Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large networks. _Journal of Statistical Mechanics: Theory and Experiment_, 2008(10), P10008. `https://doi.org/10.1088/1742-5468/2008/10/P10008`
2. Brandes, U. (2001). A faster algorithm for betweenness centrality. _The Journal of Mathematical Sociology_, 25(2), 163--177. `https://doi.org/10.1080/0022250X.2001.9990249`
3. Brin, S., & Page, L. (1998). The anatomy of a large-scale hypertextual Web search engine. _Computer Networks and ISDN Systems_, 30(1--7), 107--117. `https://doi.org/10.1016/S0169-7552(98)00110-X`
4. European Commission. (2025). _European Skills, Competences, Qualifications and Occupations (ESCO) Classification Dataset v1.2.1 (English CSV)_. Directorate-General for Employment, Social Affairs and Inclusion. `https://esco.ec.europa.eu/en/use-esco/download`
5. Freeman, L. C. (1978). Centrality in social networks conceptual clarification. _Social Networks_, 1(3), 215--239. `https://doi.org/10.1016/0378-8733(78)90021-7`
6. Newman, M. E. J. (2006). Modularity and community structure in networks. _Proceedings of the National Academy of Sciences_, 103(23), 8577--8582. `https://doi.org/10.1073/pnas.0601602103`
7. Noy, N. F., & McGuinness, D. L. (2001). _Ontology development 101: A guide to creating your first ontology_ (Technical Report KSL-01-05). Stanford Knowledge Systems Laboratory.
8. Sowa, J. F. (Ed.). (1991). _Principles of Semantic Networks: Explorations in the Representation of Knowledge_. Morgan Kaufmann.
