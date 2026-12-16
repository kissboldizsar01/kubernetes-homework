# Helm chart `cpawuchw`

Deploys the whole application: Python backend (Deployment, ClusterIP Service, HPA), Nginx frontend (Deployment, NodePort Service, ConfigMap) and the load generator (Deployment, ConfigMap). All settings come from `values.yaml`.

## Install / upgrade

From the repository root:

```bash
./deploy.sh                      # installs, or upgrades if the release already exists
```

Defaults: release `webapp`, namespace `cpawuc`. Override with environment variables and pass extra Helm arguments directly:

```bash
NAMESPACE=cpawuc RELEASE=webapp ./deploy.sh --set loadGenerator.config.requestInterval=3
```

Equivalent Helm command:

```bash
helm upgrade --install webapp ./helm/webapp -n cpawuc --create-namespace --wait --timeout 3m
```

## Check

```bash
helm lint ./helm/webapp
helm template webapp ./helm/webapp -n cpawuc
helm status webapp -n cpawuc
helm history webapp -n cpawuc
helm get values webapp -n cpawuc --all
```

## Uninstall

```bash
helm uninstall webapp -n cpawuc
```

All resources created by the chart are removed; the namespace itself (it existed before the release) is kept.

## Main values

| Value | Default | Meaning |
|---|---|---|
| `python.image.repository` / `tag` | `ghcr.io/kissboldizsar01/python-homework` / `1.0` | backend and load generator image |
| `python.replicas` | `2` | initial backend replicas |
| `python.service.port` | `8090` | ClusterIP Service port |
| `python.resources` | 100m/500m CPU, 128Mi/256Mi memory | requests / limits |
| `hpa.minReplicas` / `maxReplicas` | `2` / `5` | HPA bounds |
| `hpa.targetCPUUtilizationPercentage` | `50` | HPA target |
| `nginx.image.*`, `nginx.replicas` | `nginx:1.27-alpine`, `1` | frontend |
| `nginx.service.nodePort` | `31871` | external port |
| `nginx.resources` | 50m/250m CPU, 64Mi/128Mi memory | requests / limits |
| `loadGenerator.replicas` | `1` | set to `0` to stop the load |
| `loadGenerator.resources` | 50m/200m CPU, 64Mi/128Mi memory | requests / limits |
| `loadGenerator.config.requestInterval` / `computeDuration` / `concurrentRequests` | `15` / `1` / `1` | load profile |

The Nginx and load-generator Deployments carry a checksum annotation of their ConfigMap, so changing the configuration and running `./deploy.sh` restarts them automatically.
