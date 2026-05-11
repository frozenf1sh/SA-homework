// Neo4j 知识图谱初始化脚本 — 每条语句以分号结尾

// 清空旧数据
MATCH (n) DETACH DELETE n;

// 1. 创建架构节点
CREATE (:Architecture {id:"arch_001", name:"单体架构", description:"所有功能集中在一个应用中，开发、部署简单。适合小型项目和初创项目。", scale:"small", complexity:"low", real_time:false});
CREATE (:Architecture {id:"arch_002", name:"MVC架构", description:"模型-视图-控制器分离模式，适合Web应用开发，分层清晰。", scale:"small", complexity:"medium", real_time:false});
CREATE (:Architecture {id:"arch_003", name:"微服务架构", description:"将应用拆分为多个独立服务，每个服务可独立开发、部署和扩展。适合大型复杂系统。", scale:"large", complexity:"high", real_time:false});
CREATE (:Architecture {id:"arch_004", name:"事件驱动架构", description:"基于事件的异步处理模式，适合需要高并发和实时响应的系统。", scale:"medium", complexity:"medium", real_time:true});
CREATE (:Architecture {id:"arch_005", name:"分层架构", description:"将系统分为表示层、业务逻辑层、数据访问层，职责明确，易于维护。", scale:"medium", complexity:"medium", real_time:false});
CREATE (:Architecture {id:"arch_006", name:"CQRS架构", description:"命令查询职责分离模式，将读操作和写操作分离，适合复杂业务场景。", scale:"medium", complexity:"high", real_time:false});
CREATE (:Architecture {id:"arch_007", name:"Serverless架构", description:"无服务器架构，无需管理服务器，按需执行，适合间歇性负载。", scale:"small", complexity:"low", real_time:false});
CREATE (:Architecture {id:"arch_008", name:"云原生架构", description:"基于容器和编排技术的架构，适合现代化云部署，具有高可移植性。", scale:"large", complexity:"high", real_time:false});
CREATE (:Architecture {id:"arch_009", name:"DDD领域驱动设计", description:"以业务领域为核心的设计方法，适合复杂业务逻辑的系统。", scale:"medium", complexity:"high", real_time:false});
CREATE (:Architecture {id:"arch_010", name:"响应式架构", description:"基于响应式编程的架构，强调异步非阻塞和事件驱动。", scale:"medium", complexity:"high", real_time:true});

// 2. 特征节点 + 关系
MATCH (a:Architecture {id:"arch_001"}) FOREACH (c IN ["简单","快速开发","易于部署","测试方便"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_002"}) FOREACH (c IN ["分层清晰","易于维护","耦合度低","适合团队开发"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_003"}) FOREACH (c IN ["高可用","可扩展","独立部署","技术多样性"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_004"}) FOREACH (c IN ["高并发","实时响应","松耦合","高吞吐量"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_005"}) FOREACH (c IN ["职责分离","易于测试","可维护","可扩展"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_006"}) FOREACH (c IN ["读写分离","性能优化","复杂业务","高一致性"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_007"}) FOREACH (c IN ["无需管理服务器","成本优化","自动扩展","按需执行"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_008"}) FOREACH (c IN ["容器化","云部署","高可移植","自动化"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_009"}) FOREACH (c IN ["领域建模","业务聚焦","复杂逻辑","团队协作"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));
MATCH (a:Architecture {id:"arch_010"}) FOREACH (c IN ["异步","非阻塞","弹性","消息驱动"] | MERGE (ch:Characteristic {name:c}) MERGE (a)-[:HAS_CHARACTERISTIC]->(ch));

// 3. 关键词节点 + 关系
MATCH (a:Architecture {id:"arch_001"}) FOREACH (k IN ["简单","小型","快速","基础"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_002"}) FOREACH (k IN ["web","mvc","分层","web应用"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_003"}) FOREACH (k IN ["微服务","分布式","高可用","大规模","可扩展"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_004"}) FOREACH (k IN ["实时","realtime","事件驱动","异步","高并发","流处理"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_005"}) FOREACH (k IN ["分层","企业","业务逻辑","数据访问"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_006"}) FOREACH (k IN ["cqrs","读写分离","复杂业务","高一致性"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_007"}) FOREACH (k IN ["serverless","无服务器","云函数","按需","成本优化"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_008"}) FOREACH (k IN ["云原生","容器化","kubernetes","docker","云"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_009"}) FOREACH (k IN ["ddd","领域驱动","复杂业务","领域建模"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));
MATCH (a:Architecture {id:"arch_010"}) FOREACH (k IN ["响应式","reactive","异步","非阻塞","消息驱动"] | MERGE (kw:Keyword {name:k}) MERGE (a)-[:TAGGED_WITH]->(kw));

// 4. 场景节点
CREATE (:Scenario {name:"个人博客", description:"简单的个人博客或展示网站"});
CREATE (:Scenario {name:"企业官网", description:"中小企业官方网站，含CMS"});
CREATE (:Scenario {name:"电商平台", description:"大型电商平台，支持高并发下单"});
CREATE (:Scenario {name:"即时通讯", description:"支持万人在线的IM系统"});
CREATE (:Scenario {name:"ERP系统", description:"企业资源管理系统"});
CREATE (:Scenario {name:"金融交易", description:"高频交易或支付系统"});
CREATE (:Scenario {name:"物联网平台", description:"设备数据采集与监控"});
CREATE (:Scenario {name:"内容管理", description:"大型内容管理与发布平台"});
CREATE (:Scenario {name:"AI推理服务", description:"机器学习模型推理API"});
CREATE (:Scenario {name:"实时数据分析", description:"流式数据实时处理与可视化"});

// 5. 场景关联
MATCH (a:Architecture {id:"arch_001"}), (s:Scenario {name:"个人博客"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_001"}), (s:Scenario {name:"企业官网"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_002"}), (s:Scenario {name:"企业官网"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_002"}), (s:Scenario {name:"内容管理"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_003"}), (s:Scenario {name:"电商平台"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_003"}), (s:Scenario {name:"ERP系统"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_004"}), (s:Scenario {name:"即时通讯"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_004"}), (s:Scenario {name:"实时数据分析"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_004"}), (s:Scenario {name:"物联网平台"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_005"}), (s:Scenario {name:"ERP系统"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_005"}), (s:Scenario {name:"内容管理"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_006"}), (s:Scenario {name:"金融交易"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_006"}), (s:Scenario {name:"电商平台"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_007"}), (s:Scenario {name:"AI推理服务"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_007"}), (s:Scenario {name:"个人博客"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_008"}), (s:Scenario {name:"电商平台"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_008"}), (s:Scenario {name:"AI推理服务"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_009"}), (s:Scenario {name:"ERP系统"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_009"}), (s:Scenario {name:"金融交易"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_010"}), (s:Scenario {name:"即时通讯"}) CREATE (a)-[:SUITABLE_FOR]->(s);
MATCH (a:Architecture {id:"arch_010"}), (s:Scenario {name:"物联网平台"}) CREATE (a)-[:SUITABLE_FOR]->(s);

// 6. 评估指标节点
CREATE (:Metric {name:"可扩展性", description:"系统处理负载增长的能力"});
CREATE (:Metric {name:"可靠性", description:"系统在预期条件下持续运行的能力"});
CREATE (:Metric {name:"可用性", description:"系统在任意时刻可用的时间比例"});
CREATE (:Metric {name:"可维护性", description:"系统易于维护和更新的能力"});
CREATE (:Metric {name:"性能", description:"系统响应速度和处理能力"});

// 7. 架构间关系：替代
MATCH (a:Architecture {id:"arch_003"}), (b:Architecture {id:"arch_008"}) CREATE (a)-[:ALTERNATIVE_TO {reason:"云原生是微服务的部署演进"}]->(b);
MATCH (a:Architecture {id:"arch_001"}), (b:Architecture {id:"arch_002"}) CREATE (a)-[:ALTERNATIVE_TO {reason:"MVC是单体架构的结构化改进"}]->(b);
MATCH (a:Architecture {id:"arch_004"}), (b:Architecture {id:"arch_010"}) CREATE (a)-[:ALTERNATIVE_TO {reason:"响应式架构是事件驱动的编程范式实现"}]->(b);
MATCH (a:Architecture {id:"arch_005"}), (b:Architecture {id:"arch_002"}) CREATE (a)-[:ALTERNATIVE_TO {reason:"MVC是分层架构在Web领域的具体化"}]->(b);

// 8. 架构间关系：组合
MATCH (a:Architecture {id:"arch_003"}), (b:Architecture {id:"arch_004"}) CREATE (a)-[:COMBINES_WITH {reason:"微服务间可通过事件驱动实现异步通信"}]->(b);
MATCH (a:Architecture {id:"arch_003"}), (b:Architecture {id:"arch_009"}) CREATE (a)-[:COMBINES_WITH {reason:"DDD可指导微服务的边界划分"}]->(b);
MATCH (a:Architecture {id:"arch_003"}), (b:Architecture {id:"arch_006"}) CREATE (a)-[:COMBINES_WITH {reason:"每个微服务内部可采用CQRS模式"}]->(b);
MATCH (a:Architecture {id:"arch_008"}), (b:Architecture {id:"arch_003"}) CREATE (a)-[:COMBINES_WITH {reason:"云原生提供微服务的容器化部署基础"}]->(b);
MATCH (a:Architecture {id:"arch_004"}), (b:Architecture {id:"arch_006"}) CREATE (a)-[:COMBINES_WITH {reason:"事件驱动可作为CQRS中读写同步的机制"}]->(b);
