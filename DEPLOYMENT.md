# Deployment Guide

## Prerequisites

### Hardware Requirements
- **GPU**: NVIDIA GPU with 16GB+ VRAM (recommended: A100, H100, L40S, or RTX 4090)
- **CPU**: 8+ cores
- **RAM**: 32GB+ system memory
- **Storage**: 100GB+ for model cache

### Software Requirements
- Docker 20.10+
- Docker Compose 2.0+
- NVIDIA Container Toolkit
- Python 3.9+
- NGC Account (free at https://ngc.nvidia.com)

## Installation Steps

### 1. Install NVIDIA Container Toolkit

```bash
# Ubuntu/Debian
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker
```

### 2. Get NGC API Key

1. Visit https://ngc.nvidia.com/setup/api-key
2. Generate API key
3. Save it securely

### 3. Clone and Setup

```bash
git clone <your-repo>
cd code-security-auditor

# Set NGC API key
export NGC_API_KEY="your_key_here"

# Make scripts executable
chmod +x scripts/*.sh

# Run quick start
./scripts/quick_start.sh
```

## Production Deployment

### Docker Compose (Recommended)

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  nim-llm:
    image: nvcr.io/nim/meta/llama-3.1-8b-instruct:latest
    restart: unless-stopped
    ports:
      - "8001:8000"
    environment:
      - NGC_API_KEY=${NGC_API_KEY}
      - NIM_CACHE_PATH=/opt/nim/.cache
    volumes:
      - nim-cache:/opt/nim/.cache
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  security-auditor:
    build: .
    restart: unless-stopped
    ports:
      - "8000:8000"
    depends_on:
      - nim-llm
    environment:
      - NIM_ENDPOINT=http://nim-llm:8000/v1
    volumes:
      - ./data:/app/data
      - /path/to/repos:/repos:ro

  nginx:
    image: nginx:alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - security-auditor

volumes:
  nim-cache:
```

### Kubernetes Deployment

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: security-auditor-nim
spec:
  replicas: 2
  selector:
    matchLabels:
      app: security-auditor-nim
  template:
    metadata:
      labels:
        app: security-auditor-nim
    spec:
      containers:
      - name: nim
        image: nvcr.io/nim/meta/llama-3.1-8b-instruct:latest
        ports:
        - containerPort: 8000
        env:
        - name: NGC_API_KEY
          valueFrom:
            secretKeyRef:
              name: ngc-secret
              key: api-key
        resources:
          limits:
            nvidia.com/gpu: 1
            memory: 32Gi
          requests:
            nvidia.com/gpu: 1
            memory: 16Gi
        volumeMounts:
        - name: cache
          mountPath: /opt/nim/.cache
      volumes:
      - name: cache
        persistentVolumeClaim:
          claimName: nim-cache-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: security-auditor-nim
spec:
  selector:
    app: security-auditor-nim
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
```

## CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/security-scan.yml
name: Security Scan

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  security-scan:
    runs-on: self-hosted  # Must have GPU
    steps:
      - uses: actions/checkout@v3
      
      - name: Run Security Scan
        run: |
          curl -X POST http://security-auditor:8000/scan \
            -H "Content-Type: application/json" \
            -d "{\"repo_path\": \"$GITHUB_WORKSPACE\", \"deep_analysis\": true}"
      
      - name: Check Critical Vulnerabilities
        run: |
          CRITICAL=$(curl -s http://security-auditor:8000/stats | jq '.by_severity.critical // 0')
          if [ "$CRITICAL" -gt 0 ]; then
            echo "❌ Found $CRITICAL critical vulnerabilities"
            exit 1
          fi
```

### GitLab CI

```yaml
# .gitlab-ci.yml
security_scan:
  stage: test
  tags:
    - gpu
  script:
    - |
      curl -X POST http://security-auditor:8000/scan \
        -H "Content-Type: application/json" \
        -d "{\"repo_path\": \"$CI_PROJECT_DIR\", \"deep_analysis\": true}" \
        -o scan_results.json
    - |
      CRITICAL=$(jq '.summary.critical_count // 0' scan_results.json)
      if [ "$CRITICAL" -gt 0 ]; then
        echo "Critical vulnerabilities found!"
        exit 1
      fi
  artifacts:
    reports:
      security: scan_results.json
```

### Jenkins Pipeline

```groovy
// Jenkinsfile
pipeline {
    agent { label 'gpu-node' }
    
    stages {
        stage('Security Scan') {
            steps {
                script {
                    def response = sh(
                        script: """
                            curl -X POST http://security-auditor:8000/scan \
                              -H "Content-Type: application/json" \
                              -d '{"repo_path": "${WORKSPACE}", "deep_analysis": true}'
                        """,
                        returnStdout: true
                    )
                    
                    def results = readJSON text: response
                    
                    if (results.summary.critical_count > 0) {
                        error("Critical vulnerabilities found!")
                    }
                }
            }
        }
    }
}
```

## Git Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/bash

echo "🔒 Running security scan..."

# Get changed files
CHANGED_FILES=$(git diff --cached --name-only --diff-filter=ACM | grep -E '\.(py|js|ts|java|go)$')

if [ -z "$CHANGED_FILES" ]; then
    echo "No code files changed"
    exit 0
fi

# Scan changed files
for file in $CHANGED_FILES; do
    RESULT=$(curl -s -X POST http://localhost:8000/scan \
        -H "Content-Type: application/json" \
        -d "{\"repo_path\": \"$file\"}")
    
    CRITICAL=$(echo $RESULT | jq '.summary.critical_count // 0')
    
    if [ "$CRITICAL" -gt 0 ]; then
        echo "❌ Critical vulnerabilities found in $file"
        echo "Run 'git commit --no-verify' to bypass (not recommended)"
        exit 1
    fi
done

echo "✅ No critical vulnerabilities found"
exit 0
```

## Monitoring & Alerts

### Prometheus Metrics

Add to `api.py`:

```python
from prometheus_client import Counter, Histogram, generate_latest

scan_counter = Counter('security_scans_total', 'Total security scans')
vuln_counter = Counter('vulnerabilities_found', 'Vulnerabilities found', ['severity'])
scan_duration = Histogram('scan_duration_seconds', 'Scan duration')

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

### Grafana Dashboard

Import dashboard JSON for visualization of:
- Scan frequency
- Vulnerability trends
- Severity distribution
- Hotspot files
- Developer patterns

## Scaling Considerations

### Horizontal Scaling
- Run multiple NIM instances behind load balancer
- Use Redis for shared cache
- PostgreSQL for centralized learning database

### Performance Tuning
- Adjust `MAX_CONCURRENT_REQUESTS` in config
- Use batch scanning for large repos
- Enable result caching
- Optimize pattern matching rules

## Backup & Recovery

```bash
# Backup learning database
docker exec security-auditor-api \
  sqlite3 /app/data/learning.db ".backup '/backup/learning-$(date +%Y%m%d).db'"

# Restore
docker exec security-auditor-api \
  sqlite3 /app/data/learning.db ".restore '/backup/learning-20240101.db'"
```

## Troubleshooting

### NIM Container Won't Start
```bash
# Check GPU availability
nvidia-smi

# Check Docker GPU support
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi

# View NIM logs
docker-compose logs nim-llm
```

### Out of Memory
- Reduce `BATCH_SIZE` in config
- Use smaller model (7B instead of 13B)
- Increase GPU memory or use model quantization

### Slow Scans
- Enable parallel scanning
- Reduce `deep_analysis` for initial scans
- Cache frequently scanned repositories
