# 故障排查手册

> TODO(bootstrap)：随开发与运行积累常见故障条目。

## 提纲

1. 健康检查入口：`/healthz/live`（进程）/ `/healthz/ready`（依赖）/ `/healthz/startup`（初始化）
2. 常见故障速查表骨架：现象 → 排查命令 → 解决（待填：DB 连不上 / qdrant 不可达 / ingest 卡住 / LLM 供应商超时）
3. 关键日志：全部 stdout JSON（`docker compose logs backend`），按 request_id / trace_id 串联
4. 关键 metrics：`:17008/metrics`（或 backend /metrics），关注 ingest 失败率 / LLM 调用延迟
5. 分类：升级故障 / Service 故障（DB/缓存/向量库/对象存储）/ 性能故障
