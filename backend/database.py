import mysql.connector
from mysql.connector import Error
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.connection = None
        self.connect()
    
    def connect(self):
        try:
            if self.connection and self.connection.is_connected():
                return
            self.connection = mysql.connector.connect(
                host=os.getenv('DB_HOST', 'localhost'),
                database=os.getenv('DB_NAME', 'cloud_optimizer'),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', ''),
                autocommit=True,
                use_pure=True
            )
            if self.connection.is_connected():
                print("✅ Database connected successfully!")
        except Error as e:
            print(f"❌ Error connecting to MySQL: {e}")
            self.connection = None
    
    def ensure_connection(self):
        """Check connection and reconnect if needed"""
        try:
            if not self.connection or not self.connection.is_connected():
                print("Reconnecting to database...")
                self.connect()
        except Exception:
            self.connect()
    
    def create_tables(self):
        self.ensure_connection()
        if not self.connection:
            return
            
        cursor = self.connection.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                resource_id VARCHAR(100) PRIMARY KEY,
                resource_name VARCHAR(255),
                resource_type VARCHAR(50),
                region VARCHAR(50),
                instance_type VARCHAR(50),
                state VARCHAR(50),
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                metric_id INT AUTO_INCREMENT PRIMARY KEY,
                resource_id VARCHAR(100),
                cpu_utilization FLOAT,
                network_in FLOAT,
                network_out FLOAT,
                disk_read_ops FLOAT,
                disk_write_ops FLOAT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recommendations (
                recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
                resource_id VARCHAR(100),
                recommendation_type VARCHAR(50),
                current_value VARCHAR(100),
                recommended_action TEXT,
                estimated_savings DECIMAL(10,2),
                severity VARCHAR(20),
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cost_estimates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                resource_id VARCHAR(100),
                current_cost DECIMAL(10,2),
                suggested_cost DECIMAL(10,2),
                savings DECIMAL(10,2),
                month DATE
            )
        """)
        
        self.connection.commit()
        cursor.close()
        print("✅ Tables created/verified successfully!")
    
    def insert_resource(self, resource_data):
        self.ensure_connection()
        if not self.connection:
            return
            
        cursor = self.connection.cursor()
        query = """
            INSERT INTO resources (resource_id, resource_name, resource_type, region, instance_type, state, tags)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
            state = VALUES(state),
            updated_at = CURRENT_TIMESTAMP
        """
        cursor.execute(query, (
            resource_data['resource_id'],
            resource_data['resource_name'],
            resource_data['resource_type'],
            resource_data['region'],
            resource_data.get('instance_type'),
            resource_data['state'],
            resource_data.get('tags', '{}')
        ))
        self.connection.commit()
        cursor.close()
    
    def insert_metric(self, metric_data):
        self.ensure_connection()
        if not self.connection:
            return
            
        cursor = self.connection.cursor()
        query = """
            INSERT INTO metrics (resource_id, cpu_utilization, network_in, network_out)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (
            metric_data['resource_id'],
            metric_data['cpu_utilization'],
            metric_data.get('network_in', 0),
            metric_data.get('network_out', 0)
        ))
        self.connection.commit()
        cursor.close()
    
    def insert_recommendation(self, rec_data):
        self.ensure_connection()
        if not self.connection:
            return
            
        cursor = self.connection.cursor()
        query = """
            INSERT INTO recommendations 
            (resource_id, recommendation_type, current_value, recommended_action, estimated_savings, severity)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            rec_data['resource_id'],
            rec_data['recommendation_type'],
            rec_data['current_value'],
            rec_data['recommended_action'],
            rec_data['estimated_savings'],
            rec_data['severity']
        ))
        self.connection.commit()
        cursor.close()
    
    def get_resources(self, resource_type=None):
        self.ensure_connection()
        if not self.connection:
            return []
            
        cursor = self.connection.cursor(dictionary=True)
        try:
            if resource_type:
                cursor.execute("SELECT * FROM resources WHERE resource_type = %s ORDER BY created_at DESC", (resource_type,))
            else:
                cursor.execute("SELECT * FROM resources ORDER BY created_at DESC")
            results = cursor.fetchall()
            return results
        except Exception as e:
            print(f"Error fetching resources: {e}")
            return []
        finally:
            cursor.close()
    
    def get_latest_metrics(self, resource_id=None, limit=50):
        self.ensure_connection()
        if not self.connection:
            return []
            
        cursor = self.connection.cursor(dictionary=True)
        try:
            if resource_id:
                query = """
                    SELECT * FROM metrics 
                    WHERE resource_id = %s 
                    ORDER BY timestamp DESC 
                    LIMIT %s
                """
                cursor.execute(query, (resource_id, limit))
            else:
                query = """
                    SELECT m.*, r.resource_name, r.instance_type, r.region
                    FROM metrics m 
                    JOIN resources r ON m.resource_id = r.resource_id 
                    WHERE m.timestamp >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                    ORDER BY m.timestamp DESC
                    LIMIT %s
                """
                cursor.execute(query, (limit,))
            results = cursor.fetchall()
            return results
        except Exception as e:
            print(f"Error fetching metrics: {e}")
            return []
        finally:
            cursor.close()
    
    def get_pending_recommendations(self):
        self.ensure_connection()
        if not self.connection:
            return []
            
        cursor = self.connection.cursor(dictionary=True)
        try:
            query = """
                SELECT r.*, res.resource_name, res.instance_type, res.region
                FROM recommendations r
                JOIN resources res ON r.resource_id = res.resource_id
                WHERE r.status = 'pending'
                ORDER BY r.estimated_savings DESC
            """
            cursor.execute(query)
            results = cursor.fetchall()
            return results
        except Exception as e:
            print(f"Error fetching recommendations: {e}")
            return []
        finally:
            cursor.close()
    
    def get_dashboard_stats(self):
        self.ensure_connection()
        if not self.connection:
            return {
                'total_resources': 0,
                'running_ec2': 0,
                'stopped_ec2': 0,
                'total_s3': 0,
                'avg_cpu': 0,
                'pending_recommendations': 0
            }
            
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_resources,
                    SUM(CASE WHEN resource_type = 'EC2' AND state = 'running' THEN 1 ELSE 0 END) as running_ec2,
                    SUM(CASE WHEN resource_type = 'EC2' AND state = 'stopped' THEN 1 ELSE 0 END) as stopped_ec2,
                    SUM(CASE WHEN resource_type = 'S3' THEN 1 ELSE 0 END) as total_s3
                FROM resources
            """)
            stats = cursor.fetchone()
            
            cursor.execute("""
                SELECT AVG(cpu_utilization) as avg_cpu
                FROM metrics
                WHERE timestamp >= DATE_SUB(NOW(), INTERVAL 1 HOUR)
            """)
            cpu_data = cursor.fetchone()
            stats['avg_cpu'] = round(cpu_data['avg_cpu'], 2) if cpu_data and cpu_data['avg_cpu'] else 0
            
            cursor.execute("SELECT COUNT(*) as count FROM recommendations WHERE status = 'pending'")
            rec_count = cursor.fetchone()
            stats['pending_recommendations'] = rec_count['count'] if rec_count else 0
            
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
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed.")