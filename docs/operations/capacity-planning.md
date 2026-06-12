# 容量评估（铁律六 capacity-planning）

> TODO(bootstrap)：数据必须来自交付前 golden path 基准测试实测，当前为骨架。

## 提纲

1. 基准资源消耗：单副本空载 / 典型负载（1 并发对话 + 1 ingest 任务）的 CPU、内存（实测回填）
2. 增量估算：个人使用单用户场景，按"每千文档 / 每万 chunk"估算 DB 行数、向量内存、对象存储容量
3. 磁盘增长率公式：原始文档体积 + DB（约 chunk 数 x 平均元数据行）+ qdrant（chunk 数 x 1536 x 4B x 副本系数）+ 日志 + 备份保留 30 天
4. compose prod / helm values 默认 requests/limits 依据（引用基准测试结果）
5. 复检周期：每季度或大版本发布后
