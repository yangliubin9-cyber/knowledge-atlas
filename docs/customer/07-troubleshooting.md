# 07 — 故障排查

> TODO(bootstrap)：常见故障速查表随运行经验积累补全。

## 提纲

1. 健康检查端点：`/healthz/live`、`/healthz/ready`、`/healthz/startup`（期望 200）
2. 常见故障速查表骨架：现象 → 排查命令 → 解决（待填：起不来 / 对话无响应 / 上传失败 / 检索为空）
3. 关键日志关键字：`ERROR` / `INGEST_FAILED` / `PROVIDER_TEST_FAILED` / request_id（`docker compose logs backend | grep <request_id>`）
4. 自助 vs 联系我方：配置类 / 资源类自助；数据损坏 / 升级失败且回滚无效时联系我方
5. 故障信息包收集：`docker compose logs > logs.txt` + `.env` 脱敏副本 + `docker compose ps` 输出，打包发送
