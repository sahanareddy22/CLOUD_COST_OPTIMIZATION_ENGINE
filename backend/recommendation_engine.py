class RecommendationEngine:
    def __init__(self):
        self.cpu_thresholds = {
            'idle': 5,
            'underutilized': 20,
            'optimal': 80,
            'overutilized': 85
        }
    
    def analyze_ec2_instance(self, instance, metrics):
        recommendations = []
        
        instance_metrics = [m for m in metrics if m['resource_id'] == instance['resource_id']]
        if not instance_metrics:
            return recommendations
        
        latest_metric = instance_metrics[0]
        cpu = latest_metric.get('cpu_utilization', 0)
        
        if cpu < self.cpu_thresholds['idle']:
            recommendations.append({
                'resource_id': instance['resource_id'],
                'recommendation_type': 'IDLE_RESOURCE',
                'current_value': f"CPU: {cpu}%",
                'recommended_action': '🛑 Stop Instance - Resource is idle (CPU < 5%)',
                'estimated_savings': self.calculate_savings(instance),
                'severity': 'HIGH'
            })
        elif cpu < self.cpu_thresholds['underutilized']:
            current_type = instance.get('instance_type', 't2.micro')
            smaller_type = self.get_smaller_instance_type(current_type)
            if smaller_type:
                recommendations.append({
                    'resource_id': instance['resource_id'],
                    'recommendation_type': 'UNDERUTILIZED',
                    'current_value': f"CPU: {cpu}% | Type: {current_type}",
                    'recommended_action': f'📉 Downsize from {current_type} to {smaller_type}',
                    'estimated_savings': self.calculate_savings(instance, downsizing=True),
                    'severity': 'MEDIUM'
                })
        elif cpu > self.cpu_thresholds['overutilized']:
            recommendations.append({
                'resource_id': instance['resource_id'],
                'recommendation_type': 'OVERUTILIZED',
                'current_value': f"CPU: {cpu}%",
                'recommended_action': '📈 Upgrade instance type for better performance',
                'estimated_savings': -20.00,
                'severity': 'LOW'
            })
        
        return recommendations
    
    def analyze_s3_bucket(self, bucket):
        return [{
            'resource_id': bucket['resource_id'],
            'recommendation_type': 'S3_OPTIMIZATION',
            'current_value': 'Standard storage tier',
            'recommended_action': '🗄️ Implement lifecycle policy to archive old objects',
            'estimated_savings': 2.00,
            'severity': 'LOW'
        }]
    
    def get_smaller_instance_type(self, current_type):
        type_hierarchy = {
            't2.micro': None,
            't2.small': 't2.micro',
            't2.medium': 't2.small',
            't3.micro': None,
            't3.small': 't3.micro',
            't3.medium': 't3.small'
        }
        return type_hierarchy.get(current_type)
    
    def calculate_savings(self, instance, downsizing=False):
        base_cost = 8.50
        
        if downsizing:
            return round(base_cost * 0.3, 2)
        elif instance['state'] == 'running':
            return base_cost
        return 0
    
    def generate_all_recommendations(self, resources, metrics):
        print("\n💡 Generating Recommendations...")
        all_recommendations = []
        
        for resource in resources:
            if resource['resource_type'] == 'EC2' and resource['state'] == 'running':
                recs = self.analyze_ec2_instance(resource, metrics)
                all_recommendations.extend(recs)
                if recs:
                    print(f"  📝 Generated {len(recs)} recommendation(s) for {resource['resource_name']}")
            elif resource['resource_type'] == 'S3':
                recs = self.analyze_s3_bucket(resource)
                all_recommendations.extend(recs)
        
        severity_order = {'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
        all_recommendations.sort(
            key=lambda x: (severity_order.get(x['severity'], 0), x['estimated_savings']),
            reverse=True
        )
        
        print(f"✅ Total recommendations generated: {len(all_recommendations)}")
        return all_recommendations