#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${ROOT}/app/grpc_gen"

rm -rf "${OUT}"
mkdir -p "${OUT}"

uv run python -m grpc_tools.protoc \
  -I "${ROOT}/proto" \
  --python_out="${OUT}" \
  --pyi_out="${OUT}" \
  --grpc_python_out="${OUT}" \
  "${ROOT}"/proto/documentprocessor/v1/*.proto \
  "${ROOT}"/proto/searchengine/v1/*.proto

find "${OUT}" -type d -exec touch {}/__init__.py \;

find "${OUT}" -name '*_pb2_grpc.py' -exec perl -pi -e \
  's/^from (documentprocessor|searchengine)/from app.grpc_gen.$1/' {} +
