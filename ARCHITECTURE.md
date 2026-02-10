# Architecture Overview

## System Components

### 1. Code Scanner (`scanner.py`)
Fast pattern-based vulnerability detection using regex rules.

**Features:**
- Multi-language support (Python, JS, Java, Go, etc.)
- Pattern-based detection for common vulnerabilities
- Context extraction around vulnerable code
- Recursive repository scanning

**Flow:**
```
Repository → File Discovery → Language Detection → Pattern Matching → Vulnerabilities
```

### 2. AI Analyzer (`analyzer.py`)
Deep vulnerability analysis using NVIDIA NIM LLM.

**Features:**
- Natural language explanations
- Context-aware fix suggestions
- Risk assessment
- Developer-level adaptive explanations

**Flow:**
```
Vulnerability → LLM Analysis → Explanation + Fix + Risk Score
```

### 3. Learning Engine (`learning.py`)
Organization-specific learning from past vulnerabilities.

**Features:**
- Vulnerability history tracking
- Fix effectiveness scoring
- Hotspot identification
- Developer pattern analysis
- Recurrence detection

**Database Schema:**
- `vulnerabilities`: Historical vulnerability records
- `patterns`: Custom detection patterns
- `fixes`: Successful fix repository

### 4. REST API (`api.py`)
FastAPI-based service for integration.

**Endpoints:**
- `POST /scan` - Scan repository
- `POST /analyze` - Deep analysis
- `POST /learn` - Record fix
- `GET /hotspots` - Get recurring issues
- `GET /stats` - Security metrics
- `GET /developer/{id}/patterns` - Developer insights

## Data Flow

```
┌─────────────┐
│   Code      │
│ Repository  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Scanner   │ ◄── Security Rules
│  (Pattern)  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│Vulnerabilities│
└──────┬──────┘
       │
       ├──────────────┐
       ▼              ▼
┌─────────────┐  ┌──────────┐
│  AI Analyzer│  │ Learning │
│  (NIM LLM)  │  │  Engine  │
└──────┬──────┘  └────┬─────┘
       │              │
       ▼              ▼
┌─────────────────────┐
│   Results + Fixes   │
│  + Recommendations  │
└─────────────────────┘
```

## NVIDIA NIM Integration

### Deployment
- Self-hosted LLM container
- OpenAI-compatible API
- GPU-accelerated inference
- Local model caching

### Model Selection
- Default: Llama 3.1 8B Instruct
- Optimized for code understanding
- Low latency for real-time analysis

### API Usage
```python
client = OpenAI(
    base_url="http://localhost:8001/v1",
    api_key="not-used"
)

response = client.chat.completions.create(
    model="meta/llama-3.1-8b-instruct",
    messages=[...],
    temperature=0.1
)
```

## Security Considerations

### Privacy
- All code stays on-premises
- No external API calls
- Local LLM inference
- Encrypted database storage

### Performance
- Fast pattern matching (< 1s per file)
- Parallel file scanning
- Async API operations
- Cached LLM responses

### Scalability
- Horizontal scaling via load balancer
- Multiple NIM instances
- Database sharding
- Queue-based processing for large repos

## Extension Points

### Custom Rules
Add patterns to `rules/security_patterns.json`:
```json
{
  "custom_vuln": {
    "severity": "high",
    "patterns": ["regex_pattern"],
    "description": "Description",
    "languages": ["python"]
  }
}
```

### Custom Analyzers
Extend `VulnerabilityAnalyzer` class:
```python
class CustomAnalyzer(VulnerabilityAnalyzer):
    def analyze_custom(self, code):
        # Custom analysis logic
        pass
```

### Integration Hooks
- Git pre-commit hooks
- CI/CD pipeline integration
- IDE plugins
- Webhook notifications

## Future Enhancements

1. **Multi-Model Support**: Use different models for different languages
2. **Visual Dashboard**: Web UI for vulnerability tracking
3. **Auto-Fix**: Automatic PR generation with fixes
4. **Team Analytics**: Team-wide security metrics
5. **Compliance Reports**: Generate audit reports
6. **Real-time Monitoring**: Watch mode for active development
