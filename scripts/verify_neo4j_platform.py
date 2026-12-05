#!/usr/bin/env python3
"""Live Neo4j platform verification and Stage 5 4-layer evaluation harness.

Tests directly against the running Neo4j HTTP Transactional Cypher API and
cross-validates results against cleaned ESCO v1.2.1 CSV ground truth.
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ClaimResult:
    claim_id: str
    claim: str
    verdict: str
    evidence: dict[str, Any]


class Neo4jHttpClient:
    """Minimal adapter over Neo4j Transactional HTTP Cypher API."""

    def __init__(self, url: str, user: str, password: str) -> None:
        self._endpoint = f"{url.rstrip('/')}/db/neo4j/tx/commit"
        token = base64.b64encode(f"{user}:{password}".encode("utf-8")).decode("ascii")
        self._headers = {
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def query(self, statement: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        payload = json.dumps(
            {"statements": [{"statement": statement, "parameters": parameters or {}}]}
        ).encode("utf-8")
        req = urllib.request.Request(self._endpoint, data=payload, headers=self._headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Neo4j HTTP request failed at {self._endpoint}: {exc}") from exc

        if body.get("errors"):
            raise RuntimeError(f"Cypher error: {body['errors']}")

        result = body["results"][0]
        columns = result["columns"]
        return [dict(zip(columns, item["row"])) for item in result["data"]]


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_layer1_integrity(client: Neo4jHttpClient, data_dir: Path) -> ClaimResult:
    summary = json.loads((data_dir / "audit_summary.json").read_text(encoding="utf-8"))
    counts = client.query(
        """
        MATCH (o:Occupation) WITH count(o) AS occ
        MATCH (io:ICTOccupation) WITH occ, count(io) AS ictOcc
        MATCH (s:Skill) WITH occ, ictOcc, count(s) AS skill
        MATCH (is:ICTSkill) WITH occ, ictOcc, skill, count(is) AS ictSkill
        MATCH (ig:ISCOGroup) WITH occ, ictOcc, skill, ictSkill, count(ig) AS iscoGroup
        MATCH (sg:SkillGroup) WITH occ, ictOcc, skill, ictSkill, iscoGroup, count(sg) AS skillGroup
        MATCH (:Occupation)-[r:REQUIRES_SKILL]->(:Skill)
        WITH occ, ictOcc, skill, ictSkill, iscoGroup, skillGroup,
             count(r) AS reqFull,
             sum(CASE WHEN r.relationType = 'essential' THEN 1 ELSE 0 END) AS reqFullEss,
             sum(CASE WHEN r.relationType = 'optional' THEN 1 ELSE 0 END) AS reqFullOpt
        MATCH (:ICTOccupation)-[ir:REQUIRES_SKILL]->(:ICTSkill)
        WITH occ, ictOcc, skill, ictSkill, iscoGroup, skillGroup, reqFull, reqFullEss, reqFullOpt,
             count(ir) AS reqIct,
             sum(CASE WHEN ir.relationType = 'essential' THEN 1 ELSE 0 END) AS reqIctEss,
             sum(CASE WHEN ir.relationType = 'optional' THEN 1 ELSE 0 END) AS reqIctOpt
        MATCH ()-[rs:RELATED_SKILL]->()
        WITH occ, ictOcc, skill, ictSkill, iscoGroup, skillGroup, reqFull, reqFullEss, reqFullOpt,
             reqIct, reqIctEss, reqIctOpt, count(rs) AS relSkill
        MATCH ()-[bo:BROADER_THAN {sourcePillar: 'occ'}]->()
        WITH occ, ictOcc, skill, ictSkill, iscoGroup, skillGroup, reqFull, reqFullEss, reqFullOpt,
             reqIct, reqIctEss, reqIctOpt, relSkill, count(bo) AS broaderOcc
        MATCH ()-[bs:BROADER_THAN {sourcePillar: 'skill'}]->()
        RETURN occ, ictOcc, skill, ictSkill, iscoGroup, skillGroup,
               reqFull, reqFullEss, reqFullOpt, reqIct, reqIctEss, reqIctOpt,
               relSkill, broaderOcc, count(bs) AS broaderSkill
        """
    )[0]

    invalid_weights = client.query(
        "MATCH ()-[r:REQUIRES_SKILL]->() WHERE r.weight IS NULL OR NOT r.weight IN [0.5, 1.0] RETURN count(r) AS c"
    )[0]["c"]
    constraints = client.query("SHOW CONSTRAINTS YIELD name RETURN name")
    expected = {
        "occ": summary["full"]["occupations"],
        "ictOcc": summary["ict"]["occupations"],
        "skill": summary["full"]["skills"],
        "ictSkill": summary["ict"]["skills"],
        "iscoGroup": summary["full"]["isco_groups"],
        "skillGroup": summary["full"]["skill_groups"],
        "reqFull": summary["full"]["requires_skill"],
        "reqFullEss": summary["full"]["requires_skill_essential"],
        "reqFullOpt": summary["full"]["requires_skill_optional"],
        "reqIct": summary["ict"]["requires_skill"],
        "reqIctEss": summary["ict"]["requires_skill_essential"],
        "reqIctOpt": summary["ict"]["requires_skill_optional"],
        "relSkill": summary["full"]["related_skill"],
        "broaderOcc": summary["full"]["broader_occ"],
        "broaderSkill": summary["full"]["broader_skill"],
    }
    mismatches = {
        k: {"expected": expected[k], "actual": counts[k]}
        for k in expected
        if counts[k] != expected[k]
    }
    ok = not mismatches and invalid_weights == 0 and len(constraints) >= 4
    return ClaimResult(
        claim_id="L1-INTEGRITY",
        claim="Neo4j node/edge counts, uniqueness constraints (>=4), and weights match CSV audit_summary.json with 0 invalid weights.",
        verdict="VERIFIED" if ok else "NOT VERIFIED",
        evidence={
            "mismatches": mismatches,
            "invalid_weights": invalid_weights,
            "constraints": [c["name"] for c in constraints],
            "counts": counts,
        },
    )


def verify_layer2_functional(client: Neo4jHttpClient, data_dir: Path) -> ClaimResult:
    ict_occs = {r["uri"]: r for r in load_csv(data_dir / "ict" / "occupations.csv")}
    ict_skills = {r["uri"]: r for r in load_csv(data_dir / "ict" / "skills.csv")}
    ict_reqs = load_csv(data_dir / "ict" / "requires_skill.csv")
    full_reqs = load_csv(data_dir / "full" / "requires_skill.csv")
    full_skills = {r["uri"]: r for r in load_csv(data_dir / "full" / "skills.csv")}
    full_occs = {r["uri"]: r for r in load_csv(data_dir / "full" / "occupations.csv")}

    label_to_occ = {r["preferredLabel"].lower(): r for r in ict_occs.values()}
    label_to_skill = {r["preferredLabel"]: r for r in ict_skills.values()}

    # 1. Career Exploration: software developer
    sd_uri = label_to_occ["software developer"]["uri"]
    sd_csv_reqs = {r["skillUri"]: float(r["weight"]) for r in ict_reqs if r["occupationUri"] == sd_uri}
    sd_neo = client.query(
        """
        MATCH (o:Occupation {uri: $uri})-[r:REQUIRES_SKILL]->(s:Skill)
        RETURN s.uri AS skillUri, r.weight AS weight
        """,
        {"uri": sd_uri},
    )
    sd_neo_reqs = {r["skillUri"]: float(r["weight"]) for r in sd_neo}
    s1_ok = sd_neo_reqs == sd_csv_reqs

    # 2. Reverse Skill Lookup: computer programming (ICT & Full)
    cp_uri = label_to_skill["computer programming"]["uri"]
    cp_csv_ict = {r["occupationUri"] for r in ict_reqs if r["skillUri"] == cp_uri}
    cp_csv_full = {r["occupationUri"] for r in full_reqs if r["skillUri"] == cp_uri}
    cp_neo = client.query(
        """
        MATCH (o:Occupation)-[:REQUIRES_SKILL]->(s:Skill {uri: $uri})
        RETURN count(o) AS fullCount,
               sum(CASE WHEN o:ICTOccupation THEN 1 ELSE 0 END) AS ictCount
        """,
        {"uri": cp_uri},
    )[0]
    s2_ok = cp_neo["ictCount"] == len(cp_csv_ict) and cp_neo["fullCount"] == len(cp_csv_full)

    # 3. Similar Occupations shared count: software developer vs web developer, data scientist vs database administrator
    wd_uri = label_to_occ["web developer"]["uri"]
    ds_uri = label_to_occ["data scientist"]["uri"]
    dba_uri = label_to_occ["database administrator"]["uri"]

    def csv_shared(uri_a: str, uri_b: str) -> tuple[int, int]:
        a = {r["skillUri"]: r["relationType"] for r in ict_reqs if r["occupationUri"] == uri_a}
        b = {r["skillUri"]: r["relationType"] for r in ict_reqs if r["occupationUri"] == uri_b}
        shared = set(a) & set(b)
        both_ess = sum(1 for u in shared if a[u] == "essential" and b[u] == "essential")
        return len(shared), both_ess

    neo_sd_wd = client.query(
        """
        MATCH (o1:Occupation {uri: $a})-[r1:REQUIRES_SKILL]->(s:Skill)<-[r2:REQUIRES_SKILL]-(o2:Occupation {uri: $b})
        RETURN count(DISTINCT s) AS shared,
               sum(CASE WHEN r1.relationType = 'essential' AND r2.relationType = 'essential' THEN 1 ELSE 0 END) AS bothEss
        """,
        {"a": sd_uri, "b": wd_uri},
    )[0]
    neo_ds_dba = client.query(
        """
        MATCH (o1:Occupation {uri: $a})-[r1:REQUIRES_SKILL]->(s:Skill)<-[r2:REQUIRES_SKILL]-(o2:Occupation {uri: $b})
        RETURN count(DISTINCT s) AS shared,
               sum(CASE WHEN r1.relationType = 'essential' AND r2.relationType = 'essential' THEN 1 ELSE 0 END) AS bothEss
        """,
        {"a": ds_uri, "b": dba_uri},
    )[0]
    csv_sd_wd = csv_shared(sd_uri, wd_uri)
    csv_ds_dba = csv_shared(ds_uri, dba_uri)
    s3_ok = (neo_sd_wd["shared"], neo_sd_wd["bothEss"]) == csv_sd_wd and (
        neo_ds_dba["shared"],
        neo_ds_dba["bothEss"],
    ) == csv_ds_dba

    # 4 & 5. Weighted recommendation & Skill Gap cross-check against CSV
    sample_labels = [
        "computer programming",
        "SQL",
        "Python (computer programming)",
        "ICT debugging tools",
        "use software design patterns",
    ]
    sample_uris = {label_to_skill[lbl]["uri"] for lbl in sample_labels}
    csv_scores: dict[str, tuple[float, int]] = {}
    for occ_uri in ict_occs:
        reqs = [r for r in ict_reqs if r["occupationUri"] == occ_uri]
        matched = [r for r in reqs if r["skillUri"] in sample_uris]
        if matched:
            csv_scores[ict_occs[occ_uri]["preferredLabel"]] = (
                sum(float(r["weight"]) for r in matched),
                len(matched),
            )
    top_csv = sorted(csv_scores.items(), key=lambda x: (-x[1][0], -x[1][1], x[0]))[:5]

    neo_rec = client.query(
        """
        MATCH (o:ICTOccupation)-[r:REQUIRES_SKILL]->(s:Skill)
        WHERE s.uri IN $uris
        RETURN o.preferredLabel AS occ, sum(r.weight) AS score, count(DISTINCT s) AS matched
        ORDER BY score DESC, matched DESC, occ ASC
        LIMIT 5
        """,
        {"uris": sorted(sample_uris)},
    )
    top_neo = [(r["occ"], (float(r["score"]), int(r["matched"]))) for r in neo_rec]
    s4_ok = top_neo == top_csv

    # Gap on software developer
    csv_owned = set(sd_csv_reqs) & sample_uris
    csv_missing = set(sd_csv_reqs) - sample_uris
    csv_cov = round(len(csv_owned) / len(sd_csv_reqs) * 100, 2)
    csv_wcov = round(sum(sd_csv_reqs[u] for u in csv_owned) / sum(sd_csv_reqs.values()) * 100, 2)
    neo_gap = client.query(
        """
        MATCH (o:Occupation {uri: $occ})-[r:REQUIRES_SKILL]->(s:Skill)
        WITH count(s) AS totalReq, sum(r.weight) AS totalW,
             sum(CASE WHEN s.uri IN $uris THEN 1 ELSE 0 END) AS owned,
             sum(CASE WHEN NOT (s.uri IN $uris) THEN 1 ELSE 0 END) AS missing,
             sum(CASE WHEN s.uri IN $uris THEN r.weight ELSE 0.0 END) AS ownedW
        RETURN owned, missing,
               round(toFloat(owned) / totalReq * 100, 2) AS cov,
               round(ownedW / totalW * 100, 2) AS wcov
        """,
        {"occ": sd_uri, "uris": sorted(sample_uris)},
    )[0]
    s5_ok = (
        neo_gap["owned"] == len(csv_owned)
        and neo_gap["missing"] == len(csv_missing)
        and neo_gap["cov"] == csv_cov
        and neo_gap["wcov"] == csv_wcov
    )

    # 6. Shortest path connectivity check
    net_uri = label_to_occ["ict network engineer"]["uri"]
    cyb_uri = label_to_occ["cyber incident responder"]["uri"]
    path_res = client.query(
        """
        MATCH (a:Occupation {uri: $a}), (b:Occupation {uri: $b})
        MATCH p = shortestPath((a)-[:REQUIRES_SKILL|RELATED_SKILL*1..6]-(b))
        RETURN [n IN nodes(p) | n.uri] AS uris, length(p) AS hops
        """,
        {"a": net_uri, "b": cyb_uri},
    )[0]
    bridge_skill_uri = path_res["uris"][1]
    net_skills = {r["skillUri"] for r in ict_reqs if r["occupationUri"] == net_uri}
    cyb_skills = {r["skillUri"] for r in ict_reqs if r["occupationUri"] == cyb_uri}
    s6_ok = (
        path_res["hops"] == 2
        and bridge_skill_uri in net_skills
        and bridge_skill_uri in cyb_skills
        and bridge_skill_uri in full_skills
        and net_uri in full_occs
    )

    all_ok = s1_ok and s2_ok and s3_ok and s4_ok and s5_ok and s6_ok
    return ClaimResult(
        claim_id="L2-FUNCTIONAL-CSV",
        claim="All 6 core Cypher scenarios match exact Python reference computations from ESCO CSVs.",
        verdict="VERIFIED" if all_ok else "NOT VERIFIED",
        evidence={
            "s1_exploration_match": s1_ok,
            "s2_reverse_lookup": {
                "ok": s2_ok,
                "neo": cp_neo,
                "csv_ict": len(cp_csv_ict),
                "csv_full": len(cp_csv_full),
            },
            "s3_shared_skills": {
                "ok": s3_ok,
                "sd_wd_neo": neo_sd_wd,
                "sd_wd_csv": csv_sd_wd,
                "ds_dba_neo": neo_ds_dba,
                "ds_dba_csv": csv_ds_dba,
            },
            "s4_recommendation_match": s4_ok,
            "s5_skill_gap": {"ok": s5_ok, "neo": neo_gap, "csv": {"cov": csv_cov, "wcov": csv_wcov}},
            "s6_shortest_path": {"ok": s6_ok, "hops": path_res["hops"], "bridge": ict_skills[bridge_skill_uri]["preferredLabel"]},
        },
    )


def ensure_gds_projections(client: Neo4jHttpClient) -> None:
    existing = {r["graphName"] for r in client.query("CALL gds.graph.list() YIELD graphName RETURN graphName")}
    if "ictBipartiteDir" not in existing:
        client.query(
            """
            CALL gds.graph.project(
              'ictBipartiteDir',
              ['ICTOccupation', 'ICTSkill'],
              {REQUIRES_SKILL: {orientation: 'NATURAL', properties: ['weight']}}
            ) YIELD graphName RETURN graphName
            """
        )
    if "ictOccMonopartite" not in existing:
        client.query(
            """
            MATCH (o1:ICTOccupation)-[r1:REQUIRES_SKILL]->(s:ICTSkill)<-[r2:REQUIRES_SKILL]-(o2:ICTOccupation)
            WHERE id(o1) < id(o2)
            WITH o1, o2, count(DISTINCT s) AS sharedCount, sum(r1.weight * r2.weight) AS weightedShared
            WITH gds.graph.project(
              'ictOccMonopartite',
              o1,
              o2,
              {relationshipProperties: {sharedCount: sharedCount, weightedShared: weightedShared, distance: 1.0 / toFloat(sharedCount)}},
              {undirectedRelationshipTypes: ['*']}
            ) AS g
            RETURN g.graphName
            """
        )


def verify_layer3_gds(client: Neo4jHttpClient) -> ClaimResult:
    ensure_gds_projections(client)

    occ_deg_mismatch = client.query(
        """
        MATCH (o:ICTOccupation)-[:REQUIRES_SKILL]->(s:ICTSkill)
        WITH o, count(DISTINCT s) AS cypherDeg
        WHERE toInteger(o.ictDegreeOut) <> cypherDeg OR o.ictDegreeOut IS NULL
        RETURN count(o) AS mismatches
        """
    )[0]["mismatches"]

    skill_deg_mismatch = client.query(
        """
        MATCH (s:ICTSkill)<-[:REQUIRES_SKILL]-(o:ICTOccupation)
        WITH s, count(DISTINCT o) AS cypherDeg
        WHERE toInteger(s.ictDegreeIn) <> cypherDeg OR s.ictDegreeIn IS NULL
        RETURN count(s) AS mismatches
        """
    )[0]["mismatches"]

    null_gds_props = client.query(
        """
        MATCH (o:ICTOccupation)
        WHERE o.ictOccBetweenness IS NULL OR o.ictOccCloseness IS NULL OR o.ictCommunityId IS NULL
        RETURN count(o) AS missing
        """
    )[0]["missing"]

    louvain_stats = client.query(
        """
        CALL gds.louvain.stats('ictOccMonopartite', {relationshipWeightProperty: 'weightedShared'})
        YIELD communityCount, modularity
        RETURN communityCount, round(modularity, 4) AS modularity
        """
    )[0]

    wcc_stats = client.query(
        "CALL gds.wcc.stats('ictOccMonopartite') YIELD componentCount RETURN componentCount"
    )[0]["componentCount"]

    gds_jaccard = client.query(
        """
        CALL gds.nodeSimilarity.stream('ictBipartiteDir', {topK: 5})
        YIELD node1, node2, similarity
        WITH gds.util.asNode(node1) AS o1, gds.util.asNode(node2) AS o2, similarity
        WHERE toLower(o1.preferredLabel) = 'software developer'
        RETURN o2.preferredLabel AS occ, round(similarity, 4) AS gdsSim
        ORDER BY gdsSim DESC, occ ASC
        """
    )
    cypher_jaccard = client.query(
        """
        MATCH (o1:ICTOccupation)-[:REQUIRES_SKILL]->(s1:ICTSkill)
        WHERE toLower(o1.preferredLabel) = 'software developer'
        WITH o1, collect(DISTINCT s1.uri) AS setA
        MATCH (o1)-[:REQUIRES_SKILL]->(shared:ICTSkill)<-[:REQUIRES_SKILL]-(o2:ICTOccupation)
        WHERE o1 <> o2
        WITH setA, o2, count(DISTINCT shared) AS inter
        MATCH (o2)-[:REQUIRES_SKILL]->(s2:ICTSkill)
        WITH o2.preferredLabel AS occ, inter, size(setA) AS sizeA, count(DISTINCT s2) AS sizeB
        RETURN occ, round(toFloat(inter) / (sizeA + sizeB - inter), 4) AS cypherSim
        ORDER BY cypherSim DESC, occ ASC
        LIMIT 5
        """
    )
    jaccard_match = gds_jaccard == [
        {"occ": r["occ"], "gdsSim": r["cypherSim"]} for r in cypher_jaccard
    ]

    ok = (
        occ_deg_mismatch == 0
        and skill_deg_mismatch == 0
        and null_gds_props == 0
        and wcc_stats == 1
        and jaccard_match
    )
    return ClaimResult(
        claim_id="L3-GDS-CONSISTENCY",
        claim="GDS Degree matches Cypher count() across all 97 ICT occupations & 1,158 skills, WCC=1, and GDS Jaccard matches Cypher top-5.",
        verdict="VERIFIED" if ok else "NOT VERIFIED",
        evidence={
            "occ_degree_mismatches": occ_deg_mismatch,
            "skill_degree_mismatches": skill_deg_mismatch,
            "null_gds_props": null_gds_props,
            "wcc_component_count": wcc_stats,
            "louvain": louvain_stats,
            "jaccard_top5_match": jaccard_match,
            "gds_jaccard_top5": gds_jaccard,
        },
    )


def evaluate_layer4_profiles(client: Neo4jHttpClient) -> tuple[ClaimResult, list[dict[str, Any]]]:
    profiles = [
        {
            "name": "Software Engineering",
            "skills": [
                "computer programming",
                "use software design patterns",
                "ICT debugging tools",
                "analyse software specifications",
                "integrated development environment software",
                "web services",
            ],
            "relevant_isco_prefixes": ("2512", "2513", "2514", "2511.15"),
            "target_occupation": "software developer",
            "transition_from": "software developer",
            "transition_to": "ICT system analyst",
        },
        {
            "name": "Web Development",
            "skills": [
                "JavaScript",
                "CSS",
                "use markup languages",
                "AJAX",
                "PHP",
                "web programming",
            ],
            "relevant_isco_prefixes": ("2513", "3514", "2512.5"),
            "target_occupation": "web developer",
            "transition_from": "web developer",
            "transition_to": "user interface developer",
        },
        {
            "name": "Data Science & Database",
            "skills": [
                "Python (computer programming)",
                "SQL",
                "query languages",
                "data engineering",
                "create data models",
                "machine learning",
            ],
            "relevant_isco_prefixes": ("2511.2", "2511.3", "2511.4", "2511.14", "2511.16", "2521"),
            "target_occupation": "data scientist",
            "transition_from": "data scientist",
            "transition_to": "database administrator",
        },
        {
            "name": "Network & Cyber Security",
            "skills": [
                "cyber security",
                "ICT network security risks",
                "implement a firewall",
                "computer forensics",
                "ICT encryption",
                "information security strategy",
            ],
            "relevant_isco_prefixes": ("2522", "2523", "2529", "351"),
            "target_occupation": "cyber incident responder",
            "transition_from": "ICT network engineer",
            "transition_to": "cyber incident responder",
        },
    ]

    profile_reports: list[dict[str, Any]] = []
    all_have_valid_metrics = True

    for prof in profiles:
        recs = client.query(
            """
            MATCH (u:Skill) WHERE u.preferredLabel IN $skills
            WITH collect(DISTINCT u.uri) AS userUris
            MATCH (o:ICTOccupation)-[rAll:REQUIRES_SKILL]->(sAll:Skill)
            WITH userUris, o, sum(rAll.weight) AS totalW
            MATCH (o)-[r:REQUIRES_SKILL]->(s:Skill)
            WHERE s.uri IN userUris
            WITH o, totalW, count(DISTINCT s) AS matched, sum(r.weight) AS score
            RETURN o.preferredLabel AS occupation,
                   o.code AS iscoCode,
                   matched,
                   score,
                   round(score / totalW * 100, 2) AS weightedCoveragePct
            ORDER BY score DESC, weightedCoveragePct DESC, matched DESC
            LIMIT 10
            """,
            {"skills": prof["skills"]},
        )

        prefixes = prof["relevant_isco_prefixes"]
        rel_at_5 = sum(1 for r in recs[:5] if r["iscoCode"].startswith(prefixes))
        rel_at_10 = sum(1 for r in recs[:10] if r["iscoCode"].startswith(prefixes))
        p_at_5 = round(rel_at_5 / 5.0, 2)
        p_at_10 = round(rel_at_10 / 10.0, 2)

        gap = client.query(
            """
            MATCH (u:Skill) WHERE u.preferredLabel IN $skills
            WITH collect(DISTINCT u.uri) AS userUris
            MATCH (o:ICTOccupation)-[r:REQUIRES_SKILL]->(s:Skill)
            WHERE toLower(o.preferredLabel) = toLower($target)
            WITH o, count(s) AS totalReq, sum(r.weight) AS totalW,
                 sum(CASE WHEN s.uri IN userUris THEN 1 ELSE 0 END) AS owned,
                 sum(CASE WHEN NOT (s.uri IN userUris) AND r.relationType = 'essential' THEN 1 ELSE 0 END) AS missingEssential,
                 sum(CASE WHEN NOT (s.uri IN userUris) AND r.relationType = 'optional' THEN 1 ELSE 0 END) AS missingOptional,
                 sum(CASE WHEN s.uri IN userUris THEN r.weight ELSE 0.0 END) AS ownedW
            RETURN o.preferredLabel AS targetOccupation,
                   totalReq,
                   owned,
                   missingEssential,
                   missingOptional,
                   round(toFloat(owned) / totalReq * 100, 2) AS skillCoveragePct,
                   round(ownedW / totalW * 100, 2) AS weightedCoveragePct
            """,
            {"skills": prof["skills"], "target": prof["target_occupation"]},
        )[0]

        path_res = client.query(
            """
            MATCH (a:ICTOccupation), (b:ICTOccupation)
            WHERE toLower(a.preferredLabel) = toLower($src)
              AND toLower(b.preferredLabel) = toLower($dst)
            CALL gds.shortestPath.dijkstra.stream('ictOccMonopartite', {
              sourceNode: a,
              targetNode: b,
              relationshipWeightProperty: 'distance'
            })
            YIELD totalCost, nodeIds
            RETURN [nid IN nodeIds | gds.util.asNode(nid).preferredLabel] AS path,
                   round(totalCost, 4) AS cost
            """,
            {"src": prof["transition_from"], "dst": prof["transition_to"]},
        )[0]

        if len(recs) < 10 or p_at_5 < 0.8 or gap["owned"] == 0 or len(path_res["path"]) < 2:
            all_have_valid_metrics = False

        profile_reports.append(
            {
                "profile": prof["name"],
                "input_skills": prof["skills"],
                "precision_at_5": p_at_5,
                "precision_at_10": p_at_10,
                "top5_recommendations": recs[:5],
                "target_gap_summary": gap,
                "career_transition_path": path_res,
            }
        )

    claim_res = ClaimResult(
        claim_id="L4-SCENARIO-EVAL",
        claim="All 4 Informatics test profiles achieve Precision@5 >= 0.80, valid Skill/Weighted Coverage, and connected GDS career paths.",
        verdict="VERIFIED" if all_have_valid_metrics else "NOT VERIFIED",
        evidence={
            "profiles": [
                {
                    "profile": p["profile"],
                    "precision_at_5": p["precision_at_5"],
                    "precision_at_10": p["precision_at_10"],
                    "target": p["target_gap_summary"]["targetOccupation"],
                    "skill_coverage_pct": p["target_gap_summary"]["skillCoveragePct"],
                    "weighted_coverage_pct": p["target_gap_summary"]["weightedCoveragePct"],
                    "career_path": p["career_transition_path"]["path"],
                }
                for p in profile_reports
            ]
        },
    )
    return claim_res, profile_reports


def write_markdown_report(path: Path, claims: list[ClaimResult], profiles: list[dict[str, Any]]) -> None:
    lines = [
        "# Hasil Pengujian Platform Neo4j & Evaluasi Tahap 5",
        "",
        "## Ringkasan Verifikasi (Falsifiable Claims)",
        "",
        "| ID | Klaim | Vonis |",
        "|---|---|---|",
    ]
    for c in claims:
        lines.append(f"| `{c.claim_id}` | {c.claim} | **{c.verdict}** |")

    lines.extend(["", "## Evaluasi Skenario Profil Mahasiswa Informatika", ""])
    lines.append("| Profil | Precision@5 | Precision@10 | Target Karier | Skill Coverage | Weighted Coverage | Jalur Karier GDS |")
    lines.append("|---|---:|---:|---|---:|---:|---|")
    for p in profiles:
        gap = p["target_gap_summary"]
        path_str = " -> ".join(p["career_transition_path"]["path"])
        lines.append(
            f"| {p['profile']} | {p['precision_at_5']:.2f} | {p['precision_at_10']:.2f} | "
            f"`{gap['targetOccupation']}` | {gap['skillCoveragePct']}% | {gap['weightedCoveragePct']}% | {path_str} |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify ESCO Career Graph directly on live Neo4j.")
    parser.add_argument("--url", default="http://localhost:7474", help="Neo4j HTTP base URL.")
    parser.add_argument("--user", default="neo4j", help="Neo4j username.")
    parser.add_argument("--password", default="password123", help="Neo4j password.")
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Root directory FP-ESCO-CareerGraph.",
    )
    args = parser.parse_args()

    client = Neo4jHttpClient(args.url, args.user, args.password)
    data_dir = args.base_dir / "data"
    results_dir = args.base_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    c1 = verify_layer1_integrity(client, data_dir)
    c2 = verify_layer2_functional(client, data_dir)
    c3 = verify_layer3_gds(client)
    c4, profile_reports = evaluate_layer4_profiles(client)
    claims = [c1, c2, c3, c4]

    payload = {
        "claims": [asdict(c) for c in claims],
        "profile_evaluations": profile_reports,
    }
    (results_dir / "tahap5_evaluation.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    write_markdown_report(results_dir / "tahap5_evaluation.md", claims, profile_reports)

    for c in claims:
        print(f"[{c.verdict}] {c.claim_id}: {c.claim}")
    if any(c.verdict != "VERIFIED" for c in claims):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
