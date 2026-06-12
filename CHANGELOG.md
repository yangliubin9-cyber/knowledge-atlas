# Changelog

本文件记录 knowledge-atlas 的所有显著变更。

格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)（发布以 git tag 为准）。

## [Unreleased]

### Added

- 初始脚手架：项目目录树、独立 git 仓库、端口段 17000-17009 分配
- 三交付物骨架：docker-compose（dev/test/prod）、`.gitlab-ci.yml`、`helm/` Chart 四件套
- `services/` 四个启用分类（database / object-storage / vector-db / cache）的部署配置、compose 片段与初始化脚本
- `docs/` 铁律六文档骨架：api / operations（11 篇）/ customer（9 节）/ architecture（含 ADR 0000001-0000006）
- 根级必备文件：README（11 字段）、LICENSE（Proprietary）、VENDOR.md、MR 模板
- Vendoring 双重追踪：bootstrap-scaffold 拷入的 5 个脚本（deploy/upgrade.sh、deploy/rollback.sh、deploy/backup.sh、scripts/make-bundle.sh、scripts/vendor-check-upstream.sh）加 VENDORED 文件头并登记 VENDOR.md
- backend / frontend 应用骨架（FastAPI 三探针 + 配置校验；React Atlas 风格 UI）——由并行任务搭建
