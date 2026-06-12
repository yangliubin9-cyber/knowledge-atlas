# ADR-0000006: 部署策略 — 三交付物等价 + 独立端口段 17000-17009

## Status

Accepted（2026-06-12）

## Context

铁律三要求每个项目产出三套行为等价的私有化交付物（docker-compose / GitLab / Helm），
配置字段名一一对应。本机可能多项目同跑，需要无冲突的端口规划（project-structure.md 端口分配规则）。
knowledge-atlas 是工作区第一个项目。

## Decision

- **三交付物**：`docker-compose.yml`(+prod/dev/test 变体) + `.gitlab-ci.yml` 流水线 + `helm/` Chart 四件套；
  字段映射 SCREAMING_SNAKE_CASE ⇄ helm values camelCase ⇄ GitLab CI variables 同名；
  一键交付包 `scripts/make-bundle.sh` 生成 `deploy-bundle/`（在线 / 离线 / verify-only 三模式）
- **客户场景区分**：compose=单机无 K8s；Helm=客户有 K8s 集群；GitLab=客户自托管 GitLab 跑流水线部署
- **端口段 17000-17009**：+0 前端 17000 / +1 后端 17001 / +2 数据库 17002 / +3 redis 17003 /
  +5,+6 minio 17005-17006 / +7 向量库 17007 / +8 metrics 17008 / +9 预留（qdrant gRPC）；
  同分类各 provider 复用同一槽位（同时只激活一个）
- **镜像**：`registry.example.com/knowledge-atlas-{backend,frontend}:<git-tag>`，禁 latest
- 本地开发不用交付物：前端 npm run dev(17000) + 后端 uvicorn(17001) + docker-compose.dev.yml 起依赖

## Consequences

- 正面：三模式字段等价使配置手册单一来源；端口段消除多项目本机冲突；bundle verify-only 防交付物漂移
- 负面：三套交付物同步维护成本高（CI 的 bundle:verify 逐文件 diff 把漂移变成阻断错误）
- 中性：个人使用场景实际主用 compose，Helm/GitLab 为铁律三义务保持等价但使用频率低

## Alternatives Considered

- **只做 compose**：违反铁律三，不可选
- **随机 / 默认端口（5432/6379 等）**：多项目同跑必撞，且与本机原生服务冲突，放弃
- **K8s Operator**：复杂度远超个人交付需求，Helm Chart 足够
