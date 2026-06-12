# 数据保护落地（铁律八衔接）

> TODO(bootstrap)：与项目 `.agent.md` PII Field Catalog 保持同步。

## 提纲

1. PII 清单：**无**（个人使用知识库；知识库内容为用户自有文档，不当 PII 处理）
2. 敏感配置：`llm_providers.api_key` —— Fernet/AES 静态加密，key 来源 APP_SECRET_KEY，回显仅尾 4 位
3. 传输加密：客户部署建议反代 TLS；DB_SSL_MODE 可调
4. 删除流程：删除 Source 时级联清理 DB 记录 + 对象存储文件 + 向量 chunk（见 data-deletion-workflow.md）
5. 跨境部署：禁止（默认）；合规对接：无
6. DPIA：不需要（无 PII、个人使用、无自动化决策）
