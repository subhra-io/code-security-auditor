#!/bin/bash

# Demo script for Enterprise Code Security Auditor
# Shows the product capabilities in action

set -e

API_BASE="http://localhost:8000"
BOLD='\033[1m'
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BOLD}${BLUE}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Enterprise Code Security Auditor - Live Demo            ║"
echo "║   Powered by NVIDIA NIM                                   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if API is running
echo -e "${YELLOW}Checking if API is running...${NC}"
if ! curl -s "$API_BASE/health" > /dev/null 2>&1; then
    echo -e "${RED}❌ API is not running!${NC}"
    echo "Please start the API first:"
    echo "  python src/api.py"
    exit 1
fi
echo -e "${GREEN}✅ API is running${NC}\n"

# Demo 1: Scan vulnerable code
echo -e "${BOLD}${BLUE}Demo 1: Scanning Vulnerable Code${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Scanning examples/vulnerable_code.py..."
echo ""

SCAN_RESULT=$(curl -s -X POST "$API_BASE/scan" \
  -H "Content-Type: application/json" \
  -d '{"repo_path": "examples", "deep_analysis": true, "developer_id": "demo_user"}')

VULN_COUNT=$(echo $SCAN_RESULT | jq -r '.vulnerabilities_found')
echo -e "${RED}Found $VULN_COUNT vulnerabilities!${NC}\n"

# Show summary
echo -e "${BOLD}Summary by Severity:${NC}"
echo $SCAN_RESULT | jq -r '.summary.by_severity | to_entries[] | "  \(.key): \(.value)"'
echo ""

echo -e "${BOLD}Summary by Type:${NC}"
echo $SCAN_RESULT | jq -r '.summary.by_type | to_entries[] | "  \(.key): \(.value)"'
echo ""

# Show first vulnerability with AI analysis
echo -e "${BOLD}${YELLOW}Sample Vulnerability with AI Analysis:${NC}"
echo $SCAN_RESULT | jq -r '.vulnerabilities[0] | 
  "Type: \(.type)\n" +
  "Severity: \(.severity)\n" +
  "File: \(.file_path):\(.line_number)\n" +
  "Description: \(.description)\n" +
  "\nCode:\n\(.code_snippet)\n" +
  "\nAI Analysis:\n\(.ai_analysis // "Analysis not available")\n"' | head -30

read -p "Press Enter to continue..."
echo ""

# Demo 2: Deep analysis of specific vulnerability
echo -e "${BOLD}${BLUE}Demo 2: Deep Analysis of SQL Injection${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Analyzing SQL injection vulnerability in detail..."
echo ""

ANALYSIS_RESULT=$(curl -s -X POST "$API_BASE/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "file_path": "examples/vulnerable_code.py",
    "line_number": 15,
    "vulnerability_type": "sql_injection",
    "code_snippet": "query = \"SELECT * FROM users WHERE id = \" + user_id\ncursor.execute(query)",
    "developer_level": "intermediate"
  }')

echo -e "${BOLD}Developer-Friendly Explanation:${NC}"
echo $ANALYSIS_RESULT | jq -r '.explanation' | head -40
echo ""

read -p "Press Enter to continue..."
echo ""

# Demo 3: Record a fix
echo -e "${BOLD}${BLUE}Demo 3: Learning from Fixes${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Recording a successful fix to the learning database..."
echo ""

LEARN_RESULT=$(curl -s -X POST "$API_BASE/learn" \
  -H "Content-Type: application/json" \
  -d '{
    "vuln_type": "sql_injection",
    "original_code": "query = \"SELECT * FROM users WHERE id = \" + user_id\ncursor.execute(query)",
    "fixed_code": "cursor.execute(\"SELECT * FROM users WHERE id = ?\", (user_id,))",
    "developer_id": "demo_user"
  }')

echo -e "${GREEN}✅ Fix recorded successfully!${NC}"
echo "The system will now suggest this fix for similar vulnerabilities."
echo ""

read -p "Press Enter to continue..."
echo ""

# Demo 4: Security hotspots
echo -e "${BOLD}${BLUE}Demo 4: Security Hotspots${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Identifying files with recurring vulnerabilities..."
echo ""

HOTSPOTS=$(curl -s "$API_BASE/hotspots")
HOTSPOT_COUNT=$(echo $HOTSPOTS | jq -r '.count')

if [ "$HOTSPOT_COUNT" -gt 0 ]; then
    echo -e "${RED}Found $HOTSPOT_COUNT security hotspots:${NC}\n"
    echo $HOTSPOTS | jq -r '.hotspots[] | 
      "File: \(.file_path)\n" +
      "Vulnerability Type: \(.vuln_type)\n" +
      "Occurrences: \(.occurrence_count)\n" +
      "Max Recurrence: \(.max_recurrence)\n"'
else
    echo -e "${GREEN}No hotspots detected yet. Keep scanning!${NC}"
fi
echo ""

read -p "Press Enter to continue..."
echo ""

# Demo 5: Statistics
echo -e "${BOLD}${BLUE}Demo 5: Security Statistics & Trends${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Retrieving security metrics..."
echo ""

STATS=$(curl -s "$API_BASE/stats")

echo -e "${BOLD}Overall Statistics:${NC}"
echo $STATS | jq -r '
  "Total Vulnerabilities: \(.total_vulnerabilities)\n" +
  "\nBy Severity:" +
  (.by_severity | to_entries[] | "\n  \(.key): \(.value)") +
  "\n\nTop Vulnerability Types:" +
  (.top_types | to_entries[] | "\n  \(.key): \(.value)")
'
echo ""

TREND_COUNT=$(echo $STATS | jq -r '.trend_30_days | length')
if [ "$TREND_COUNT" -gt 0 ]; then
    echo -e "${BOLD}30-Day Trend:${NC}"
    echo $STATS | jq -r '.trend_30_days[] | "  \(.date): \(.count) vulnerabilities"' | tail -7
fi
echo ""

# Demo 6: Compare vulnerable vs secure code
echo -e "${BOLD}${BLUE}Demo 6: Vulnerable vs Secure Code Comparison${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

echo -e "${RED}❌ Vulnerable Code:${NC}"
echo "────────────────────────────────────────────────────────────"
cat examples/vulnerable_code.py | head -20
echo "..."
echo ""

echo -e "${GREEN}✅ Secure Code:${NC}"
echo "────────────────────────────────────────────────────────────"
cat examples/secure_code.py | head -20
echo "..."
echo ""

# Summary
echo -e "${BOLD}${BLUE}"
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    Demo Complete!                          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${BOLD}Key Features Demonstrated:${NC}"
echo "  ✅ Fast pattern-based vulnerability detection"
echo "  ✅ AI-powered deep analysis with natural language explanations"
echo "  ✅ Learning system that adapts to your organization"
echo "  ✅ Security hotspot identification"
echo "  ✅ Comprehensive statistics and trends"
echo "  ✅ Developer-friendly fix suggestions"
echo ""

echo -e "${BOLD}Next Steps:${NC}"
echo "  1. Integrate into your CI/CD pipeline"
echo "  2. Set up pre-commit hooks"
echo "  3. Configure custom security rules"
echo "  4. Train your team on secure coding practices"
echo ""

echo -e "${BOLD}API Documentation:${NC} http://localhost:8000/docs"
echo -e "${BOLD}Architecture Guide:${NC} ARCHITECTURE.md"
echo -e "${BOLD}Deployment Guide:${NC} DEPLOYMENT.md"
echo ""

echo -e "${GREEN}Thank you for trying Enterprise Code Security Auditor!${NC}"
