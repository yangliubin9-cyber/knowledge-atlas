# s3 — Object Storage provider（AWS S3，A 档：minio 兼容模式测试，PENDING）

## 配置字段

```
OBJECT_STORAGE_PROVIDER=s3
AWS_ACCESS_KEY_ID=          # SECRET
AWS_SECRET_ACCESS_KEY=      # SECRET
AWS_REGION=                 # 例：us-east-1
S3_BUCKET=knowledge-atlas-sources
# 可选：S3_ENDPOINT（兼容 S3 协议的私有部署网关时填写）
```

## 说明

- bucket 命名 / 上传限制（100MB）/ 类型白名单（pdf,txt,md,docx）/ tmp 7 天清理遵循分类根 README 约定；
  lifecycle 规则需在 bucket 上配置 `tmp/` 前缀 7 天过期
- 测试：A 档——CI 用 **minio 兼容模式**跑 S3 协议集成测试（不连真实 AWS）
- 已知限制：适配器 PENDING；真实 AWS 环境行为（区域、签名 v4 边缘差异）以首个选用客户环境验证为准
