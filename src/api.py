from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
from dataclasses import asdict

from scanner import CodeScanner
from analyzer import VulnerabilityAnalyzer
from learning import LearningEngine

app = FastAPI(
    title="Enterprise Code Security Auditor",
    description="AI-powered code security scanner using NVIDIA NIM",
    version="1.0.0"
)

# Initialize components
scanner = CodeScanner()
analyzer = VulnerabilityAnalyzer()
learning = LearningEngine()

# Request/Response models
class ScanRequest(BaseModel):
    repo_path: str
    deep_analysis: bool = True
    developer_id: Optional[str] = None

class AnalyzeRequest(BaseModel):
    file_path: str
    line_number: int
    vulnerability_type: str
    code_snippet: str
    developer_level: str = "intermediate"

class LearnRequest(BaseModel):
    vuln_type: str
    original_code: str
    fixed_code: str
    developer_id: Optional[str] = None

@app.get("/")
async def root():
    return {
        "service": "Enterprise Code Security Auditor",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "nim_connected": True}

@app.post("/scan")
async def scan_repository(request: ScanRequest, background_tasks: BackgroundTasks):
    """Scan a repository for security vulnerabilities"""
    try:
        # Quick scan with pattern matching
        vulnerabilities = scanner.scan_repository(request.repo_path)
        
        if not vulnerabilities:
            return {
                "status": "success",
                "vulnerabilities_found": 0,
                "message": "No vulnerabilities detected"
            }
        
        # Convert to dict
        vuln_dicts = [asdict(v) for v in vulnerabilities]
        
        # Record in learning database
        for vuln in vuln_dicts:
            background_tasks.add_task(
                learning.record_vulnerability,
                vuln,
                request.developer_id
            )
        
        # Deep analysis if requested
        if request.deep_analysis:
            analyzed = analyzer.batch_analyze(vuln_dicts)
            return {
                "status": "success",
                "vulnerabilities_found": len(analyzed),
                "vulnerabilities": analyzed,
                "summary": _generate_summary(analyzed)
            }
        
        return {
            "status": "success",
            "vulnerabilities_found": len(vuln_dicts),
            "vulnerabilities": vuln_dicts
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze")
async def analyze_vulnerability(request: AnalyzeRequest):
    """Deep analysis of a specific vulnerability"""
    try:
        vulnerability = {
            "file_path": request.file_path,
            "line_number": request.line_number,
            "type": request.vulnerability_type,
            "code_snippet": request.code_snippet,
            "severity": "unknown",
            "description": f"{request.vulnerability_type} detected"
        }
        
        # Get AI explanation
        explanation = analyzer.explain_to_developer(
            vulnerability,
            request.developer_level
        )
        
        # Get similar fixes from history
        similar_fixes = learning.get_similar_fixes(request.vulnerability_type)
        
        return {
            "explanation": explanation,
            "similar_fixes": similar_fixes,
            "vulnerability": vulnerability
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/learn")
async def record_fix(request: LearnRequest):
    """Record a successful vulnerability fix"""
    try:
        learning.record_fix(
            request.vuln_type,
            request.original_code,
            request.fixed_code
        )
        
        return {
            "status": "success",
            "message": "Fix recorded successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/hotspots")
async def get_hotspots():
    """Get files with recurring vulnerabilities"""
    try:
        hotspots = learning.get_hotspots()
        return {
            "hotspots": hotspots,
            "count": len(hotspots)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_statistics():
    """Get security statistics and trends"""
    try:
        stats = learning.get_statistics()
        return stats
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/developer/{developer_id}/patterns")
async def get_developer_patterns(developer_id: str):
    """Get vulnerability patterns for a specific developer"""
    try:
        patterns = learning.get_developer_patterns(developer_id)
        return {
            "developer_id": developer_id,
            "patterns": patterns
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _generate_summary(vulnerabilities: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate summary of scan results"""
    severity_counts = {}
    type_counts = {}
    
    for vuln in vulnerabilities:
        severity = vuln.get('severity', 'unknown')
        vuln_type = vuln.get('type', 'unknown')
        
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
        type_counts[vuln_type] = type_counts.get(vuln_type, 0) + 1
    
    return {
        "total": len(vulnerabilities),
        "by_severity": severity_counts,
        "by_type": type_counts,
        "critical_count": severity_counts.get('critical', 0),
        "high_count": severity_counts.get('high', 0)
    }

if __name__ == "__main__":
    print("Starting Enterprise Code Security Auditor...")
    print("API will be available at http://localhost:8000")
    print("API docs at http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
