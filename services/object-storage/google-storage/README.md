# google-storage — Object Storage provider（Google Cloud Storage，B 档，PENDING）

## 配置字段

```
OBJECT_STORAGE_PROVIDER=google-storage
GS_PROJECT_ID=              # GCP 项目 ID
GS_CREDENTIALS_JSON=        # SECRET（service account JSON，建议以文件挂载 + 路径引用）
GS_BUCKET=knowledge-atlas-sources
```

## 说明

- 上传限制 / 类型白名单 / `tmp/` 前缀 7 天清理遵循分类根 README 约定（Object Lifecycle Management 配置 `tmp/` 前缀 age=7d 删除）
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实 GCS 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
