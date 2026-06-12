# azure-blob — Object Storage provider（Azure Blob Storage，B 档，PENDING）

## 配置字段

```
OBJECT_STORAGE_PROVIDER=azure-blob
AZURE_STORAGE_ACCOUNT=      # 存储账户名
AZURE_STORAGE_KEY=          # SECRET（账户 key；或改用 SAS / 连接串，适配器统一吸收）
AZURE_CONTAINER=knowledge-atlas-sources
```

## 说明

- 上传限制 / 类型白名单 / `tmp/` 前缀 7 天清理遵循分类根 README 约定（lifecycle management policy 配置 `tmp/` 前缀 7 天删除）
- 测试：B 档——适配器 + mock / 录制回放单测（可选 Azurite 模拟器做冒烟）

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实 Azure Blob 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
