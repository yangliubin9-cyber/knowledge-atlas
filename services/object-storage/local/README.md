# local — 默认 Object Storage provider（filesystem / minio 双模，A 档）

`OBJECT_STORAGE_PROVIDER=local` 时由 `OBJECT_STORAGE_LOCAL_MODE` 进一步区分两种模式：

## filesystem 模式（默认）

直接读写本地路径，无中间服务，开发与个人使用最轻量。

```
OBJECT_STORAGE_PROVIDER=local
OBJECT_STORAGE_LOCAL_MODE=filesystem
OBJECT_STORAGE_LOCAL_PATH=/data/knowledge-atlas/storage   # 容器内挂载点；compose 映射具名卷
```

- 目录结构模拟 bucket：`<PATH>/knowledge-atlas-sources/...`
- `tmp/` 前缀 7 天清理由后端定时任务执行（filesystem 无原生 lifecycle）
- 备份：直接归档该目录（`deploy/backup.sh` TODO 项中追加）

## minio 模式（自托管 S3 兼容）

走 S3 协议访问本机 MinIO（部署配置见同级 [../minio/](../minio/) 目录）。

```
OBJECT_STORAGE_PROVIDER=local
OBJECT_STORAGE_LOCAL_MODE=minio
MINIO_ROOT_USER / MINIO_ROOT_PASSWORD          # SECRET
# endpoint：compose 内 http://minio:9000；宿主机 http://localhost:17005
```

## 说明

- 测试：A 档——filesystem 直接临时目录测试；minio 模式 CI 起真实容器
- 两种模式实现同一统一接口，业务代码无感知
