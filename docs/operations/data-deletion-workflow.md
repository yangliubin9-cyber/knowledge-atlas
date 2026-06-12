# 数据删除流程（铁律八）

> TODO(bootstrap)：随删除接口实现回填具体命令与 SQL。

## 提纲

1. 触发渠道：前端文档管理页删除按钮 / API `DELETE /api/v1/sources/{id}`（单用户，无需身份验证与内部审批流程）
2. 跨 service 清理点：postgres（sources 及关联 wiki 引用）→ 对象存储（sources/<id>/ 前缀对象）→ 向量库（按 source_id 过滤删除 chunks）→ 缓存（knowledge-atlas:* 相关 key 失效）
3. wiki 页面联动：引用被删 source 的 wiki 页标记待 lint，由 lint 流程提示孤引
4. 整库销毁：`docker compose down -v`（删除全部具名卷）+ 删除 filesystem 存储目录
5. 法务回执模板：不适用（个人使用）
