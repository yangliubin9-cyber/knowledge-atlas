# 架构说明 — knowledge-atlas

> TODO(bootstrap)：components / data-flow 的 Mermaid 图随开发循环补全；ADR 已写实质内容。

## 提纲

1. **系统定位**：LLM 维护的个人知识库（Karpathy LLM-Wiki 三层模型：原始资料 → wiki 页面 → schema），
   核心三操作 ingest / query / lint，单用户、私有化部署
2. **关键架构原则**：项目完全独立（铁律一）/ Service 全 provider 适配器（铁律二，统一接口层第一天就位）/
   三交付物等价（铁律三）/ 无登录鉴权为用户决策（ADR-0000003）
3. **组件**：[components.md](components.md)；**数据流**：[data-flow.md](data-flow.md)；**术语**：[glossary.md](glossary.md)
4. **事故报告**：[incidents/](incidents/)（当前为空，按 git-workflow §10 记录）

## ADR 索引

| 编号 | 标题 | 状态 |
|------|------|------|
| [0000001](adr/0000001-tech-stack.md) | 技术栈选型：FastAPI + React | Accepted |
| [0000002](adr/0000002-api-style.md) | API 风格：REST + JSON，/api/v1 | Accepted |
| [0000003](adr/0000003-auth-strategy.md) | 鉴权策略：个人使用，无登录鉴权 | Accepted |
| [0000004](adr/0000004-data-model.md) | 数据模型：5 张表 + wiki 页模型 + 向量 collection | Accepted |
| [0000005](adr/0000005-backup-strategy.md) | 备份策略：pg_dump + 对象存储目录 + qdrant snapshot | Accepted |
| [0000006](adr/0000006-deployment-strategy.md) | 部署策略：三交付物 + 端口段 17000-17009 | Accepted |
