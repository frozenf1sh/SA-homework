#!/usr/bin/env python3
"""
Neo4j 知识图谱初始化脚本
读取 neo4j_init.cypher 并执行，将种子数据导入 Neo4j
"""
import os
import sys
import time
from pathlib import Path

from neo4j import GraphDatabase

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "sa_password_2026")

CYPHER_FILE = Path(__file__).parent.parent / "knowledge_base" / "neo4j_init.cypher"


def wait_for_neo4j(driver, max_retries=30, delay=2):
    """等待 Neo4j 就绪"""
    for i in range(max_retries):
        try:
            driver.verify_connectivity()
            print(f"✓ Neo4j 已就绪 (尝试 {i+1}/{max_retries})")
            return True
        except Exception:
            print(f"  等待 Neo4j 启动... ({i+1}/{max_retries})")
            time.sleep(delay)
    return False


def run_cypher_file(driver, filepath: Path):
    """读取并执行 Cypher 文件"""
    content = filepath.read_text(encoding="utf-8")

    # 按分号分割语句，过滤注释和空语句
    statements = []
    for stmt in content.split(";"):
        lines = []
        for line in stmt.strip().split("\n"):
            stripped = line.strip()
            if stripped and not stripped.startswith("//"):
                lines.append(line)
        cleaned = "\n".join(lines).strip()
        if cleaned:
            statements.append(cleaned)

    print(f"共解析出 {len(statements)} 条 Cypher 语句")

    with driver.session() as session:
        for i, stmt in enumerate(statements, 1):
            try:
                session.run(stmt)
                first_line = stmt.split("\n")[0][:80]
                print(f"  [{i}/{len(statements)}] ✓ {first_line}...")
            except Exception as e:
                print(f"  [{i}/{len(statements)}] ✗ 失败: {e}")
                print(f"    语句: {stmt[:120]}...")

    # 验证
    with driver.session() as session:
        arch_count = session.run("MATCH (a:Architecture) RETURN count(a) AS c").single()["c"]
        char_count = session.run("MATCH (c:Characteristic) RETURN count(c) AS c").single()["c"]
        kw_count = session.run("MATCH (k:Keyword) RETURN count(k) AS c").single()["c"]
        sc_count = session.run("MATCH (s:Scenario) RETURN count(s) AS c").single()["c"]
        rel_count = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]

    print(f"\n✓ 知识图谱初始化完成:")
    print(f"  架构节点: {arch_count}")
    print(f"  特征节点: {char_count}")
    print(f"  关键词节点: {kw_count}")
    print(f"  场景节点: {sc_count}")
    print(f"  关系总数: {rel_count}")


def main():
    if not CYPHER_FILE.exists():
        print(f"✗ Cypher 文件不存在: {CYPHER_FILE}")
        sys.exit(1)

    print(f"连接 Neo4j: {NEO4J_URI}")
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    if not wait_for_neo4j(driver):
        print("✗ Neo4j 启动超时")
        sys.exit(1)

    run_cypher_file(driver, CYPHER_FILE)
    driver.close()
    print("\n完成!")


if __name__ == "__main__":
    main()
