# Deploy on GCP (Enterprise)

Two paths:
1. **Fast (Cloud Run + Cloud SQL)** best for "live in ~10-20 min".
2. **Advanced (GKE + Helm)** using the included Helm chart.

## What to Install
- Google Cloud SDK (`gcloud`)
- Docker Desktop

Optional (GKE path):
- `kubectl`
- `helm`

macOS install (Homebrew):
```bash
brew install --cask google-cloud-sdk
brew install --cask docker
brew install kubectl helm
```

## Fast Path: Cloud Run + Cloud SQL
### 0) Login + project
```bash
gcloud auth login

PROJECT_ID="your-gcp-project-id"
REGION="us-central1"

gcloud config set project "$PROJECT_ID"
```

### 1) Enable APIs
```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com sqladmin.googleapis.com secretmanager.googleapis.com artifactregistry.googleapis.com
```

### 2) Create Cloud SQL (Postgres)
```bash
DB_INSTANCE="xenonshield-db"
DB_NAME="xenonshield"
DB_USER="xenon"
DB_PASSWORD="ChangeThisNow123!$RANDOM"

gcloud sql instances create "$DB_INSTANCE" --database-version=POSTGRES_16 --region="$REGION"

gcloud sql databases create "$DB_NAME" --instance="$DB_INSTANCE"

gcloud sql users create "$DB_USER" --instance="$DB_INSTANCE" --password "$DB_PASSWORD"
```

### 3) Build and deploy API (Docker)
```bash
cd "/Users/vato/Documents/New project"

gcloud builds submit backend --tag "gcr.io/$PROJECT_ID/xenonshield-api:latest"

INSTANCE_CONNECTION_NAME="$(gcloud sql instances describe "$DB_INSTANCE" --format='value(connectionName)')"
JWT_SECRET="$(openssl rand -hex 32)"
ADMIN_PASSWORD="ChangeThisNow123!$RANDOM"

gcloud run deploy xenonshield-api \
  --image "gcr.io/$PROJECT_ID/xenonshield-api:latest" \
  --region "$REGION" \
  --allow-unauthenticated \
  --set-env-vars "DEMO_MODE=false,ENVIRONMENT=production,JWT_SECRET=$JWT_SECRET,ALLOWED_ORIGINS=*,KAFKA_ENABLED=false,KAFKA_CONSUMER_ENABLED=false,OTEL_ENABLED=false" \
  --set-env-vars "BOOTSTRAP_ADMIN_USERNAME=admin,BOOTSTRAP_ADMIN_PASSWORD=$ADMIN_PASSWORD,BOOTSTRAP_ADMIN_ROLE=admin,BOOTSTRAP_TENANT_ID=orion-bank,BOOTSTRAP_TENANT_NAME=Orion Bank" \
  --set-env-vars "DATABASE_URL=postgresql+psycopg2://$DB_USER:$DB_PASSWORD@/$DB_NAME?host=/cloudsql/$INSTANCE_CONNECTION_NAME" \
  --add-cloudsql-instances "$INSTANCE_CONNECTION_NAME"
```

Copy the resulting URL for the API.

### 4) Build and deploy Web
```bash
gcloud builds submit frontend --tag "gcr.io/$PROJECT_ID/xenonshield-web:latest"

API_URL="$(gcloud run services describe xenonshield-api --region "$REGION" --format='value(status.url)')"

gcloud run deploy xenonshield-web \
  --image "gcr.io/$PROJECT_ID/xenonshield-web:latest" \
  --region "$REGION" \
  --allow-unauthenticated \
  --set-env-vars "XENON_API_URL=$API_URL,XENON_DEMO_MODE=false"
```

### 5) Map custom domains (optional)
Use Cloud Run domain mappings for both services, or front with a global HTTPS load balancer.

## Advanced Path: GKE + Helm
1. Create a GKE cluster.
2. Install ingress controller + cert-manager.
3. Deploy:
```bash
helm upgrade --install xenonshield infra/k8s/helm/xenonshield \
  --namespace xenonshield --create-namespace
```
