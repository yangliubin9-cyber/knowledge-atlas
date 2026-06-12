#!/bin/sh
# knowledge-atlas — minio 初始化：建 bucket + tmp/ 前缀 7 天生命周期清理
# 由 compose 的 minio-init 一次性容器执行（mc 镜像）；幂等，可重复运行。
set -eu

MC_ALIAS=ka
BUCKET=knowledge-atlas-sources

mc alias set "$MC_ALIAS" http://minio:9000 "$MINIO_ROOT_USER" "$MINIO_ROOT_PASSWORD"

# 建 bucket（已存在则跳过）
mc mb --ignore-existing "$MC_ALIAS/$BUCKET"

# tmp/ 前缀 7 天自动过期（项目对象存储约定，见 services/object-storage/README.md）
mc ilm rule add "$MC_ALIAS/$BUCKET" --prefix "tmp/" --expire-days 7 2>/dev/null \
  || echo "lifecycle 规则已存在，跳过"

# bucket 保持私有（默认 private，不开匿名访问）
echo "minio 初始化完成：bucket=$BUCKET，tmp/ 7 天清理已配置"
