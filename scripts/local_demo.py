#!/usr/bin/env python3
"""
Local demo without GPU/NIM - shows the scanner working
"""
import sys
sys.path.insert(0, 'src')

from scanner import CodeScanner
from dataclasses import asdict

print("🔒 Enterprise Code Security Auditor - Local Demo")
print("=" * 60)
print()

# Initialize scanner
print("📦 Initializing scanner...")
scanner = CodeScanner()
print("✅ Scanner ready")
print()

# Scan vulnerable code
print("🔍 Scanning examples/vulnerable_code.py...")
vulnerabilities = scanner.scan_file('examples/vulnerable_code.py')
print(f"✅ Scan complete - Found {len(vulnerabilities)} vulnerabilities")
print()

# Show results
print("📊 VULNERABILITY REPORT")
print("=" * 60)
print()

severity_counts = {}
for vuln in vulnerabilities:
    severity_counts[vuln.severity] = severity_counts.get(vuln.severity, 0) + 1

print("Summary by Severity:")
for severity, count in sorted(severity_counts.items(), key=lambda x: {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}.get(x[0], 4)):
    print(f"  {severity.upper()}: {count}")
print()

print("Detailed Vulnerabilities:")
print("-" * 60)
for i, vuln in enumerate(vulnerabilities, 1):
    print(f"\n{i}. {vuln.type.upper().replace('_', ' ')}")
    print(f"   Severity: {vuln.severity}")
    print(f"   Location: {vuln.file_path}:{vuln.line_number}")
    print(f"   Description: {vuln.description}")
    print(f"\n   Code:")
    for line in vuln.code_snippet.split('\n'):
        print(f"   {line}")

print()
print("=" * 60)
print("✅ Demo Complete!")
print()
print("💡 This demo shows the pattern-based scanner working.")
print("   For AI-powered analysis, you need:")
print("   1. NVIDIA GPU (16GB+ VRAM)")
print("   2. NGC API key from https://ngc.nvidia.com")
print("   3. Run: ./scripts/quick_start.sh")
print()
print("📚 Documentation: START_HERE.md")
