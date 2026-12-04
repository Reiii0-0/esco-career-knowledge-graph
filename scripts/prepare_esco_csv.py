#!/usr/bin/env python3
"""Stage 1 (Knowledge Acquisition): Extract ISCOGroup/SkillGroup taxonomies and upward BFS BROADER_THAN hierarchies."""

from __future__ import annotations

import argparse
import csv
import io
import json
import zipfile
from pathlib import Path

DEFAULT_ZIP = Path("/home/rei/Downloads/Archives/ESCO dataset - v1.2.1 - classification - en - csv.zip")
ICT_PREFIXES = ("25", "35")


def clean_str(val: str | None, default: str = "") -> str:
    if val is None:
        return default
    cleaned = " ".join(val.replace("\r\n", " ").replace("\n", " ").split())
    return cleaned if cleaned else default


def read_zip_csv(zf: zipfile.ZipFile, filename: str) -> list[dict[str, str]]:
    with zf.open(filename) as raw:
        text_stream = io.TextIOWrapper(raw, encoding="utf-8", newline="")
        return list(csv.DictReader(text_stream))


def dedupe_by_uri(rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], int]:
    seen: set[str] = set()
    unique_rows: list[dict[str, str]] = []
    dup_count = 0
    for row in rows:
        uri = row["uri"]
        if uri in seen:
            dup_count += 1
            continue
        seen.add(uri)
        unique_rows.append(row)
    return unique_rows, dup_count


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract ESCO v1.2.1 ISCOGroup/SkillGroup and BROADER_THAN hierarchies.")
    parser.add_argument("--zip-path", type=Path, default=DEFAULT_ZIP, help="Path to ESCO v1.2.1 ZIP archive.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data",
        help="Output directory for cleaned CSVs.",
    )
    args = parser.parse_args()

    if not args.zip_path.is_file():
        raise FileNotFoundError(f"ESCO archive not found: {args.zip_path}")

    with zipfile.ZipFile(args.zip_path) as zf:
        raw_occs = read_zip_csv(zf, "occupations_en.csv")
        raw_occ_skills = read_zip_csv(zf, "occupationSkillRelations_en.csv")
        raw_occ_broader = read_zip_csv(zf, "broaderRelationsOccPillar_en.csv")
        raw_skill_broader = read_zip_csv(zf, "broaderRelationsSkillPillar_en.csv")
        raw_isco_groups = read_zip_csv(zf, "ISCOGroups_en.csv")
        raw_skill_groups = read_zip_csv(zf, "skillGroups_en.csv")

    ict_occ_uris = {
        clean_str(r["conceptUri"])
        for r in raw_occs
        if clean_str(r["iscoGroup"]).startswith(ICT_PREFIXES)
    }
    ict_skill_uris = {
        clean_str(r["skillUri"])
        for r in raw_occ_skills
        if clean_str(r["occupationUri"]) in ict_occ_uris
    }

    group_fields = ["uri", "code", "preferredLabel", "description"]
    full_isco_groups, dup_isco = dedupe_by_uri(
        [
            {
                "uri": clean_str(r["conceptUri"]),
                "code": clean_str(r["code"]),
                "preferredLabel": clean_str(r["preferredLabel"]),
                "description": clean_str(r["description"]),
            }
            for r in raw_isco_groups
        ]
    )
    full_skill_groups, dup_sg = dedupe_by_uri(
        [
            {
                "uri": clean_str(r["conceptUri"]),
                "code": clean_str(r["code"]),
                "preferredLabel": clean_str(r["preferredLabel"]),
                "description": clean_str(r["description"]),
            }
            for r in raw_skill_groups
        ]
    )

    broader_fields = ["conceptType", "conceptUri", "broaderType", "broaderUri", "sourcePillar"]
    full_occ_broader = [
        {
            "conceptType": clean_str(r["conceptType"]),
            "conceptUri": clean_str(r["conceptUri"]),
            "broaderType": clean_str(r["broaderType"]),
            "broaderUri": clean_str(r["broaderUri"]),
            "sourcePillar": "occ",
        }
        for r in raw_occ_broader
    ]
    full_skill_broader = [
        {
            "conceptType": clean_str(r["conceptType"]),
            "conceptUri": clean_str(r["conceptUri"]),
            "broaderType": clean_str(r["broaderType"]),
            "broaderUri": clean_str(r["broaderUri"]),
            "sourcePillar": "skill",
        }
        for r in raw_skill_broader
    ]

    full_dir = args.out_dir / "full"
    write_csv(full_dir / "isco_groups.csv", group_fields, full_isco_groups)
    write_csv(full_dir / "skill_groups.csv", group_fields, full_skill_groups)
    write_csv(full_dir / "broader_occ.csv", broader_fields, full_occ_broader)
    write_csv(full_dir / "broader_skill.csv", broader_fields, full_skill_broader)

    isco_uri_set = {r["uri"] for r in full_isco_groups}
    sg_uri_set = {r["uri"] for r in full_skill_groups}

    occ_parent_map: dict[str, list[dict[str, str]]] = {}
    for r in full_occ_broader:
        occ_parent_map.setdefault(r["conceptUri"], []).append(r)

    ict_occ_broader: list[dict[str, str]] = []
    seen_occ_edges: set[tuple[str, str]] = set()
    queue = list(ict_occ_uris)
    needed_isco_uris: set[str] = set()
    while queue:
        cur = queue.pop()
        for edge in occ_parent_map.get(cur, []):
            dst = edge["broaderUri"]
            if dst in ict_occ_uris or dst in isco_uri_set:
                key = (edge["conceptUri"], dst)
                if key not in seen_occ_edges:
                    seen_occ_edges.add(key)
                    ict_occ_broader.append(edge)
                    if dst in isco_uri_set:
                        needed_isco_uris.add(dst)
                    queue.append(dst)

    skill_parent_map: dict[str, list[dict[str, str]]] = {}
    for r in full_skill_broader:
        skill_parent_map.setdefault(r["conceptUri"], []).append(r)

    ict_skill_broader: list[dict[str, str]] = []
    seen_skill_edges: set[tuple[str, str]] = set()
    s_queue = list(ict_skill_uris)
    needed_sg_uris: set[str] = set()
    while s_queue:
        cur = s_queue.pop()
        for edge in skill_parent_map.get(cur, []):
            dst = edge["broaderUri"]
            if dst in ict_skill_uris or dst in sg_uri_set:
                key = (edge["conceptUri"], dst)
                if key not in seen_skill_edges:
                    seen_skill_edges.add(key)
                    ict_skill_broader.append(edge)
                    if dst in sg_uri_set:
                        needed_sg_uris.add(dst)
                    s_queue.append(dst)

    ict_dir = args.out_dir / "ict"
    write_csv(
        ict_dir / "isco_groups.csv",
        group_fields,
        [r for r in full_isco_groups if r["uri"] in needed_isco_uris],
    )
    write_csv(
        ict_dir / "skill_groups.csv",
        group_fields,
        [r for r in full_skill_groups if r["uri"] in needed_sg_uris],
    )
    write_csv(ict_dir / "broader_occ.csv", broader_fields, ict_occ_broader)
    write_csv(ict_dir / "broader_skill.csv", broader_fields, ict_skill_broader)

    summary = {
        "isco_groups_duplicates_removed": dup_isco,
        "skill_groups_duplicates_removed": dup_sg,
        "full_isco_groups": len(full_isco_groups),
        "full_skill_groups": len(full_skill_groups),
        "full_broader_occ": len(full_occ_broader),
        "full_broader_skill": len(full_skill_broader),
        "ict_isco_groups": len(needed_isco_uris),
        "ict_skill_groups": len(needed_sg_uris),
        "ict_broader_occ": len(ict_occ_broader),
        "ict_broader_skill": len(ict_skill_broader),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
