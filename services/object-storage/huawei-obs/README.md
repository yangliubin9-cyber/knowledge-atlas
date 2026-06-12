# huawei-obs — Object Storage provider（华为云 OBS，B 档，PENDING）

## 配置字段

```
OBJECT_STORAGE_PROVIDER=huawei-obs
OBS_ACCESS_KEY_ID=          # SECRET
OBS_SECRET_ACCESS_KEY=      # SECRET
OBS_ENDPOINT=               # 例：obs.cn-north-4.myhuaweicloud.com
OBS_BUCKET=knowledge-atlas-sources
```

## 说明

- 上传限制 / 类型白名单 / `tmp/` 前缀 7 天清理遵循分类根 README 约定（生命周期规则配置 `tmp/` 前缀 7 天过期）
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：B 档 provider，尚未在真实华为云 OBS 实例上验证；
  首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING，首个交付 tag 前补齐
