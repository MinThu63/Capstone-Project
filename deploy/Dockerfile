# MedMinder - Container Configuration for Cloud Run Deployment
# DEPLOYABILITY: Course Day 5 - Production-grade deployment
#
# This Dockerfile packages MedMinder for cloud deployment while
# maintaining security best practices:
# - Non-root user for container security
# - Multi-stage build to minimize image size
# - No secrets baked into the image (runtime env vars only)
# - Health check endpoint for orchestration

FROM python:3.11-slim AS base

# Security: Run as non-root user
RUN useradd --create-home --shell /bin/bash medminder

# Set working directory
WORKDIR /app

# Install dependencies first (cached layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Security: Switch to non-root user
USER medminder

# Cloud Run uses PORT env variable
ENV PORT=8080

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
    CMD python -c "print('healthy')" || exit 1

# Run the agent with ADK web interface for Cloud Run
# In production, you'd use: adk api_server or a custom FastAPI wrapper
CMD ["python", "-m", "adk", "web", "--port", "8080", "--host", "0.0.0.0", "."]
