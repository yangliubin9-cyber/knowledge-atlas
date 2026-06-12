# 04 — 启停

> TODO(bootstrap)：补各组件启停依赖时序图与实测最大等待时间。

## 提纲

1. 启动：`docker compose up -d` → 等待 `healthz/ready` 通过（依赖服务 healthcheck 串联启动）
2. 健康验证：`curl -fsS http://<host>:17001/healthz/ready`；前端 `http://<host>:17000`
3. 优雅停机：`docker compose stop`（最大等待时间默认 10s，ingest 任务中断后可重跑）
4. 重启 / 滚动重启：`docker compose restart backend`；K8s `kubectl rollout restart deploy/knowledge-atlas-backend`
5. 启停依赖关系：postgres / redis / qdrant / minio（基础服务）→ backend → frontend
