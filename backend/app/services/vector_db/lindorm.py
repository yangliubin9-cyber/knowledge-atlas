"""阿里云 Lindorm 向量引擎适配器（provider: lindorm）。

档位     : B 档 —— 未经真实实例验证（Lindorm 向量引擎无本地可测实例），
           交付前需在客户环境实测。
SDK      : opensearch-py（Lindorm 向量引擎走 OpenSearch 兼容协议，复用 opensearch
           provider 的实现；pip install opensearch-py）
配置字段 : 同 opensearch provider——VECTOR_DB_HOST / VECTOR_DB_PORT /
           VECTOR_DB_API_KEY（basic auth 密码，用户名 getattr(settings,
           'VECTOR_DB_USER', 'root')，Lindorm 默认账号通常为 root）/
           EMBEDDING_DIM / VECTOR_DISTANCE_METRIC
与 OpenSearch 的差异（注释说明）:
- Lindorm 向量引擎默认开启 basic auth，API_KEY 一般必填。
- knn method/engine 组合仅支持子集（hnsw + l2/cosinesimil 为安全选择），
  ivfpq 等 Lindorm 特有索引需在控制台/DDL 单独配置。
- 部分集群管理 API（cluster health 细项等）不可用，health_check 仅做 ping。
"""

from __future__ import annotations

from .opensearch import Adapter as _OpenSearchAdapter


class Adapter(_OpenSearchAdapter):
    """Lindorm 适配器：完全复用 opensearch 实现，仅调整默认账号与标识。"""

    _PROVIDER: str = "Lindorm(OpenSearch 兼容)"
    _DEFAULT_USER: str = "root"
