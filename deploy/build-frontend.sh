#!/bin/sh
set -eu

SRC_DIR="${SRC_DIR:-/workspace/frontend}"
BUILD_DIR="${BUILD_DIR:-/tmp/data-market-frontend-build}"
OUT_DIR="${OUT_DIR:-/workspace/output}"
# qa | prod（默认 prod）
APP_ENV="${APP_ENV:-prod}"

# 校验 APP_ENV 取值
case "${APP_ENV}" in
  qa|prod) ;;
  *) echo "ERROR: APP_ENV must be 'qa' or 'prod', got '${APP_ENV}'" >&2; exit 1 ;;
esac

echo "Preparing frontend build [APP_ENV=${APP_ENV}] from ${SRC_DIR}"

rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}" "${OUT_DIR}"
cp -a "${SRC_DIR}/." "${BUILD_DIR}/"

cd "${BUILD_DIR}"

if [ -f package.json ]; then
  # 安装 pnpm 10（与 pnpm-lock.yaml 版本一致）
  npm install -g pnpm@10 2>/dev/null || true

  if [ -f pnpm-lock.yaml ]; then
    pnpm install --frozen-lockfile --ignore-scripts
  else
    pnpm install --ignore-scripts
  fi

  # SSG 静态生成（APP_ENV=qa → generate:qa，其余 → generate:prod）
  pnpm run "generate:${APP_ENV}"

  PUBLISH_DIR="${BUILD_DIR}/.output/public"

  if [ ! -d "${PUBLISH_DIR}" ]; then
    echo "Frontend build finished, but .output/public was not found." >&2
    exit 1
  fi
else
  echo "No package.json found. Publishing static frontend files directly."
  PUBLISH_DIR="${BUILD_DIR}"
fi

find "${OUT_DIR}" -mindepth 1 -maxdepth 1 -exec rm -rf {} +
cp -a "${PUBLISH_DIR}/." "${OUT_DIR}/"

echo "Frontend published to ${OUT_DIR}"
