import sqlite3
import os
from datetime import datetime
import json

class Database:
    def __init__(self):
        self.connection = None
        self.db_file = 'cloud_optimizer.db'
        self.connect()
    
    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_file, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            print("✅ SQLite database connected successfully!")
            self.create_tables()
        except Exception as e:
            print(f"❌ Error connecting to SQLite: {e}")
    
    def create_tables(self):
        cursor = self.connection.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                resource_id TEXT PRIMARY KEY,
                resource_name TEXT,
                resource_type TEXT,
                region TEXT,
                instance_type TEXT,
                state TEXT,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_id TEXT,
                cpu_utilization REAL,
                network_in REAL,
                network_out REAL,
                disk_read_ops REAL,
                disk_write_ops REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recommendations (
                recommendation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_id TEXT,
                recommendation_type TEXT,
                current_value TEXT,
                recommended_action TEXT,
                estimated_savings REAL,
                severity TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cost_estimates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_id TEXT,
                current_cost REAL,
                suggested_cost REAL,
                savings REAL,
                month TEXT
            )
        """)
        
        self.connection.commit()
        print("✅ Tables created/verified successfully!")
        cursor.close()
    
    def insert_resource(self, resource_data):
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO resources (resource_id, resource_name, resource_type, region, instance_type, state, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                resource_data['resource_id'],
                resource_data['resource_name'],
                resource_data['resource_type'],
                resource_data['region'],
                resource_data.get('instance_type'),
                resource_data['state'],
                resource_data.get('tags', '{}')
            ))
            self.connection.commit()
        except Exception as e:
            print(f"Error inserting resource: {e}")
        finally:
            cursor.close()
    
    def insert_metric(self, metric_data):
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO metrics (resource_id, cpu_utilization, network_in, network_out)
                VALUES (?, ?, ?, ?)
            """, (
                metric_data['resource_id'],
                metric_data['cpu_utilization'],
                metric_data.get('network_in', 0),
                metric_data.get('network_out', 0)
            ))
            self.connection.commit()
        except Exception as e:
            print(f"Error inserting metric: {e}")
        finally:
            cursor.close()
    
    def insert_recommendation(self, rec_data):
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                INSERT INTO recommendations 
                (resource_id, recommendation_type, current_value, recommended_action, estimated_savings, severity)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                rec_data['resource_id'],
                rec_data['recommendation_type'],
                rec_data['current_value'],
                rec_data['recommended_action'],
                rec_data['estimated_savings'],
                rec_data['severity']
            ))
            self.connection.commit()
        except Exception as e:
            print(f"Error inserting recommendation: {e}")
        finally:
            cursor.close()
    
    def get_resources(self, resource_type=None):
        cursor = self.connection.cursor()
        try:
            if resource_type:
                cursor.execute("SELECT * FROM resources WHERE resource_type = ? ORDER BY created_at DESC", (resource_type,))
            else:
                cursor.execute("SELECT * FROM resources ORDER BY created_at DESC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching resources: {e}")
            return []
        finally:
            cursor.close()
    
    def get_latest_metrics(self, resource_id=None, limit=50):
        cursor = self.connection.cursor()
        try:
            if resource_id:
                cursor.execute("""
                    SELECT * FROM metrics 
                    WHERE resource_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (resource_id, limit))
            else:
                cursor.execute("""
                    SELECT m.*, r.resource_name, r.instance_type, r.region
                    FROM metrics m 
                    JOIN resources r ON m.resource_id = r.resource_id 
                    WHERE m.timestamp >= datetime('now', '-24 hours')
                    ORDER BY m.timestamp DESC
                    LIMIT ?
                """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching metrics: {e}")
            return []
        finally:
            cursor.close()
    
    def get_pending_recommendations(self):
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT r.*, res.resource_name, res.instance_type, res.region
                FROM recommendations r
                JOIN resources res ON r.resource_id = res.resource_id
                WHERE r.status = 'pending'
                ORDER BY r.estimated_savings DESC
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching recommendations: {e}")
            return []
        finally:
            cursor.close()
    
    def get_dashboard_stats(self):
        cursor = self.connection.cursor()
        try:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_resources,
                    SUM(CASE WHEN resource_type = 'EC2' AND state = 'running' THEN 1 ELSE 0 END) as running_ec2,
                    SUM(CASE WHEN resource_type = 'EC2' AND state = 'stopped' THEN 1 ELSE 0 END) as stopped_ec2,
                    SUM(CASE WHEN resource_type = 'S3' THEN 1 ELSE 0 END) as total_s3
                FROM resources
            """)
            stats = dict(cursor.fetchone())
            
            cursor.execute("""
                SELECT AVG(cpu_utilization) as avg_cpu
                FROM metrics
                WHERE timestamp >= datetime('now', '-1 hour')
            """)
            cpu_data = cursor.fetchone()
            stats['avg_cpu'] = round(cpu_data[0], 2) if cpu_data and cpu_data[0] else 0
            
            cursor.execute("SELECT COUNT(*) as count FROM recommendations WHERE status = 'pending'")
            rec_count = cursor.fetchone()
            stats['pending_recommendations'] = rec_count[0] if rec_count else 0
            
            return stats
        except Exception as e:
            print(f"Error getting dashboard stats: {e}")
            return {
                'total_resources': 0,
                'running_ec2': 0,
                'stopped_ec2': 0,
                'total_s3': 0,
                'avg_cpu': 0,
                'pending_recommendations': 0
            }
        finally:
            cursor.close()
    
    def close(self):
        if self.connection:
            self.connection.close()
            print("Database connection closed.")