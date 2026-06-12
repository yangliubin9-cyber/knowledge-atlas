# services/object-storage — 对象存储分类（knowledge-atlas）

本目录只放部署配置 / compose 片段 / 初始化脚本，**禁止业务代码**（适配器代码在 `backend/app/services/object_storage/`）。

## 选型

- **默认激活 provider：local（filesystem 模式）**——个人使用场景最轻量；compose 演示亦提供 minio 模式
- 铁律二：启用本分类即须实现全部 8 个 provider 适配器，通过 `OBJECT_STORAGE_PROVIDER` 切换：

| Provider | 档位 | 状态 | 目录 |
|----------|------|------|------|
| local（filesystem / minio 双模） | A | 默认激活 | [local/](local/) · [minio/](minio/) |
| s3 | A（minio 兼容模式测试） | PENDING | [s3/](s3/) |
| aliyun-oss / azure-blob / google-storage / tencent-cos / volcengine-tos / huawei-obs | B（仅云端） | PENDING | 各同名目录 |

## 本项目存储约定

- **bucket / 根目录命名**：`knowledge-atlas-sources`（存放 ingest 的原始文档）
- **上传限制**：单文件 ≤ **100MB**
- **允许的文件类型**：`pdf, txt, md, docx`（白名单校验在后端统一接口层）
- **生命周期**：`tmp/` 前缀下的对象 **7 天自动清理**（minio/云商用 lifecycle 规则；filesystem 模式由后端定时任务清理）
- 对象 key 规范：`sources/<source_id>/<原文件名>`、临时上传 `tmp/<upload_id>`

## 切换字段

```
OBJECT_STORAGE_PROVIDER=local | s3 | aliyun-oss | azure-blob | google-storage | tencent-cos | volcengine-tos | huawei-obs
# local 双模：
OBJECT_STORAGE_LOCAL_MODE=filesystem | minio
OBJECT_STORAGE_LOCAL_PATH=/data/knowledge-atlas/storage   # filesystem 模式
# 各云商凭证字段见对应子目录 README
```

B 档 provider 未经真实实例验证的声明见各子目录 README"已知限制"。
