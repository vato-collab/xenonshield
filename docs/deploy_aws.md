# Deploy on AWS (Enterprise)

This guide gives two paths:
1. **Fast (ECS Fargate + ALB)** using AWS Copilot (best for "live in ~10-20 min").
2. **Advanced (EKS + Helm)** using the included Helm chart.

## What to Install
- AWS CLI
- Docker Desktop
- AWS Copilot CLI

Optional (EKS path):
- `kubectl`
- `helm`

macOS install (Homebrew):
```bash
brew install awscli
brew install --cask docker
brew install aws/tap/copilot-cli
brew install kubectl helm
```

## Fast Path: ECS Fargate via AWS Copilot
### 0) AWS credentials + Docker
```bash
aws configure

# Sanity check
aws sts get-caller-identity
docker info >/dev/null
```

### 1) Create Copilot app + environment
```bash
cd "/Users/vato/Documents/New project"

APP=xenonshield
ENV=prod
REGION=us-east-1
PROFILE=default

copilot app init "$APP"
copilot env init --app "$APP" --name "$ENV" --profile "$PROFILE" --region "$REGION" --default-config --container-insights
```

### 2) Create services (API + Web)
```bash
copilot svc init --app "$APP" --name api --svc-type "Load Balanced Web Service" --dockerfile ./backend/Dockerfile --port 8000
copilot svc init --app "$APP" --name web --svc-type "Load Balanced Web Service" --dockerfile ./frontend/Dockerfile --port 3000
```

### 3) Configure the API (first deploy: SQLite to get live fast)
Edit `copilot/api/manifest.yml` and add/update a `variables:` section with:
- `ENVIRONMENT: production`
- `DEMO_MODE: "false"`
- `DATABASE_URL: "sqlite:////tmp/xenonshield.db"`
- `ALLOWED_ORIGINS: "*"` (tighten after you know the web URL)
- `KAFKA_ENABLED: "false"`
- `KAFKA_CONSUMER_ENABLED: "false"`

Then set bootstrap + secrets:
```bash
JWT_SECRET="$(openssl rand -hex 32)"
ADMIN_PASSWORD="ChangeThisNow123!$RANDOM"

copilot secret init --app "$APP" --name JWT_SECRET --values "$ENV=$JWT_SECRET"
copilot secret init --app "$APP" --name BOOTSTRAP_ADMIN_PASSWORD --values "$ENV=$ADMIN_PASSWORD"
```

Edit `copilot/api/manifest.yml` and add/update a `secrets:` section with:
- `JWT_SECRET: JWT_SECRET`
- `BOOTSTRAP_ADMIN_PASSWORD: BOOTSTRAP_ADMIN_PASSWORD`

Also add bootstrap variables:
- `BOOTSTRAP_ADMIN_USERNAME: admin`
- `BOOTSTRAP_ADMIN_ROLE: admin`
- `BOOTSTRAP_TENANT_ID: orion-bank`
- `BOOTSTRAP_TENANT_NAME: Orion Bank`

### 4) Deploy API and capture the URL
```bash
copilot svc deploy --app "$APP" --name api --env "$ENV"
copilot svc show --app "$APP" --name api --env "$ENV"
```

Copy the public endpoint shown (it will look like an `https://...elb.amazonaws.com` URL).

### 5) Point the web console at the API and deploy web
Edit `copilot/web/manifest.yml` and add/update:
- `variables:`
- `XENON_API_URL: "https://YOUR_API_ENDPOINT_HERE"`
- `XENON_DEMO_MODE: "false"`

Deploy:
```bash
copilot svc deploy --app "$APP" --name web --env "$ENV"
copilot svc show --app "$APP" --name web --env "$ENV"
```

Now tighten CORS:
1. Copy the web endpoint URL.
2. Update `ALLOWED_ORIGINS` in `copilot/api/manifest.yml` to that exact URL.
3. Redeploy the API:
```bash
copilot svc deploy --app "$APP" --name api --env "$ENV"
```

### 6) Upgrade to Postgres (Aurora Serverless v2) (recommended)
Copilot can generate an Aurora add-on template:
```bash
copilot storage init -n xenon-db -t Aurora -w api -l environment --engine PostgreSQL --initial-db xenonshield
```

Deploy the updated service. Then set `DATABASE_URL` to the Aurora endpoint and credentials (store the password as a Copilot secret).
Exact wiring depends on the generated add-on outputs; use `copilot svc package` to see the outputs available and map them into `DATABASE_URL`.

### 7) Add a custom domain + TLS (recommended)
1. Put the web behind a custom domain (Route53).
2. Use ACM for TLS certificates.
3. Update `ALLOWED_ORIGINS` and `XENON_API_URL` to your domains.

## Advanced Path: EKS + Helm
1. Create an EKS cluster (Terraform or eksctl).
2. Install ingress controller + cert-manager.
3. Deploy the Helm chart:
```bash
helm upgrade --install xenonshield infra/k8s/helm/xenonshield \
  --namespace xenonshield --create-namespace
```
