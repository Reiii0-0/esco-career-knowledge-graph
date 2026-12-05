// ============================================================================
// Tahap 4: Eksperimen 8 Algoritma & Metrik Neo4j Graph Data Science (GDS)
// Fokus: Subgraf ICT (97 :ICTOccupation, 1.158 :ICTSkill, 5.959 REQUIRES_SKILL)
// Pembanding Skala: Graf ESCO Penuh (3.039 :Occupation, 13.939 :Skill, 126.051 relasi)
// ============================================================================

// 0. Bersihkan proyeksi graf GDS jika sudah ada
CALL gds.graph.drop('ictBipartiteDir', false) YIELD graphName AS dropped1;
CALL gds.graph.drop('ictBipartiteUndir', false) YIELD graphName AS dropped2;
CALL gds.graph.drop('ictOccMonopartite', false) YIELD graphName AS dropped3;
CALL gds.graph.drop('ictSkillMonopartite', false) YIELD graphName AS dropped4;
CALL gds.graph.drop('fullBipartiteDir', false) YIELD graphName AS dropped5;

// ----------------------------------------------------------------------------
// 1. PEMBENTUKAN PROYEKSI GRAF (Bipartit vs Monopartit)
// ----------------------------------------------------------------------------

// 1A. Proyeksi Bipartit ICT Berarah (NATURAL)
CALL gds.graph.project(
  'ictBipartiteDir',
  ['ICTOccupation', 'ICTSkill'],
  {
    REQUIRES_SKILL: {
      orientation: 'NATURAL',
      properties: ['weight']
    }
  }
) YIELD graphName, nodeCount, relationshipCount;

// 1B. Proyeksi Bipartit ICT Tak Berarah (UNDIRECTED)
CALL gds.graph.project(
  'ictBipartiteUndir',
  ['ICTOccupation', 'ICTSkill'],
  {
    REQUIRES_SKILL: {
      orientation: 'UNDIRECTED',
      properties: ['weight']
    }
  }
) YIELD graphName, nodeCount, relationshipCount;

// 1C. Proyeksi Monopartit Pekerjaan ICT (sharedCount >= 1 -> 1 komponen terhubung)
MATCH (o1:ICTOccupation)-[r1:REQUIRES_SKILL]->(s:ICTSkill)<-[r2:REQUIRES_SKILL]-(o2:ICTOccupation)
WHERE id(o1) < id(o2)
WITH o1, o2,
     count(DISTINCT s) AS sharedCount,
     sum(r1.weight * r2.weight) AS weightedShared
WITH gds.graph.project(
  'ictOccMonopartite',
  o1,
  o2,
  {
    relationshipProperties: {
      sharedCount: sharedCount,
      weightedShared: weightedShared,
      distance: 1.0 / toFloat(sharedCount)
    }
  },
  {undirectedRelationshipTypes: ['*']}
) AS g
RETURN g.graphName AS graphName, g.nodeCount AS nodeCount, g.relationshipCount AS relationshipCount;

// 1D. Proyeksi Monopartit Keterampilan ICT (ko-okurensi >= 2 pekerjaan ICT)
MATCH (s1:ICTSkill)<-[:REQUIRES_SKILL]-(o:ICTOccupation)-[:REQUIRES_SKILL]->(s2:ICTSkill)
WHERE id(s1) < id(s2)
WITH s1, s2, count(DISTINCT o) AS coOccurCount
WHERE coOccurCount >= 2
WITH gds.graph.project(
  'ictSkillMonopartite',
  s1,
  s2,
  {relationshipProperties: {coOccurCount: coOccurCount}},
  {undirectedRelationshipTypes: ['*']}
) AS g
RETURN g.graphName AS graphName, g.nodeCount AS nodeCount, g.relationshipCount AS relationshipCount;

// 1E. Proyeksi Bipartit ESCO Penuh (pembanding skala)
CALL gds.graph.project(
  'fullBipartiteDir',
  ['Occupation', 'Skill'],
  {
    REQUIRES_SKILL: {
      orientation: 'NATURAL',
      properties: ['weight']
    }
  }
) YIELD graphName, nodeCount, relationshipCount;

// ----------------------------------------------------------------------------
// 2. METRIK 1: DEGREE CENTRALITY (Bipartit NATURAL & REVERSE)
// ----------------------------------------------------------------------------
CALL gds.degree.write('ictBipartiteDir', {orientation: 'NATURAL', writeProperty: 'ictDegreeOut'})
YIELD nodePropertiesWritten AS degOccWritten;

CALL gds.degree.write('ictBipartiteDir', {orientation: 'REVERSE', writeProperty: 'ictDegreeIn'})
YIELD nodePropertiesWritten AS degSkillWritten;

CALL gds.degree.write('ictBipartiteDir', {orientation: 'REVERSE', relationshipWeightProperty: 'weight', writeProperty: 'ictWeightedReach'})
YIELD nodePropertiesWritten AS degSkillWeightWritten;

// Top 15 keterampilan ICT dengan jangkauan profesi terluas
MATCH (s:ICTSkill)
RETURN s.preferredLabel AS skill,
       s.skillType AS skillType,
       toInteger(s.ictDegreeIn) AS occCount,
       round(s.ictWeightedReach, 1) AS weightedReach
ORDER BY occCount DESC, weightedReach DESC, skill ASC
LIMIT 15;

// Top 10 pekerjaan ICT dengan kebutuhan kompetensi terbanyak
MATCH (o:ICTOccupation)
RETURN o.preferredLabel AS occupation,
       o.code AS iscoCode,
       toInteger(o.ictDegreeOut) AS requiredSkillsCount
ORDER BY requiredSkillsCount DESC, occupation ASC
LIMIT 10;

// Pembanding skala penuh: Top 10 skill paling banyak dipakai di seluruh 3.039 pekerjaan
CALL gds.degree.stream('fullBipartiteDir', {orientation: 'REVERSE'})
YIELD nodeId, score
WITH gds.util.asNode(nodeId) AS n, score
WHERE n:Skill AND score > 0
RETURN n.preferredLabel AS skillFullScale,
       n.skillType AS skillType,
       toInteger(score) AS fullOccCount
ORDER BY fullOccCount DESC, skillFullScale ASC
LIMIT 10;

// ----------------------------------------------------------------------------
// 3. METRIK 2 & 3: BETWEENNESS & CLOSENESS CENTRALITY (Monopartit)
// ----------------------------------------------------------------------------
CALL gds.wcc.stats('ictOccMonopartite')
YIELD componentCount AS occComponentCount
RETURN occComponentCount;

CALL gds.betweenness.write('ictOccMonopartite', {writeProperty: 'ictOccBetweenness'})
YIELD nodePropertiesWritten AS occBetwWritten;

CALL gds.closeness.write('ictOccMonopartite', {writeProperty: 'ictOccCloseness'})
YIELD nodePropertiesWritten AS occCloseWritten;

CALL gds.betweenness.write('ictSkillMonopartite', {writeProperty: 'ictSkillBetweenness'})
YIELD nodePropertiesWritten AS skillBetwWritten;

// Top 10 pekerjaan jembatan (Betweenness) & kedekatan rata-rata (Closeness)
MATCH (o:ICTOccupation)
RETURN o.preferredLabel AS occupation,
       o.code AS iscoCode,
       round(o.ictOccBetweenness, 2) AS betweenness,
       round(o.ictOccCloseness, 4) AS closeness
ORDER BY betweenness DESC, closeness DESC
LIMIT 10;

// Top 10 keterampilan jembatan antarrumpun ICT (Betweenness pada Skill -- Skill)
MATCH (s:ICTSkill)
WHERE s.ictSkillBetweenness IS NOT NULL
RETURN s.preferredLabel AS bridgeSkill,
       s.skillType AS skillType,
       toInteger(s.ictDegreeIn) AS occCount,
       round(s.ictSkillBetweenness, 2) AS betweenness
ORDER BY betweenness DESC
LIMIT 10;

// ----------------------------------------------------------------------------
// 4. METRIK 4: PAGERANK (Bipartit Berbobot & Monopartit Skill)
// ----------------------------------------------------------------------------
CALL gds.pageRank.write('ictBipartiteUndir', {
  relationshipWeightProperty: 'weight',
  dampingFactor: 0.85,
  maxIterations: 20,
  writeProperty: 'ictPageRank'
}) YIELD nodePropertiesWritten AS prBipartiteWritten;

CALL gds.pageRank.write('ictSkillMonopartite', {
  relationshipWeightProperty: 'coOccurCount',
  dampingFactor: 0.85,
  maxIterations: 20,
  writeProperty: 'ictSkillPageRank'
}) YIELD nodePropertiesWritten AS prSkillWritten;

MATCH (s:ICTSkill)
RETURN s.preferredLabel AS skill,
       s.skillType AS skillType,
       toInteger(s.ictDegreeIn) AS occCount,
       round(s.ictPageRank, 4) AS bipartitePageRank,
       round(coalesce(s.ictSkillPageRank, 0.0), 4) AS monopartitePageRank
ORDER BY bipartitePageRank DESC
LIMIT 15;

// ----------------------------------------------------------------------------
// 5. METRIK 5: GRAPH DENSITY (Bipartit ICT vs Monopartit ICT vs Bipartit Penuh)
// ----------------------------------------------------------------------------
CALL gds.graph.list('ictOccMonopartite')
YIELD nodeCount AS monoOccNodes, relationshipCount AS monoOccStoredEdges
WITH monoOccNodes, monoOccStoredEdges, monoOccStoredEdges / 2 AS monoOccUniquePairs
MATCH (io:ICTOccupation) WITH monoOccNodes, monoOccUniquePairs, count(io) AS ictOccN
MATCH (is:ICTSkill) WITH monoOccNodes, monoOccUniquePairs, ictOccN, count(is) AS ictSkillN
MATCH (:ICTOccupation)-[ir:REQUIRES_SKILL]->(:ICTSkill)
WITH monoOccNodes, monoOccUniquePairs, ictOccN, ictSkillN, count(ir) AS ictBiEdges
MATCH (fo:Occupation) WITH monoOccNodes, monoOccUniquePairs, ictOccN, ictSkillN, ictBiEdges, count(fo) AS fullOccN
MATCH (fs:Skill) WITH monoOccNodes, monoOccUniquePairs, ictOccN, ictSkillN, ictBiEdges, fullOccN, count(fs) AS fullSkillN
MATCH (:Occupation)-[fr:REQUIRES_SKILL]->(:Skill)
RETURN ictOccN,
       ictSkillN,
       ictBiEdges,
       round(toFloat(ictBiEdges) / (ictOccN * ictSkillN), 4) AS densityBipartiteICT,
       monoOccUniquePairs AS monoOccUndirectedPairs,
       round(toFloat(2 * monoOccUniquePairs) / (monoOccNodes * (monoOccNodes - 1)), 4) AS densityMonopartiteOccICT,
       fullOccN,
       fullSkillN,
       count(fr) AS fullBiEdges,
       round(toFloat(count(fr)) / (fullOccN * fullSkillN), 4) AS densityBipartiteFull;

// ----------------------------------------------------------------------------
// 6. METRIK 6: LOUVAIN COMMUNITY DETECTION (Monopartit Pekerjaan ICT)
// ----------------------------------------------------------------------------
CALL gds.louvain.write('ictOccMonopartite', {
  relationshipWeightProperty: 'weightedShared',
  writeProperty: 'ictCommunityId',
  includeIntermediateCommunities: false
}) YIELD communityCount, modularity, modularities;

MATCH (o:ICTOccupation)
WHERE o.ictCommunityId IS NOT NULL
WITH o.ictCommunityId AS communityId,
     count(o) AS memberCount,
     collect(o.preferredLabel)[0..8] AS sampleMembers
RETURN communityId,
       memberCount,
       sampleMembers
ORDER BY memberCount DESC;

// ----------------------------------------------------------------------------
// 7. METRIK 7: NODE SIMILARITY / JACCARD (Bipartit ICT)
// ----------------------------------------------------------------------------

// 7A. Top 10 pasangan pekerjaan ICT paling mirip (Jaccard unweighted)
CALL gds.nodeSimilarity.stream('ictBipartiteDir', {topK: 3, similarityCutoff: 0.4})
YIELD node1, node2, similarity
WITH gds.util.asNode(node1) AS o1, gds.util.asNode(node2) AS o2, similarity
WHERE o1.uri < o2.uri
RETURN o1.preferredLabel AS occupationA,
       o2.preferredLabel AS occupationB,
       round(similarity, 4) AS jaccardSimilarity
ORDER BY jaccardSimilarity DESC
LIMIT 10;

// 7B. Top 5 pekerjaan paling mirip dengan 'software developer' (Jaccard vs Weighted)
CALL gds.nodeSimilarity.stream('ictBipartiteDir', {topK: 10})
YIELD node1, node2, similarity
WITH gds.util.asNode(node1) AS o1, gds.util.asNode(node2) AS o2, similarity
WHERE toLower(o1.preferredLabel) = 'software developer'
RETURN o1.preferredLabel AS sourceOccupation,
       o2.preferredLabel AS similarOccupation,
       o2.code AS iscoCode,
       round(similarity, 4) AS gdsJaccardSimilarity
ORDER BY gdsJaccardSimilarity DESC
LIMIT 5;

// ----------------------------------------------------------------------------
// 8. METRIK 8: SHORTEST PATH (GDS Dijkstra pada Bipartit & Monopartit)
// ----------------------------------------------------------------------------

// 8A. Jalur konseptual pada graf bipartit tak berarah: ICT network engineer -> cyber incident responder
MATCH (src:ICTOccupation), (dst:ICTOccupation)
WHERE toLower(src.preferredLabel) = 'ict network engineer'
  AND toLower(dst.preferredLabel) = 'cyber incident responder'
CALL gds.shortestPath.dijkstra.stream('ictBipartiteUndir', {
  sourceNode: src,
  targetNode: dst
})
YIELD index, totalCost, nodeIds
RETURN [nid IN nodeIds | labels(gds.util.asNode(nid))[0] + ': ' + gds.util.asNode(nid).preferredLabel] AS bipartitePath,
       toInteger(totalCost) AS hops;

// 8B. Jalur berbobot jarak antarpekerjaan (distance = 1/sharedCount): software developer -> data scientist
MATCH (src:ICTOccupation), (dst:ICTOccupation)
WHERE toLower(src.preferredLabel) = 'software developer'
  AND toLower(dst.preferredLabel) = 'data scientist'
CALL gds.shortestPath.dijkstra.stream('ictOccMonopartite', {
  sourceNode: src,
  targetNode: dst,
  relationshipWeightProperty: 'distance'
})
YIELD index, totalCost, nodeIds, costs
RETURN [nid IN nodeIds | gds.util.asNode(nid).preferredLabel] AS occupationTransitionPath,
       round(totalCost, 4) AS totalInverseSharedDistance;
