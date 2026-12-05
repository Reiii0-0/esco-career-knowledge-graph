// ============================================================================
// Tahap 2: Verifikasi Integritas Hasil Impor Neo4j
// ============================================================================

// 1. Ringkasan jumlah simpul
MATCH (o:Occupation) WITH count(o) AS totalOcc
MATCH (io:ICTOccupation) WITH totalOcc, count(io) AS ictOcc
MATCH (s:Skill) WITH totalOcc, ictOcc, count(s) AS totalSkill
MATCH (is:ICTSkill) WITH totalOcc, ictOcc, totalSkill, count(is) AS ictSkill
MATCH (ig:ISCOGroup) WITH totalOcc, ictOcc, totalSkill, ictSkill, count(ig) AS iscoGroup
MATCH (sg:SkillGroup)
RETURN totalOcc, ictOcc, totalSkill, ictSkill, iscoGroup, count(sg) AS skillGroup;

// 2. Ringkasan jumlah relasi REQUIRES_SKILL (penuh vs ICT)
MATCH (:Occupation)-[r:REQUIRES_SKILL]->(:Skill)
WITH count(r) AS totalReq,
     sum(CASE WHEN r.relationType = 'essential' THEN 1 ELSE 0 END) AS fullEssential,
     sum(CASE WHEN r.relationType = 'optional' THEN 1 ELSE 0 END) AS fullOptional
MATCH (:ICTOccupation)-[ir:REQUIRES_SKILL]->(:ICTSkill)
RETURN totalReq,
       fullEssential,
       fullOptional,
       count(ir) AS ictReq,
       sum(CASE WHEN ir.relationType = 'essential' THEN 1 ELSE 0 END) AS ictEssential,
       sum(CASE WHEN ir.relationType = 'optional' THEN 1 ELSE 0 END) AS ictOptional;

// 3. Ringkasan relasi RELATED_SKILL dan BROADER_THAN
MATCH ()-[rs:RELATED_SKILL]->() WITH count(rs) AS relatedSkill
MATCH ()-[bo:BROADER_THAN {sourcePillar: 'occ'}]->() WITH relatedSkill, count(bo) AS broaderOcc
MATCH ()-[bs:BROADER_THAN {sourcePillar: 'skill'}]->()
RETURN relatedSkill, broaderOcc, count(bs) AS broaderSkill;

// 4. Pemeriksaan anomali bobot REQUIRES_SKILL (harus 0 baris)
MATCH ()-[r:REQUIRES_SKILL]->()
WHERE r.weight IS NULL OR NOT r.weight IN [0.5, 1.0]
RETURN count(r) AS invalidWeightCount;
