# Quick Reference Guide

## 🚀 One-Line Setup

```bash
export NGC_API_KEY="your_key" && ./scripts/quick_start.sh
```

## 📡 API Endpoints

### Scan Repository
```bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "/path/to/repo", "deep_analysis": true}'
```

### Analyze Vulnerability
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "app.py",
    "line_number": 42,
    "vulnerability_type": "sql_injection",
    "code_snippet": "code here"
  }'
```

### Record Fix
```bash
curl -X POST http://localhost:8000/learn \
  -H "Content-Type: application/json" \
  -d '{
    "vuln_type": "sql_injection",
    "original_code": "bad",
    "fixed_code": "good"
  }'
```

### Get Statistics
```bash
curl http://localhost:8000/stats
```

### Get Hotspots
```bash
curl http://localhost:8000/hotspots
```

### Developer Patterns
```bash
curl http://localhost:8000/developer/{dev_id}/patterns
```

## 🔧 Configuration

### NIM Settings (`config/nim-config.env`)
```bash
NGC_API_KEY=your_key
MODEL_NAME=meta/llama-3.1-8b-instruct
MAX_TOKENS=2048
TEMPERATURE=0.1
```

### Custom Rules (`rules/security_patterns.json`)
```json
{
  "rule_name": {
    "severity": "critical|high|medium|low",
    "patterns": ["regex1", "regex2"],
    "description": "What it detects",
    "languages": ["python", "javascript"]
  }
}
```

## 🐳 Docker Commands

### Start Services
```bash
docker-compose up -d
```

### Stop Services
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f nim-llm
docker-compose logs -f security-auditor
```

### Restart NIM
```bash
docker-compose restart nim-llm
```

## 🔍 Vulnerability Types

| Type | Severity | Description |
|------|----------|-------------|
| `sql_injection` | Critical | SQL injection vulnerabilities |
| `command_injection` | Critical | OS command injection |
| `hardcoded_secrets` | Critical | Credentials in code |
| `insecure_deserialization` | Critical | Unsafe object deserialization |
| `xss` | High | Cross-site scripting |
| `path_traversal` | High | File path manipulation |
| `weak_crypto` | Medium | Weak cryptographic algorithms |

## 🎯 Severity Levels

- **Critical**: Immediate action required (RCE, data breach)
- **High**: Serious security risk (XSS, injection)
- **Medium**: Should be fixed (weak crypto)
- **Low**: Best practice violation

## 🔗 Integration Examples

### Git Pre-commit Hook
```bash
#!/bin/bash
curl -s -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d "{\"repo_path\": \"$(pwd)\"}" | \
  jq -e '.summary.critical_count == 0' || exit 1
```

### GitHub Actions
```yaml
- name: Security Scan
  run: |
    curl -X POST http://security-auditor:8000/scan \
      -H "Content-Type: application/json" \
      -d '{"repo_path": "${{ github.workspace }}"}'
```

### GitLab CI
```yaml
security_scan:
  script:
    - curl -X POST http://security-auditor:8000/scan
        -H "Content-Type: application/json"
        -d "{\"repo_path\": \"$CI_PROJECT_DIR\"}"
```

## 🐛 Troubleshooting

### NIM Won't Start
```bash
# Check GPU
nvidia-smi

# Check Docker GPU
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi

# View logs
docker-compose logs nim-llm
```

### Out of Memory
```bash
# Reduce batch size in config/nim-config.env
BATCH_SIZE=4

# Restart
docker-compose restart nim-llm
```

### Slow Scans
```bash
# Disable deep analysis
{"repo_path": "/path", "deep_analysis": false}

# Scan specific files only
{"repo_path": "/path/to/file.py"}
```

## 📊 Monitoring

### Health Check
```bash
curl http://localhost:8000/health
curl http://localhost:8001/v1/health  # NIM
```

### Statistics
```bash
# Overall stats
curl http://localhost:8000/stats

# Hotspots
curl http://localhost:8000/hotspots

# Developer patterns
curl http://localhost:8000/developer/dev123/patterns
```

## 🎓 Supported Languages

- Python (.py)
- JavaScript (.js)
- TypeScript (.ts)
- Java (.java)
- Go (.go)
- PHP (.php)
- Ruby (.rb)
- Rust (.rs)
- C/C++ (.c, .cpp, .h, .hpp)

## 📚 Documentation

- **Getting Started**: [GETTING_STARTED.md](GETTING_STARTED.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Deployment**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Roadmap**: [PRODUCT_ROADMAP.md](PRODUCT_ROADMAP.md)
- **API Docs**: http://localhost:8000/docs

## 🆘 Common Issues

### "Connection refused"
- Check if API is running: `curl http://localhost:8000/health`
- Start API: `python src/api.py`

### "NIM not responding"
- Wait 2-3 minutes for NIM to start
- Check logs: `docker-compose logs nim-llm`
- Verify GPU: `nvidia-smi`

### "No vulnerabilities found"
- Check file extensions are supported
- Verify patterns in `rules/security_patterns.json`
- Try example: `curl -X POST http://localhost:8000/scan -d '{"repo_path": "examples"}'`

## 💡 Tips & Tricks

### Fast Scanning
```bash
# Scan without AI analysis
{"repo_path": "/path", "deep_analysis": false}
```

### Detailed Analysis
```bash
# Get developer-friendly explanation
{"developer_level": "junior|intermediate|senior"}
```

### Learning Mode
```bash
# Record every fix to improve suggestions
curl -X POST http://localhost:8000/learn -d '{...}'
```

### Custom Rules
```bash
# Add organization-specific patterns
# Edit rules/security_patterns.json
```

## 🔐 Security Best Practices

1. **Run on internal network only**
2. **Use TLS for production**
3. **Rotate NGC API keys regularly**
4. **Backup learning database**
5. **Monitor access logs**
6. **Keep NIM container updated**

## 📞 Support

- **Docs**: Check documentation files
- **Issues**: GitHub issues
- **Email**: support@security-auditor.ai
- **Demo**: `./scripts/demo.sh`

---

**Quick Links**
- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Stats: http://localhost:8000/stats
