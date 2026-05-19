#!/bin/sh
set -eu

SRC_DIR="${SRC_DIR:-/workspace/frontend}"
BUILD_DIR="${BUILD_DIR:-/tmp/data-market-frontend-build}"
OUT_DIR="${OUT_DIR:-/workspace/output}"

echo "Preparing frontend build from ${SRC_DIR}"

rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}" "${OUT_DIR}"
cp -a "${SRC_DIR}/." "${BUILD_DIR}/"

cd "${BUILD_DIR}"

if [ -f package.json ]; then
  if [ -f package-lock.json ]; then
    npm ci
  else
    npm install
  fi

  npm run build

  if [ ! -d dist ]; then
    echo "Frontend build finished, but dist directory was not found." >&2
    exit 1
  fi

  PUBLISH_DIR="${BUILD_DIR}/dist"
else
  echo "No package.json found. Publishing static frontend files directly."
  PUBLISH_DIR="${BUILD_DIR}"
fi

find "${OUT_DIR}" -mindepth 1 -maxdepth 1 -exec rm -rf {} +
cp -a "${PUBLISH_DIR}/." "${OUT_DIR}/"

echo "Frontend published to ${OUT_DIR}"
