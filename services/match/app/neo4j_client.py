"""Neo4j 知识图谱客户端"""
import logging
from contextlib import contextmanager
from neo4j import GraphDatabase

from .config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD

logger = logging.getLogger(__name__)


class Neo4jClient:
    """Neo4j 图数据库客户端，封装知识图谱操作"""

    def __init__(self):
        self._driver = None

    def connect(self):
        try:
            self._driver = GraphDatabase.driver(
                NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD)
            )
            self._driver.verify_connectivity()
            logger.info("Neo4j connected: %s", NEO4J_URI)
        except Exception as e:
            logger.error("Neo4j connection failed: %s", e)
            self._driver = None

    def close(self):
        if self._driver:
            self._driver.close()

    @property
    def is_connected(self) -> bool:
        return self._driver is not None

    @contextmanager
    def session(self):
        if not self._driver:
            raise RuntimeError("Neo4j not connected")
        s = self._driver.session()
        try:
            yield s
        finally:
            s.close()

    # ─── 查询方法 ───

    def get_all_architectures(self) -> list[dict]:
        """获取所有架构节点及其特征、关键词"""
        query = """
        MATCH (a:Architecture)
        OPTIONAL MATCH (a)-[:HAS_CHARACTERISTIC]->(c:Characteristic)
        OPTIONAL MATCH (a)-[:TAGGED_WITH]->(k:Keyword)
        RETURN a.id AS id, a.name AS name, a.description AS description,
               a.scale AS scale, a.complexity AS complexity, a.real_time AS real_time,
               collect(DISTINCT c.name) AS characteristics,
               collect(DISTINCT k.name) AS keywords
        ORDER BY a.id
        """
        with self.session() as s:
            result = s.run(query)
            return [dict(record) for record in result]

    def get_architecture_by_id(self, arch_id: str) -> dict | None:
        query = """
        MATCH (a:Architecture {id: $arch_id})
        OPTIONAL MATCH (a)-[:HAS_CHARACTERISTIC]->(c:Characteristic)
        OPTIONAL MATCH (a)-[:TAGGED_WITH]->(k:Keyword)
        OPTIONAL MATCH (a)-[:SUITABLE_FOR]->(sc:Scenario)
        RETURN a.id AS id, a.name AS name, a.description AS description,
               a.scale AS scale, a.complexity AS complexity, a.real_time AS real_time,
               collect(DISTINCT c.name) AS characteristics,
               collect(DISTINCT k.name) AS keywords,
               collect(DISTINCT {name: sc.name, description: sc.description}) AS scenarios
        """
        with self.session() as s:
            record = s.run(query, arch_id=arch_id).single()
            return dict(record) if record else None

    def search_by_keywords(self, keywords: list[str]) -> list[dict]:
        """根据关键词在图中搜索匹配的架构"""
        query = """
        MATCH (a:Architecture)-[:TAGGED_WITH]->(k:Keyword)
        WHERE k.name IN $keywords
        WITH a, count(k) AS matched_keywords
        OPTIONAL MATCH (a)-[:HAS_CHARACTERISTIC]->(c:Characteristic)
        OPTIONAL MATCH (a)-[:TAGGED_WITH]->(kw:Keyword)
        RETURN a.id AS id, a.name AS name, a.description AS description,
               a.scale AS scale, a.complexity AS complexity, a.real_time AS real_time,
               collect(DISTINCT c.name) AS characteristics,
               collect(DISTINCT kw.name) AS keywords,
               matched_keywords
        ORDER BY matched_keywords DESC
        """
        with self.session() as s:
            result = s.run(query, keywords=keywords)
            return [dict(record) for record in result]

    def get_related_architectures(self, arch_id: str) -> list[dict]:
        """获取某架构的相关架构（替代、可组合）"""
        query = """
        MATCH (a:Architecture {id: $arch_id})-[r:ALTERNATIVE_TO|COMBINES_WITH]-(b:Architecture)
        RETURN b.id AS id, b.name AS name, type(r) AS relation, r.reason AS reason
        """
        with self.session() as s:
            result = s.run(query, arch_id=arch_id)
            return [dict(record) for record in result]

    def get_knowledge_graph(self) -> dict:
        """获取完整知识图谱用于前端可视化"""
        nodes_query = """
        MATCH (n)
        WHERE n:Architecture OR n:Characteristic OR n:Keyword OR n:Scenario OR n:Metric
        RETURN id(n) AS neo4j_id, labels(n) AS labels, properties(n) AS props
        """
        rels_query = """
        MATCH (a)-[r]->(b)
        WHERE (a:Architecture OR a:Characteristic OR a:Keyword OR a:Scenario OR a:Metric)
          AND (b:Architecture OR b:Characteristic OR b:Keyword OR b:Scenario OR b:Metric)
        RETURN id(a) AS source, id(b) AS target, type(r) AS type, properties(r) AS props
        """
        with self.session() as s:
            nodes = [dict(r) for r in s.run(nodes_query)]
            rels = [dict(r) for r in s.run(rels_query)]
        return {"nodes": nodes, "relationships": rels}

    def add_architecture(self, arch: dict) -> str:
        """添加新架构到知识图谱（知识进化）"""
        query = """
        CREATE (a:Architecture {
            id: $id, name: $name, description: $description,
            scale: $scale, complexity: $complexity, real_time: $real_time
        })
        WITH a
        UNWIND $characteristics AS char_name
        MERGE (c:Characteristic {name: char_name})
        MERGE (a)-[:HAS_CHARACTERISTIC]->(c)
        WITH a
        UNWIND $keywords AS kw_name
        MERGE (k:Keyword {name: kw_name})
        MERGE (a)-[:TAGGED_WITH]->(k)
        RETURN a.id AS id
        """
        import uuid
        arch_id = f"arch_{uuid.uuid4().hex[:6]}"
        with self.session() as s:
            s.run(query,
                  id=arch_id,
                  name=arch["name"],
                  description=arch["description"],
                  scale=arch.get("scale", "medium"),
                  complexity=arch.get("complexity", "medium"),
                  real_time=arch.get("real_time", False),
                  characteristics=arch.get("characteristics", []),
                  keywords=arch.get("keywords", []))
        return arch_id


neo4j_client = Neo4jClient()
