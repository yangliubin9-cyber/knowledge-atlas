"""TiDB 数据库适配器（provider: tidb，MySQL 协议兼容）。

档位     : A 档（MySQL 协议级兼容，复用 mysql 适配器实现）
SDK      : asyncmy + pymysql（同 mysql provider）
配置字段 : DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_NAME / DB_POOL_SIZE / DB_SSL_MODE
已知限制 / 与 MySQL 的差异 :
- 事务模型：TiDB 传统上默认 **乐观事务**（提交时才检测写冲突，冲突即整个事务失败，
  应用层必须准备好重试）；v3.0.8+ 新建集群默认悲观事务，但旧集群或显式配置仍可能是
  乐观模式，部署时务必确认 tidb_txn_mode。
- 隔离级别：TiDB 实现快照隔离（SI），对外报告 REPEATABLE-READ；READ COMMITTED 仅在
  悲观事务模式下可用。因此本适配器 **不下发 isolation_level**（乐观模式下执行
  SET TRANSACTION ISOLATION LEVEL READ COMMITTED 会报错），startup_check 同时接受
  REPEATABLE READ 与 READ COMMITTED。
- 字符集仍要求 utf8mb4（TiDB 默认即 utf8mb4）。
"""

from __future__ import annotations

from typing import Any

from .mysql import Adapter as _MySQLAdapter

_ACCEPTED_ISOLATION = {"REPEATABLE READ", "READ COMMITTED"}


class Adapter(_MySQLAdapter):
    """TiDB 适配器：完全复用 mysql 实现，仅覆写事务/隔离级别差异。"""

    _PROVIDER: str = "TiDB"

    def engine_kwargs(self) -> dict:
        kwargs = super().engine_kwargs()
        # TiDB 乐观事务模式不支持 SET ... READ COMMITTED，
        # 隔离级别交由数据库默认（快照隔离 / REPEATABLE-READ）
        kwargs.pop("isolation_level", None)
        return kwargs

    async def _check_isolation(self, conn: Any) -> None:
        isolation = str(
            await self._scalar(conn, "SELECT @@session.transaction_isolation")
        )
        normalized = isolation.upper().replace("-", " ")
        if normalized not in _ACCEPTED_ISOLATION:
            raise RuntimeError(
                f"TiDB 事务隔离级别应为 REPEATABLE READ（快照隔离）或 READ COMMITTED，"
                f"当前为 {isolation!r}"
            )
