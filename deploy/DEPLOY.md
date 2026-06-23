# MedMinder Deployment Guide

## Overview

MedMinder can be deployed to Google Cloud Run for scalable, serverless hosting.
This follows the Day 5 course concepts on production-grade agent deployment.

## Local Development

```bash
# Clone and setup
git clone <your-repo-url>
cd medminder
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY

# Run locally (interactive CLI)
python main.py

# Run with ADK web UI (development only)
adk web .
```

## Cloud Run Deployment

### Prerequisites
1. Google Cloud project with billing enabled
2. Cloud Run and Cloud Build APIs enabled
3. Gemini API key stored in Secret Manager

### Steps

```bash
# 1. Store your API key in Secret Manager
echo -n "YOUR_API_KEY" | gcloud secrets create google-api-key --data-file=-

# 2. Grant Cloud Run access to the secret
gcloud secrets add-iam-policy-binding google-api-key \
  --member="serviceAccount:YOUR_PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# 3. Deploy using Cloud Build
gcloud builds submit --config deploy/cloudbuild.yaml .
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GOOGLE_API_KEY` | Gemini API key for LLM calls | Yes |
| `PORT` | Server port (set by Cloud Run) | Auto |

## Security Notes

- API keys are NEVER stored in code or container images
- Keys are injected at runtime via Secret Manager
- Container runs as non-root user
- No persistent user data is stored in the container
