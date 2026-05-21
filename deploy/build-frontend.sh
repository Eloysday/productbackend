#!/bin/sh
set -eu

SRC_DIR="${SRC_DIR:-/workspace/frontend}"
BUILD_DIR="${BUILD_DIR:-/tmp/data-market-frontend-build}"
OUT_DIR="${OUT_DIR:-/workspace/output}"
# qa | prod（默认 prod）
APP_ENV="${APP_ENV:-prod}"

echo "Preparing frontend build from ${SRC_DIR}"

rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}" "${OUT_DIR}"
cp -a "${SRC_DIR}/." "${BUILD_DIR}/"

cd "${BUILD_DIR}"

if [ -f package.json ]; then
  # 安装 pnpm 9（兼容 Node 22，无 build script 限制）
  npm install -g pnpm@9 --prefer-offline 2>/dev/null || true

  if [ -f pnpm-lock.yaml ]; then
    pnpm install --frozen-lockfile
  else
    pnpm install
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
