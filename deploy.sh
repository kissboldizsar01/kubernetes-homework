#!/usr/bin/env bash
# Deploys or upgrades the whole application with Helm.
# Usage: ./deploy.sh [extra helm arguments, e.g. --set loadGenerator.config.requestInterval=3]
# The namespace and release name can be overridden: NAMESPACE=webapp RELEASE=webapp ./deploy.sh
set -euo pipefail

RELEASE="${RELEASE:-webapp}"
NAMESPACE="${NAMESPACE:-cpawuc}"
CHART_DIR="$(cd "$(dirname "$0")" && pwd)/helm/webapp"

# 1. Is Helm installed?
if ! command -v helm >/dev/null 2>&1; then
  echo "ERROR: helm is not installed or not in PATH." >&2
  exit 1
fi

# 2-3. Install if the release does not exist, upgrade if it does
if helm status "$RELEASE" --namespace "$NAMESPACE" >/dev/null 2>&1; then
  echo ">> Release '$RELEASE' already exists in namespace '$NAMESPACE' -> upgrading"
  helm upgrade "$RELEASE" "$CHART_DIR" --namespace "$NAMESPACE" --wait --timeout 3m "$@"
else
  echo ">> Release '$RELEASE' not found in namespace '$NAMESPACE' -> installing"
  helm install "$RELEASE" "$CHART_DIR" --namespace "$NAMESPACE" --create-namespace --wait --timeout 3m "$@"
fi

# 4-5. Show the status of the release
echo
helm status "$RELEASE" --namespace "$NAMESPACE"