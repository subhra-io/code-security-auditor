# Getting Started with Enterprise Code Security Auditor

## What is This?

An AI-powered code security scanner that runs entirely on your infrastructure using NVIDIA NIM. It finds vulnerabilities, explains them in plain English, suggests fixes, and learns from your organization's patterns.

## Why Use This?

- **Privacy**: Your code never leaves your network
- **Smart**: AI explains vulnerabilities like a security mentor
- **Learning**: Adapts to your team's coding patterns
- **Fast**: GPU-accelerated scanning
- **Integrated**: Works with your existing tools

## Quick Start (5 Minutes)

### 1. Prerequisites Check

```bash
# Check if you have Docker
docker --version

# Check if you have NVIDIA GPU
nvidia-smi

# Check if you have Python
python3 --version
```

### 2. Get NGC API Key

1. Go to https://ngc.nvidia.com/setup/api-key
2. Sign up (free)
3. Generate API key
4. Copy it

### 3. Run the Setup

```bash
# Clone the repo
cd code-security-auditor

# Set your API key
export NGC_API_KEY="your_key_here"

# Run quick start
./scripts/quick_start.sh
```

This will:
- Start NVIDIA NIM container
- Install Python dependencies
- Start the API server
- Run a test scan

### 4. Try It Out

```bash
# Scan the example vulnerable code
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "examples", "deep_analysis": true}'

# Or run the interactive demo
./scripts/demo.sh
```

## What You'll See

The scanner will find vulnerabilities like:

```
Type: sql_injection
Severity: critical
File: vulnerable_code.py:15

AI Analysis:
This code is vulnerable to SQL injection because it concatenates
user input directly into the SQL query. An attacker could input
something like "1 OR 1=1" to access all user records.

Suggested Fix:
Use parameterized queries instead:
cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

## Common Use Cases

### 1. Scan Your Repository

```bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "/path/to/your/repo", "deep_analysis": true}'
```

### 2. Get Detailed Analysis

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "app.py",
    "line_number": 42,
    "vulnerability_type": "sql_injection",
    "code_snippet": "your code here",
    "developer_level": "intermediate"
  }'
```

### 3. Record a Fix

```bash
curl -X POST http://localhost:8000/learn \
  -H "Content-Type: application/json" \
  -d '{
    "vuln_type": "sql_injection",
    "original_code": "bad code",
    "fixed_code": "good code"
  }'
```

### 4. View Statistics

```bash
curl http://localhost:8000/stats
```

## Integration Examples

### Git Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/bash
curl -X POST http://localhost:8000/scan \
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

### VS Code Task

```json
{
  "label": "Security Scan",
  "type": "shell",
  "command": "curl -X POST http://localhost:8000/scan -H 'Content-Type: application/json' -d '{\"repo_path\": \"${workspaceFolder}\"}'"
}
```

## Understanding Results

### Severity Levels

- **Critical**: Immediate action required (RCE, SQL injection)
- **High**: Serious security risk (XSS, path traversal)
- **Medium**: Should be fixed (weak crypto, info disclosure)
- **Low**: Best practice violation

### Vulnerability Types

- `sql_injection`: SQL injection vulnerabilities
- `xss`: Cross-site scripting
- `command_injection`: OS command injection
- `path_traversal`: File path manipulation
- `hardcoded_secrets`: Credentials in code
- `insecure_deserialization`: Unsafe object deserialization
- `weak_crypto`: Weak cryptographic algorithms

## Customization

### Add Custom Rules

Edit `rules/security_patterns.json`:

```json
{
  "my_custom_rule": {
    "severity": "high",
    "patterns": ["dangerous_function\\("],
    "description": "Use of dangerous function",
    "languages": ["python"]
  }
}
```

### Adjust AI Behavior

Edit `config/nim-config.env`:

```bash
TEMPERATURE=0.1  # Lower = more focused, Higher = more creative
MAX_TOKENS=2048  # Length of AI responses
```

## Troubleshooting

### "NIM container won't start"

```bash
# Check GPU
nvidia-smi

# Check Docker GPU support
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi

# View logs
docker-compose logs nim-llm
```

### "Out of memory"

- Reduce `BATCH_SIZE` in config
- Close other GPU applications
- Use a smaller model

### "Scans are slow"

- Disable `deep_analysis` for quick scans
- Scan specific files instead of entire repo
- Add more GPU instances

## Next Steps

1. **Read the Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)
2. **Deploy to Production**: See [DEPLOYMENT.md](DEPLOYMENT.md)
3. **Check the Roadmap**: See [PRODUCT_ROADMAP.md](PRODUCT_ROADMAP.md)
4. **Run Tests**: `python scripts/test_scanner.py`
5. **View API Docs**: http://localhost:8000/docs

## Support

- **Documentation**: Check the docs folder
- **Issues**: Open a GitHub issue
- **Questions**: Start a discussion
- **Enterprise**: Contact sales@security-auditor.ai

## What's Next?

- Set up CI/CD integration
- Configure pre-commit hooks
- Train your team on secure coding
- Customize rules for your stack
- Monitor security trends

Happy secure coding! 🔒
