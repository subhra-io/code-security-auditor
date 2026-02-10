import os
import re
import json
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

@dataclass
class Vulnerability:
    file_path: str
    line_number: int
    severity: str
    type: str
    description: str
    code_snippet: str
    pattern_matched: str
    
class CodeScanner:
    def __init__(self, rules_path: str = "rules/security_patterns.json"):
        with open(rules_path, 'r') as f:
            self.rules = json.load(f)
        
        self.language_extensions = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.go': 'go',
            '.php': 'php',
            '.rb': 'ruby',
            '.rs': 'rust',
            '.c': 'c',
            '.cpp': 'cpp',
            '.h': 'c',
            '.hpp': 'cpp'
        }
    
    def scan_repository(self, repo_path: str) -> List[Vulnerability]:
        """Scan entire repository for vulnerabilities"""
        vulnerabilities = []
        repo_path = Path(repo_path)
        
        for file_path in self._get_code_files(repo_path):
            vulns = self.scan_file(str(file_path))
            vulnerabilities.extend(vulns)
        
        return vulnerabilities
    
    def scan_file(self, file_path: str) -> List[Vulnerability]:
        """Scan a single file for vulnerabilities"""
        vulnerabilities = []
        file_path = Path(file_path)
        
        if not file_path.exists():
            return vulnerabilities
        
        language = self._detect_language(file_path)
        if not language:
            return vulnerabilities
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return vulnerabilities
        
        for vuln_type, rule in self.rules.items():
            if language not in rule['languages']:
                continue
            
            for pattern in rule['patterns']:
                for line_num, line in enumerate(lines, 1):
                    if re.search(pattern, line, re.IGNORECASE):
                        vulnerabilities.append(Vulnerability(
                            file_path=str(file_path),
                            line_number=line_num,
                            severity=rule['severity'],
                            type=vuln_type,
                            description=rule['description'],
                            code_snippet=self._get_context(lines, line_num),
                            pattern_matched=pattern
                        ))
        
        return vulnerabilities
    
    def _get_code_files(self, repo_path: Path) -> List[Path]:
        """Get all code files in repository"""
        code_files = []
        exclude_dirs = {'.git', 'node_modules', 'venv', '__pycache__', 'dist', 'build', '.next'}
        
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix in self.language_extensions:
                    code_files.append(file_path)
        
        return code_files
    
    def _detect_language(self, file_path: Path) -> str:
        """Detect programming language from file extension"""
        return self.language_extensions.get(file_path.suffix, '')
    
    def _get_context(self, lines: List[str], line_num: int, context_lines: int = 2) -> str:
        """Get code snippet with context around the vulnerable line"""
        start = max(0, line_num - context_lines - 1)
        end = min(len(lines), line_num + context_lines)
        
        snippet = []
        for i in range(start, end):
            prefix = ">>> " if i == line_num - 1 else "    "
            snippet.append(f"{prefix}{i+1}: {lines[i].rstrip()}")
        
        return "\n".join(snippet)
