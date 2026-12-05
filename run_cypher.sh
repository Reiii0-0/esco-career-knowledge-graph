#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
CYPHER_FILE="${1:-}"
CONTAINER="${NEO4J_CONTAINER:-neo4j_fp_esco}"
NEO4J_USER="${NEO4J_USER:-neo4j}"
NEO4J_PASSWORD="${NEO4J_PASSWORD:-password123}"

if [[ -z "$CYPHER_FILE" ]]; then
  echo "Pemakaian: $0 <path-file.cypher>" >&2
  exit 1
fi

if [[ ! -r "$CYPHER_FILE" ]]; then
  echo "Berkas tidak ditemukan: $CYPHER_FILE" >&2
  exit 1
fi

echo "=== Menjalankan $(basename "$CYPHER_FILE") pada $CONTAINER ==="
docker exec -i "$CONTAINER" cypher-shell -u "$NEO4J_USER" -p "$NEO4J_PASSWORD" --format plain < "$CYPHER_FILE"
