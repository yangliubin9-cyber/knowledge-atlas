# redis — Cache provider（唯一，A 档，默认激活）

## 激活方式

```
CACHE_PROVIDER=redis
CACHE_HOST=redis            # compose 服务名
CACHE_PORT=17003            # 端口段 +3（容器内 6379）
CACHE_PASSWORD=             # SECRET（compose 命令行注入 requirepass）
```

## 多 db 切分约定

| db 编号 | 用途 |
|---------|------|
| 0 | 应用缓存（wiki 页渲染缓存 / 查询结果缓存等） |
| 1 | 预留：session（当前无登录鉴权，不使用） |
| 2-3 | 预留：任务队列 / ingest 进度状态 |

注意：多 db 只是本项目内部用途切分；redis 实例本身仍为本项目独占（铁律一，不与其他项目共用任何 db 编号）。

## key 命名与 TTL

- key 命名：`knowledge-atlas:<域>:<实体>`，例 `knowledge-atlas:wiki:page:42`、`knowledge-atlas:ingest:job:abc123`
- **TTL 必设**：所有缓存 key 必须显式 TTL，默认 **300s**；禁止永久 key（maxmemory-policy=volatile-lru 依赖 TTL 驱逐）

## 持久化与备份

- `redis.conf`：AOF appendfsync everysec（丢失 ≤1s）+ RDB save 300 1（5 分钟快照）
- 备份：`deploy/backup.sh` 触发 BGSAVE 等待落盘后拷出 `/data/dump.rdb`
- 测试：A 档——CI 起真实 redis 容器集成测试
