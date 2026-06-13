import boto3
import os
from dotenv import load_dotenv

load_dotenv()

class AWSInventory:
    def __init__(self):
        self.regions = ['us-east-1', 'us-west-1', 'eu-west-1', 'ap-south-1', 'eu-north-1', 'ap-northeast-1']
        
    def get_all_ec2_instances(self):
        instances = []
        
        for region in self.regions:
            try:
                ec2 = boto3.client('ec2', region_name=region)
                response = ec2.describe_instances()
                
                for reservation in response['Reservations']:
                    for instance in reservation['Instances']:
                        instance_name = "Unnamed"
                        tags = {}
                        if 'Tags' in instance:
                            for tag in instance['Tags']:
                                tags[tag['Key']] = tag['Value']
                                if tag['Key'] == 'Name':
                                    instance_name = tag['Value']
                        
                        instances.append({
                            'resource_id': instance['InstanceId'],
                            'resource_name': instance_name,
                            'resource_type': 'EC2',
                            'region': region,
                            'instance_type': instance['InstanceType'],
                            'state': instance['State']['Name'],
                            'tags': str(tags),
                            'launch_time': instance['LaunchTime'].isoformat()
                        })
                        print(f"  📍 Found EC2: {instance['InstanceId']} ({instance['State']['Name']}) in {region}")
                        
            except Exception as e:
                print(f"⚠️ Error fetching EC2 from {region}: {e}")
        
        return instances
    
    def get_all_s3_buckets(self):
        buckets = []
        try:
            s3 = boto3.client('s3')
            response = s3.list_buckets()
            
            for bucket in response['Buckets']:
                try:
                    bucket_region = s3.get_bucket_location(Bucket=bucket['Name'])
                    region = bucket_region['LocationConstraint'] or 'us-east-1'
                except:
                    region = 'unknown'
                
                buckets.append({
                    'resource_id': bucket['Name'],
                    'resource_name': bucket['Name'],
                    'resource_type': 'S3',
                    'region': region,
                    'instance_type': None,
                    'state': 'active',
                    'tags': '{}',
                    'created': bucket['CreationDate'].isoformat()
                })
                print(f"  📍 Found S3 Bucket: {bucket['Name']} in {region}")
                
        except Exception as e:
            print(f"⚠️ Error fetching S3 buckets: {e}")
        
        return buckets
    
    def scan_all_resources(self):
        print("\n🔍 Scanning AWS Resources...")
        print("=" * 50)
        
        ec2_instances = self.get_all_ec2_instances()
        s3_buckets = self.get_all_s3_buckets()
        
        all_resources = ec2_instances + s3_buckets
        
        print("\n📊 Scan Summary:")
        print(f"  ✅ EC2 Instances: {len(ec2_instances)}")
        print(f"  ✅ S3 Buckets: {len(s3_buckets)}")
        print(f"  📦 Total Resources: {len(all_resources)}")
        print("=" * 50)
        
        return all_resources