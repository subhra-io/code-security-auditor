# Enterprise Code Security Auditor

AI-powered code security scanner using NVIDIA NIM for on-premises deployment.

## Features

- **Continuous Scanning**: Monitor codebases for security vulnerabilities in real-time
- **Natural Language Explanations**: Get clear explanations of security issues
- **Smart Fix Suggestions**: AI-generated patches for common vulnerabilities
- **Learning System**: Adapts to your organization's coding patterns and past vulnerabilities
- **Privacy-First**: Runs entirely on your infrastructure - code never leaves your network

## Architecture

- **NVIDIA NIM**: Self-hosted LLM for vulnerability analysis
- **Pattern Matching**: Fast initial scan using security rules
- **AI Analysis**: Deep analysis of complex vulnerabilities
- **Learning Engine**: Builds organization-specific security knowledge

## Quick Start

### Prerequisites

- Docker & Docker Compose
- NVIDIA GPU with 16GB+ VRAM
- NVIDIA Container Toolkit
- NGC API Key (get from https://ngc.nvidia.com)

### Setup

1. Set your NGC API key:
```bash
export NGC_API_KEY="your_api_key_here"
```

2. Start the NIM container:
```bash
docker-compose up -d
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Run the scanner:
```bash
python src/api.py
```

5. Scan a repository:
```bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "/path/to/your/code"}'
```

## API Endpoints

- `POST /scan` - Scan a codebase
- `GET /vulnerabilities` - List found vulnerabilities
- `POST /analyze` - Deep analysis of specific vulnerability
- `POST /learn` - Add resolved vulnerability to learning database
- `GET /stats` - Security statistics and trends

## Supported Languages

Python, JavaScript, TypeScript, Java, Go, C/C++, PHP, Ruby, Rust

## License

MIT
