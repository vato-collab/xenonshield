# Kubernetes Deployment (Enterprise)

This repo includes a minimal Helm chart that deploys:
- `xenonshield-api` (FastAPI)
- `xenonshield-web` (Next.js)
- Ingress routing:
  - `/api` and `/ws` -> API
  - `/` -> Web

## Prerequisites
- A Kubernetes cluster (EKS or GKE)
- `kubectl`
- `helm`
- An ingress controller (e.g. NGINX Ingress)
- TLS via cert-manager (recommended)

## Deploy
1. Update `infra/k8s/helm/xenonshield/values.yaml`:
- Set `api.image` and `web.image`
- Set `api.secrets.DATABASE_URL` and `api.secrets.JWT_SECRET`
- Set `web.env.XENON_API_URL` to your public API URL
- Set `ingress.host`

2. Install/upgrade:
```bash
helm upgrade --install xenonshield infra/k8s/helm/xenonshield \
  --namespace xenonshield --create-namespace
```

3. Verify:
```bash
kubectl -n xenonshield get pods
kubectl -n xenonshield get ingress
```
