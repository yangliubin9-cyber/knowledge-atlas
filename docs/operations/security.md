# 安全基线落地（铁律四衔接）

> TODO(bootstrap)：CI 四扫描工具与版本就位后回填。

## 提纲

1. 四扫描选型与版本：SAST / 依赖 CVE / 密钥检测（pre-commit + CI 双重，`.pre-commit-config.yaml`）/ 镜像扫描
2. 豁免清单解读：`.security/allowlist.yml`（每条需理由 + 到期日）
3. 凭证清单与轮换：DB 密码 90 天 / minio key 90 天 / LLM API Key 按供应商 / APP_SECRET_KEY 180 天（详表见项目 `.agent.md`）
4. 本项目特有：LLM 供应商 API Key 静态加密（Fernet/AES），日志与 API 响应脱敏（仅尾 4 位）
5. 无登录鉴权的边界控制：仅本机/私网部署，禁公网直接暴露（见 ADR-0000003 风险节）
