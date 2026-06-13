from database import Database
import random
from datetime import datetime, timedelta

db = Database()

sample_resources = [
    {
        'resource_id': 'i-demo-web-001',
        'resource_name': 'web-server-production',
        'resource_type': 'EC2',
        'region': 'us-east-1',
        'instance_type': 't2.micro',
        'state': 'running',
        'tags': '{"Environment": "Production", "Owner": "DevOps"}'
    },
    {
        'resource_id': 'i-demo-db-002',
        'resource_name': 'database-server',
        'resource_type': 'EC2',
        'region': 'us-east-1',
        'instance_type': 't2.small',
        'state': 'stopped',
        'tags': '{"Environment": "Development", "Owner": "Backend"}'
    },
    {
        'resource_id': 'i-demo-test-003',
        'resource_name': 'test-server',
        'resource_type': 'EC2',
        'region': 'us-west-1',
        'instance_type': 't2.micro',
        'state': 'running',
        'tags': '{"Environment": "Testing", "Owner": "QA"}'
    },
    {
        'resource_id': 'i-demo-idle-004',
        'resource_name': 'idle-instance',
        'resource_type': 'EC2',
        'region': 'eu-west-1',
        'instance_type': 't2.micro',
        'state': 'running',
        'tags': '{"Environment": "Staging", "Owner": "DevOps"}'
    },
    {
        'resource_id': 'demo-app-bucket',
        'resource_name': 'demo-app-bucket',
        'resource_type': 'S3',
        'region': 'us-east-1',
        'instance_type': None,
        'state': 'active',
        'tags': '{}'
    },
    {
        'resource_id': 'demo-logs-bucket',
        'resource_name': 'demo-logs-bucket',
        'resource_type': 'S3',
        'region': 'us-west-1',
        'instance_type': None,
        'state': 'active',
        'tags': '{}'
    }
]

print("\n📦 Inserting sample resources...")
for resource in sample_resources:
    db.insert_resource(resource)
    print(f"  ✓ Added: {resource['resource_name']} ({resource['resource_type']})")

print("\n📊 Inserting sample metrics...")
for resource in sample_resources:
    if resource['resource_type'] == 'EC2' and resource['state'] == 'running':
        for hour in range(24):
            if resource['resource_name'] == 'idle-instance':
                cpu = random.randint(1, 4)
            elif resource['resource_name'] == 'web-server-production':
                cpu = random.randint(30, 70)
            else:
                cpu = random.randint(10, 40)
            
            metric = {
                'resource_id': resource['resource_id'],
                'cpu_utilization': cpu,
                'network_in': round(random.uniform(0.5, 20), 2),
                'network_out': round(random.uniform(0.5, 15), 2)
            }
            db.insert_metric(metric)
        print(f"  ✓ Added 24 metrics for {resource['resource_name']} (Avg CPU: {cpu}%)")

print("\n✅ Sample data created successfully!")
print("\n💡 You can now:")
print("  1. Run 'python app.py' to start the backend")
print("  2. Access dashboard at http://localhost:3000")
print("  3. View recommendations for idle resources\n")

db.close()