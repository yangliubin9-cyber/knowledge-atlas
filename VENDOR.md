# VENDOR.md — knowledge-atlas

> 本项目所有 vendored 文件的汇总清单。每次 vendoring 操作必须同步更新本文件。
> 详细规则参见 `Project-Docs/00-Global/vendoring.md`。

## Vendoring 统计

- 总条目数：5
- 最近更新：2026-06-12
- License 分布：internal × 5

## Vendored 清单

| Target Path                        | Source URL                                                              | Commit / Tag        | Date       | By   | License  | Modified | Sync Policy | Note                                                  |
|------------------------------------|-------------------------------------------------------------------------|---------------------|------------|------|----------|----------|-------------|-------------------------------------------------------|
| `deploy/upgrade.sh`                | Project-Docs/99-Templates/bootstrap-scaffold/deploy/upgrade.sh          | `internal-template` | 2026-06-12 | yang | internal | yes      | no-sync     | bootstrap 脚手架拷入，占位符已替换为 knowledge-atlas 参数 |
| `deploy/rollback.sh`               | Project-Docs/99-Templates/bootstrap-scaffold/deploy/rollback.sh         | `internal-template` | 2026-06-12 | yang | internal | yes      | no-sync     | bootstrap 脚手架拷入，占位符已替换为 knowledge-atlas 参数 |
| `deploy/backup.sh`                 | Project-Docs/99-Templates/bootstrap-scaffold/deploy/backup.sh           | `internal-template` | 2026-06-12 | yang | internal | yes      | no-sync     | bootstrap 脚手架拷入，占位符已替换为 knowledge-atlas 参数 |
| `scripts/make-bundle.sh`           | Project-Docs/99-Templates/bootstrap-scaffold/scripts/make-bundle.sh     | `internal-template` | 2026-06-12 | yang | internal | yes      | no-sync     | bootstrap 脚手架拷入，占位符已替换为 knowledge-atlas 参数 |
| `scripts/vendor-check-upstream.sh` | Project-Docs/99-Templates/bootstrap-scaffold/scripts/vendor-check-upstream.sh | `internal-template` | 2026-06-12 | yang | internal | yes      | no-sync     | bootstrap 脚手架拷入，占位符已替换为 knowledge-atlas 参数 |

> 说明：5 个条目均来自工作区内部模板 `bootstrap-scaffold`（非外部开源仓库），故 License 记 `internal`、
> Commit 记 `internal-template`（内部模板无 git commit 引用）。改动仅为占位符替换（项目名 / 端口 / 服务参数），
> 故 Modified = yes 且 Note 注明改动内容。副本自拷入起只属于本项目，不再与模板同步。

## 同步策略说明

- `no-sync`：完全不同步上游变化。本项目全部 5 条均为 `no-sync`——内部模板一次性拷入，
  bootstrap-scaffold 后续演化不回灌本项目；如模板修复了关键缺陷，由人工评估后按 vendoring.md §6 backport 流程更新。
- 其他档位（`check-on-cve` / `check-quarterly` / `check-yearly`）本项目当前未使用；
  未来 vendor 外部开源代码时按 vendoring.md §6 选择并登记。
