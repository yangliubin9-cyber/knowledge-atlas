# minio — local provider 的 minio 模式（自托管 S3 兼容，A 档）

`OBJECT_STORAGE_PROVIDER=local` + `OBJECT_STORAGE_LOCAL_MODE=minio` 时使用；
同时充当 s3 provider 的 CI 兼容测试后端。

## 配置

```
MINIO_ROOT_USER=            # SECRET
MINIO_ROOT_PASSWORD=        # SECRET（≥8 位）
MINIO_PORT=17005            # 端口段 +5（API，容器内 9000）
MINIO_CONSOLE_PORT=17006    # 端口段 +6（Console，容器内 9001）
```

## 文件说明

- `compose.yml.snippet`：minio 服务块 + 具名卷 `knowledge-atlas_minio_data` + healthcheck + 一次性 init 容器
- `init.sh`：mc 建 bucket `knowledge-atlas-sources` + `tmp/` 前缀 7 天生命周期规则（幂等）

## 说明

- 测试：A 档——CI 起真实 minio 容器跑集成测试；s3 适配器用 minio 兼容模式测试
- 凭证轮换：minio Console 重建 key → 改 `.env` → 重启 backend（见项目 `.agent.md` 凭证轮换表）
- 本项目独占实例与 bucket 体系，不与其他项目共用（铁律一）
