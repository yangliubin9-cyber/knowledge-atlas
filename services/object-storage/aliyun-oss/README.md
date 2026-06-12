# aliyun-oss — Object Storage provider（阿里云 OSS，B 档，PENDING）

## 配置字段

```
OBJECT_STORAGE_PROVIDER=aliyun-oss
OSS_ACCESS_KEY_ID=          # SECRET
OSS_ACCESS_KEY_SECRET=      # SECRET
OSS_ENDPOINT=               # 例：oss-cn-hangzhou.aliyuncs.com（内网部署用 -internal）
OSS_BUCKET=knowledge-atlas-sources
```

## 说明

- 上传限制 / 类型白名单 / `tmp/` 前缀 7 天清理遵循分类根 README 约定（lifecycle 规则在 OSS 控制台或 API 配置）
- 测试：B 档——适配器 + mock / 录制回放单测

## 已知限制

- **未经真实实例验证**：本 provider 为 B 档（仅云端托管，无法本地 / CI 起实例），
  尚未在真实阿里云 OSS 实例上验证；首个选用客户部署时在客户环境补验并回填本节
- 适配器 PENDING（见项目 `.agent.md` Service 表），首个交付 tag 前补齐
