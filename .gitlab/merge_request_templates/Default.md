# 变更说明

<!-- 本 MR 做了什么、为什么做。关联 Issue 用 Closes #N -->

-

## 变更类型

- [ ] 功能（feat）
- [ ] 修复（fix）
- [ ] 重构 / 杂务（refactor / chore）
- [ ] 文档（docs）
- [ ] 部署 / 交付物（deploy）

# 检查清单

- [ ] 是否包含数据库 migration？（如有：已确认 N-1 兼容 / expand-contract，不可逆变更已标注停写窗口）
- [ ] 后端接口已自测？（本地 curl / httpx 跑通，`docs/api/openapi.json` 已同步）
- [ ] 前端 UI 已实测？（浏览器实际操作过受影响页面，非只看编译通过）
- [ ] 依赖变更经确认？（新增 / 升级依赖已说明理由，license 合规，lockfile 已提交）
- [ ] vendoring 有更新？（如复制了外部 / 模板代码：文件头 VENDORED 注释 + VENDOR.md 已同步登记）
- [ ] 配置变更已同步三交付模式？（.env.example ⇄ helm values ⇄ GitLab CI variables 字段名一致）
- [ ] 文档已随代码更新？（README / docs/ 受影响章节）

# 自测记录

<!-- 贴关键命令与输出 / 截图（UI 变更必须带截图） -->
