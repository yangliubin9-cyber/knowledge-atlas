# 可观测性落地（铁律五衔接）

> TODO(bootstrap)：metrics 指标清单随后端埋点补全。

## 提纲

1. 端点：三探针 `/healthz/{live,ready,startup}` + `/metrics`（Prometheus，端口段 +8 = 17008 或 backend 同端口）
2. 日志：结构化 JSON 走 stdout，含 trace_id / request_id；级别由 LOG_LEVEL 控制
3. Tracing：OTEL_TRACES_ENABLED（默认关）/ 采样率 OTEL_TRACES_SAMPLER_ARG=0.1
4. 业务指标骨架：ingest 任务时长与失败率 / LLM 调用延迟与 token 用量 / 向量检索延迟
5. 推荐告警阈值：见 [prometheus-rules.yaml](prometheus-rules.yaml)
6. 客户对接 Prometheus / Grafana 步骤（交付期补）
