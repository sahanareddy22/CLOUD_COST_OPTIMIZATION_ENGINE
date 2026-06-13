from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import threading
import schedule
import time
import os
from dotenv import load_dotenv

from database_sqlite import Database
from aws_inventory import AWSInventory
from cloudwatch_metrics import CloudWatchMetrics
from cost_engine import CostEngine
from recommendation_engine import RecommendationEngine

load_dotenv()

app = Flask(__name__)
CORS(app)

db = Database()
aws_inventory = AWSInventory()
cloudwatch = CloudWatchMetrics()
cost_engine = CostEngine()
recommendation_engine = RecommendationEngine()

db.create_tables()

def scan_and_update():
    print(f"\n{'='*60}")
    print(f"[{datetime.now()}] 🚀 Starting AWS resource scan...")
    print(f"{'='*60}")
    
    try:
        all_resources = aws_inventory.scan_all_resources()
        
        for resource in all_resources:
            db.insert_resource(resource)
        
        ec2_instances = [r for r in all_resources if r['resource_type'] == 'EC2']
        metrics = cloudwatch.collect_all_metrics(ec2_instances)
        
        for metric in metrics:
            db.insert_metric(metric)
        
        db_resources = db.get_resources()
        db_metrics = db.get_latest_metrics(limit=50)
        recommendations = recommendation_engine.generate_all_recommendations(db_resources, db_metrics)
        
        for rec in recommendations:
            db.insert_recommendation(rec)
        
        print(f"\n✅ Scan completed successfully at {datetime.now()}")
        print(f"{'='*60}\n")
        
    except Exception as e:
        print(f"❌ Error during scan: {e}")

schedule.every(6).hours.do(scan_and_update)

def run_scheduler():
    while True:
        schedule.run_pending()
        time.sleep(60)

scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
scheduler_thread.start()

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'message': 'Cloud Cost Optimization Engine is running!'
    })

@app.route('/api/dashboard/summary', methods=['GET'])
def get_dashboard_summary():
    resources = db.get_resources()
    recommendations = db.get_pending_recommendations()
    stats = db.get_dashboard_stats()
    
    cost_data = cost_engine.calculate_current_cost(resources)
    total_potential_savings = sum(rec['estimated_savings'] for rec in recommendations if rec['estimated_savings'] > 0)
    
    return jsonify({
        'total_resources': stats['total_resources'],
        'running_ec2': stats['running_ec2'],
        'stopped_ec2': stats['stopped_ec2'],
        'total_s3': stats['total_s3'],
        'estimated_monthly_cost': cost_data['total_current_cost'],
        'potential_savings': total_potential_savings,
        'active_recommendations': stats['pending_recommendations'],
        'average_cpu_utilization': stats['avg_cpu'],
        'last_updated': datetime.now().isoformat()
    })

@app.route('/api/resources', methods=['GET'])
def get_resources():
    resources = db.get_resources()
    return jsonify(resources)

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    resource_id = request.args.get('resource_id')
    metrics = db.get_latest_metrics(resource_id)
    return jsonify(metrics)

@app.route('/api/recommendations', methods=['GET'])
def get_recommendations():
    recommendations = db.get_pending_recommendations()
    return jsonify(recommendations)

@app.route('/api/cost-analysis', methods=['GET'])
def get_cost_analysis():
    resources = db.get_resources()
    recommendations = db.get_pending_recommendations()
    
    current_cost_data = cost_engine.calculate_current_cost(resources)
    suggested_cost = cost_engine.calculate_suggested_cost(resources, recommendations)
    savings = cost_engine.calculate_savings(current_cost_data['total_current_cost'], suggested_cost)
    
    return jsonify({
        'current_cost': current_cost_data['total_current_cost'],
        'suggested_cost': suggested_cost,
        'potential_savings': savings['savings_amount'],
        'savings_percentage': savings['savings_percentage'],
        'cost_breakdown': current_cost_data['breakdown']
    })

@app.route('/api/scan', methods=['POST'])
def trigger_scan():
    thread = threading.Thread(target=scan_and_update)
    thread.start()
    return jsonify({'message': 'Scan triggered successfully'})

@app.route('/api/recommendations/update', methods=['PUT'])
def update_recommendation():
    data = request.json
    recommendation_id = data.get('recommendation_id')
    status = data.get('status')
    
    if recommendation_id and status:
        db.update_recommendation_status(recommendation_id, status)
        return jsonify({'message': 'Recommendation updated successfully'})
    return jsonify({'error': 'Missing parameters'}), 400

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Cloud Cost Optimization Engine")
    print("="*60)
    print(f"📅 Started at: {datetime.now()}")
    print(f"🔗 API URL: http://localhost:5000")
    print(f"📊 Dashboard: http://localhost:3000")
    print("="*60 + "\n")
    
    scan_and_update()
    app.run(host='0.0.0.0', port=5000, debug=True)