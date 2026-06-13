AWS_PRICES = {
    't2.micro': 8.50,
    't2.small': 17.00,
    't2.medium': 34.00,
    't3.micro': 7.50,
    't3.small': 15.00,
    't3.medium': 30.00,
    'm5.large': 69.00,
    'm5.xlarge': 138.00,
    'c5.large': 69.00,
    'c5.xlarge': 138.00,
    'default': 10.00
}

class CostEngine:
    def __init__(self):
        self.prices = AWS_PRICES
    
    def get_instance_cost(self, instance_type, hours_running=730):
        hourly_rate = self.prices.get(instance_type, self.prices['default']) / 730
        return round(hourly_rate * hours_running, 2)
    
    def calculate_current_cost(self, resources):
        total_cost = 0
        cost_breakdown = []
        
        for resource in resources:
            if resource['resource_type'] == 'EC2':
                if resource['state'] == 'running':
                    cost = self.get_instance_cost(resource.get('instance_type', 't2.micro'))
                    total_cost += cost
                    cost_breakdown.append({
                        'resource_id': resource['resource_id'],
                        'resource_name': resource['resource_name'],
                        'type': 'EC2',
                        'instance_type': resource.get('instance_type'),
                        'state': resource['state'],
                        'current_cost': cost
                    })
                else:
                    cost_breakdown.append({
                        'resource_id': resource['resource_id'],
                        'resource_name': resource['resource_name'],
                        'type': 'EC2',
                        'instance_type': resource.get('instance_type'),
                        'state': resource['state'],
                        'current_cost': 0
                    })
            elif resource['resource_type'] == 'S3':
                cost = 0.50
                total_cost += cost
                cost_breakdown.append({
                    'resource_id': resource['resource_id'],
                    'resource_name': resource['resource_name'],
                    'type': 'S3',
                    'current_cost': cost
                })
        
        return {
            'total_current_cost': round(total_cost, 2),
            'breakdown': cost_breakdown
        }
    
    def calculate_suggested_cost(self, resources, recommendations):
        suggested_total = 0
        
        for resource in resources:
            if resource['resource_type'] == 'EC2':
                has_stop_rec = any(
                    r['resource_id'] == resource['resource_id'] and 
                    'Stop' in r['recommended_action']
                    for r in recommendations
                )
                
                if has_stop_rec:
                    suggested_cost = 0
                else:
                    suggested_cost = self.get_instance_cost(resource.get('instance_type', 't2.micro'))
                
                suggested_total += suggested_cost
            else:
                suggested_total += 0.50
        
        return round(suggested_total, 2)
    
    def calculate_savings(self, current_cost, suggested_cost):
        savings = current_cost - suggested_cost
        savings_percentage = (savings / current_cost * 100) if current_cost > 0 else 0
        
        return {
            'savings_amount': round(savings, 2),
            'savings_percentage': round(savings_percentage, 2)
        }