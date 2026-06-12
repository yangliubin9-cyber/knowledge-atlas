# 部署手册

> TODO(bootstrap)：交付验收期（阶段 4-5）用干净环境演练实测命令回填定稿。

## 提纲

1. 三种交付模式选型指引（compose 单机 / Helm K8s / GitLab 自托管流水线）
2. 各模式最小启动步骤（compose：.env + `docker compose up -d`；Helm：values + `helm install`）
3. 镜像：`registry.example.com/knowledge-atlas-{backend,frontend}:<tag>`（禁 latest）
4. 健康检查命令：`curl http://<host>:17001/healthz/ready`
5. 安装后验证清单（探针 / 前端 17000 可达 / ingest-query-lint 冒烟）
6. deploy-bundle 一键包用法：`bash scripts/make-bundle.sh <tag>` → 拷 `deploy-bundle/` 到客户服务器
7. 干净环境演练记录（deploy-bundle.md §5，演练后回填）
