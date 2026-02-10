import json
import sqlite3
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

class LearningEngine:
    """Learn from organization's past vulnerabilities and coding patterns"""
    
    def __init__(self, db_path: str = "data/learning.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize learning database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vulnerabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vuln_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                file_path TEXT,
                code_pattern TEXT,
                fix_applied TEXT,
                developer_id TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                recurrence_count INTEGER DEFAULT 1
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patterns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pattern_type TEXT NOT NULL,
                pattern_regex TEXT NOT NULL,
                description TEXT,
                false_positive_rate REAL DEFAULT 0.0,
                detection_count INTEGER DEFAULT 0,
                confirmed_count INTEGER DEFAULT 0
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fixes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vuln_type TEXT NOT NULL,
                original_code TEXT,
                fixed_code TEXT,
                effectiveness_score REAL DEFAULT 0.0,
                usage_count INTEGER DEFAULT 0
            )
        """)
        
        conn.commit()
        conn.close()
    
    def record_vulnerability(self, vulnerability: Dict[str, Any], developer_id: str = None):
        """Record a detected vulnerability"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if similar vulnerability exists
        cursor.execute("""
            SELECT id, recurrence_count FROM vulnerabilities
            WHERE vuln_type = ? AND file_path = ?
            ORDER BY timestamp DESC LIMIT 1
        """, (vulnerability['type'], vulnerability['file_path']))
        
        existing = cursor.fetchone()
        
        if existing:
            # Update recurrence count
            cursor.execute("""
                UPDATE vulnerabilities
                SET recurrence_count = recurrence_count + 1,
                    timestamp = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (existing[0],))
        else:
            # Insert new vulnerability
            cursor.execute("""
                INSERT INTO vulnerabilities (vuln_type, severity, file_path, code_pattern, developer_id)
                VALUES (?, ?, ?, ?, ?)
            """, (
                vulnerability['type'],
                vulnerability['severity'],
                vulnerability['file_path'],
                vulnerability.get('code_snippet', ''),
                developer_id
            ))
        
        conn.commit()
        conn.close()
    
    def record_fix(self, vuln_type: str, original_code: str, fixed_code: str):
        """Record a successful fix"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO fixes (vuln_type, original_code, fixed_code, usage_count)
            VALUES (?, ?, ?, 1)
            ON CONFLICT(vuln_type, original_code) DO UPDATE SET
                usage_count = usage_count + 1,
                effectiveness_score = effectiveness_score + 0.1
        """, (vuln_type, original_code, fixed_code))
        
        conn.commit()
        conn.close()
    
    def get_similar_fixes(self, vuln_type: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get similar fixes from history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT original_code, fixed_code, effectiveness_score, usage_count
            FROM fixes
            WHERE vuln_type = ?
            ORDER BY effectiveness_score DESC, usage_count DESC
            LIMIT ?
        """, (vuln_type, limit))
        
        fixes = []
        for row in cursor.fetchall():
            fixes.append({
                'original_code': row[0],
                'fixed_code': row[1],
                'effectiveness_score': row[2],
                'usage_count': row[3]
            })
        
        conn.close()
        return fixes
    
    def get_hotspots(self) -> List[Dict[str, Any]]:
        """Identify files/patterns with recurring vulnerabilities"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT file_path, vuln_type, COUNT(*) as count, MAX(recurrence_count) as max_recurrence
            FROM vulnerabilities
            GROUP BY file_path, vuln_type
            HAVING count > 2
            ORDER BY count DESC, max_recurrence DESC
            LIMIT 10
        """)
        
        hotspots = []
        for row in cursor.fetchall():
            hotspots.append({
                'file_path': row[0],
                'vuln_type': row[1],
                'occurrence_count': row[2],
                'max_recurrence': row[3]
            })
        
        conn.close()
        return hotspots
    
    def get_developer_patterns(self, developer_id: str) -> Dict[str, Any]:
        """Analyze vulnerability patterns for specific developer"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT vuln_type, COUNT(*) as count, AVG(recurrence_count) as avg_recurrence
            FROM vulnerabilities
            WHERE developer_id = ?
            GROUP BY vuln_type
            ORDER BY count DESC
        """, (developer_id,))
        
        patterns = {}
        for row in cursor.fetchall():
            patterns[row[0]] = {
                'count': row[1],
                'avg_recurrence': row[2]
            }
        
        conn.close()
        return patterns
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall security statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total vulnerabilities
        cursor.execute("SELECT COUNT(*) FROM vulnerabilities")
        total_vulns = cursor.fetchone()[0]
        
        # By severity
        cursor.execute("""
            SELECT severity, COUNT(*) as count
            FROM vulnerabilities
            GROUP BY severity
        """)
        by_severity = {row[0]: row[1] for row in cursor.fetchall()}
        
        # By type
        cursor.execute("""
            SELECT vuln_type, COUNT(*) as count
            FROM vulnerabilities
            GROUP BY vuln_type
            ORDER BY count DESC
            LIMIT 5
        """)
        top_types = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Trend (last 30 days)
        cursor.execute("""
            SELECT DATE(timestamp) as date, COUNT(*) as count
            FROM vulnerabilities
            WHERE timestamp >= datetime('now', '-30 days')
            GROUP BY DATE(timestamp)
            ORDER BY date
        """)
        trend = [{'date': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'total_vulnerabilities': total_vulns,
            'by_severity': by_severity,
            'top_types': top_types,
            'trend_30_days': trend
        }
