#!/usr/bin/env python3
"""
Test script for the security auditor
"""
import sys
import requests
import json
from pathlib import Path

API_BASE = "http://localhost:8000"

def test_health():
    """Test API health"""
    print("🏥 Testing API health...")
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✅ API is healthy")
            return True
        else:
            print(f"❌ API returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return False

def test_scan():
    """Test repository scanning"""
    print("\n🔍 Testing repository scan...")
    try:
        response = requests.post(
            f"{API_BASE}/scan",
            json={
                "repo_path": "examples",
                "deep_analysis": True,
                "developer_id": "test_dev"
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Scan completed")
            print(f"   Found {data['vulnerabilities_found']} vulnerabilities")
            
            if data['vulnerabilities_found'] > 0:
                print("\n📊 Summary:")
                summary = data.get('summary', {})
                print(f"   By Severity: {summary.get('by_severity', {})}")
                print(f"   By Type: {summary.get('by_type', {})}")
                
                print("\n🔴 Sample Vulnerabilities:")
                for vuln in data['vulnerabilities'][:3]:
                    print(f"\n   Type: {vuln['type']}")
                    print(f"   Severity: {vuln['severity']}")
                    print(f"   File: {vuln['file_path']}:{vuln['line_number']}")
                    if 'ai_analysis' in vuln:
                        print(f"   AI Analysis: {vuln['ai_analysis'][:200]}...")
            
            return True
        else:
            print(f"❌ Scan failed with status {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    
    except Exception as e:
        print(f"❌ Scan failed: {e}")
        return False

def test_analyze():
    """Test vulnerability analysis"""
    print("\n🧠 Testing vulnerability analysis...")
    try:
        response = requests.post(
            f"{API_BASE}/analyze",
            json={
                "file_path": "examples/vulnerable_code.py",
                "line_number": 15,
                "vulnerability_type": "sql_injection",
                "code_snippet": 'query = "SELECT * FROM users WHERE id = " + user_id',
                "developer_level": "intermediate"
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Analysis completed")
            print(f"\n📝 Explanation:\n{data['explanation'][:300]}...")
            
            if data.get('similar_fixes'):
                print(f"\n💡 Found {len(data['similar_fixes'])} similar fixes from history")
            
            return True
        else:
            print(f"❌ Analysis failed with status {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return False

def test_learn():
    """Test learning from fixes"""
    print("\n📚 Testing learning system...")
    try:
        response = requests.post(
            f"{API_BASE}/learn",
            json={
                "vuln_type": "sql_injection",
                "original_code": 'query = "SELECT * FROM users WHERE id = " + user_id',
                "fixed_code": 'cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))',
                "developer_id": "test_dev"
            }
        )
        
        if response.status_code == 200:
            print("✅ Fix recorded successfully")
            return True
        else:
            print(f"❌ Learning failed with status {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Learning failed: {e}")
        return False

def test_stats():
    """Test statistics endpoint"""
    print("\n📈 Testing statistics...")
    try:
        response = requests.get(f"{API_BASE}/stats")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Statistics retrieved")
            print(f"   Total vulnerabilities: {data.get('total_vulnerabilities', 0)}")
            print(f"   By severity: {data.get('by_severity', {})}")
            return True
        else:
            print(f"❌ Stats failed with status {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Stats failed: {e}")
        return False

def main():
    print("🔒 Enterprise Code Security Auditor - Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("Repository Scan", test_scan),
        ("Vulnerability Analysis", test_analyze),
        ("Learning System", test_learn),
        ("Statistics", test_stats)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print(f"\n{passed}/{total} tests passed")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
