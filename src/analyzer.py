import os
from typing import Dict, Any, List
from openai import OpenAI

class VulnerabilityAnalyzer:
    def __init__(self, nim_endpoint: str = "http://localhost:8001/v1"):
        self.client = OpenAI(
            base_url=nim_endpoint,
            api_key="not-used"  # NIM doesn't require API key for local deployment
        )
        self.model = "meta/llama-3.1-8b-instruct"
    
    def analyze_vulnerability(self, vulnerability: Dict[str, Any]) -> Dict[str, Any]:
        """Deep analysis of a vulnerability using LLM"""
        
        prompt = self._build_analysis_prompt(vulnerability)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a security expert analyzing code vulnerabilities. Provide clear, actionable explanations and fixes."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,
                max_tokens=1024
            )
            
            analysis = response.choices[0].message.content
            
            return {
                **vulnerability,
                "ai_analysis": analysis,
                "suggested_fix": self._extract_fix(analysis),
                "risk_assessment": self._assess_risk(vulnerability, analysis)
            }
        
        except Exception as e:
            return {
                **vulnerability,
                "ai_analysis": f"Analysis failed: {str(e)}",
                "suggested_fix": None,
                "risk_assessment": "unknown"
            }
    
    def batch_analyze(self, vulnerabilities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze multiple vulnerabilities"""
        return [self.analyze_vulnerability(v) for v in vulnerabilities]
    
    def explain_to_developer(self, vulnerability: Dict[str, Any], developer_level: str = "intermediate") -> str:
        """Generate developer-friendly explanation"""
        
        prompt = f"""
Explain this security vulnerability to a {developer_level} developer:

Type: {vulnerability['type']}
Severity: {vulnerability['severity']}
File: {vulnerability['file_path']}
Line: {vulnerability['line_number']}

Code:
{vulnerability['code_snippet']}

Provide:
1. What the vulnerability is in simple terms
2. Why it's dangerous with a real-world example
3. How to fix it with code example
4. Best practices to prevent it

Keep it conversational and practical.
"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a friendly security mentor explaining vulnerabilities to developers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1024
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"Explanation generation failed: {str(e)}"
    
    def _build_analysis_prompt(self, vulnerability: Dict[str, Any]) -> str:
        return f"""
Analyze this security vulnerability:

Type: {vulnerability['type']}
Severity: {vulnerability['severity']}
Description: {vulnerability['description']}
File: {vulnerability['file_path']}
Line: {vulnerability['line_number']}

Code snippet:
{vulnerability['code_snippet']}

Provide:
1. Detailed explanation of the vulnerability
2. Potential attack vectors
3. Specific code fix with example
4. Additional security recommendations

Be concise and actionable.
"""
    
    def _extract_fix(self, analysis: str) -> str:
        """Extract suggested fix from analysis"""
        # Simple extraction - look for code blocks or fix sections
        if "```" in analysis:
            parts = analysis.split("```")
            if len(parts) >= 3:
                return parts[1].strip()
        return None
    
    def _assess_risk(self, vulnerability: Dict[str, Any], analysis: str) -> str:
        """Assess overall risk level"""
        severity_map = {
            "critical": 10,
            "high": 7,
            "medium": 4,
            "low": 2
        }
        
        base_score = severity_map.get(vulnerability['severity'], 5)
        
        # Adjust based on analysis content
        if any(word in analysis.lower() for word in ["remote code execution", "rce", "critical"]):
            base_score = min(10, base_score + 2)
        
        if base_score >= 8:
            return "critical"
        elif base_score >= 6:
            return "high"
        elif base_score >= 4:
            return "medium"
        else:
            return "low"
