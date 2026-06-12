# GitLab CI Variables 清单

> TODO(bootstrap)：与 `.gitlab-ci.yml` 流水线补齐同步定稿。

## 提纲

| Variable | 必填 | Masked | File | 用途 |
|----------|------|--------|------|------|
| `IMAGE_REGISTRY` | 是 | 否 | 否 | 镜像仓库地址 |
| `REGISTRY_USER` / `REGISTRY_PASSWORD` | 是 | 是 | 否 | 镜像推送凭证 |
| `DB_PASSWORD` | 是 | 是 | 否 | 集成测试 / 部署 DB 密码 |
| `CACHE_PASSWORD` | 是 | 是 | 否 | redis 密码 |
| `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD` | 否 | 是 | 否 | minio 模式时 |
| `APP_SECRET_KEY` | 是 | 是 | 否 | LLM Key 加密密钥 |
| `SCHEDULE_TYPE` | 否 | 否 | 否 | 周期 job 分流（vendor-check 等） |

> 待补：Helm 部署 kubeconfig（File-type）、SAST/Trivy 配置项。
