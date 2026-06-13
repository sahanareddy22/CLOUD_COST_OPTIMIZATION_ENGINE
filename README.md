# ☁️ Cloud Cost Optimization Engine

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)](https://flask.palletsprojects.com/)
[![AWS](https://img.shields.io/badge/AWS-Boto3-orange.svg)](https://aws.amazon.com/sdk-for-python/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📌 Overview

The **Cloud Cost Optimization Engine** is a powerful tool that monitors AWS resources in real-time, detects idle and underutilized services, and generates actionable recommendations to reduce cloud spending. Built entirely within AWS Free Tier limits, this solution helps you save money without any additional cost.

### 🎯 Why This Project?

Most cloud bills include charges for resources that are running but not being used. This engine automatically finds those resources and shows you exactly how much you could save.

## ✨ Features

- 🔍 **Auto-discovery** - Automatically detects EC2 instances and S3 buckets across all AWS regions
- 📊 **Real-time monitoring** - Collects CloudWatch metrics including CPU utilization and network I/O
- 💡 **Smart recommendations** - Generates optimization suggestions based on usage patterns
- 📈 **Interactive dashboard** - Beautiful HTML/CSS dashboard to visualize all data
- 💰 **Cost estimation** - Calculates current costs and potential savings
- 🆓 **Free Tier friendly** - Works completely within AWS Free Tier limits
- ⏰ **Automated scanning** - Scans resources every 6 hours automatically

## 🏗️ Architecture

<img width="887" height="707" alt="image" src="https://github.com/user-attachments/assets/d57d6098-2eff-49fc-b72b-5f218b088abc" />


## 🛠️ Technologies Used

| Category | Technologies |
|----------|--------------|
| **Backend** | Python 3.9+, Flask 2.3.3, Boto3 1.34.0 |
| **Database** | SQLite / MySQL 8.0 |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Fetch API |
| **Cloud** | AWS EC2, CloudWatch, S3, IAM |
| **Tools** | pip, venv, Git, VS Code |

## 📋 Prerequisites

- Python 3.9 or higher
- AWS account (Free Tier)
- AWS IAM user with read-only permissions
- Modern web browser (Chrome, Firefox, Edge)
- MySQL (optional, SQLite works out of the box)

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/sahanareddy22/cloud-cost-optimizer.git
cd cloud-cost-optimizer

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Linux / macOS

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure AWS Credentials

Create a `.env` file inside the project directory:

```env
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
```

> **Note:** Never commit your AWS credentials to GitHub.

### 6. Initialize the Database

```bash
python -c "from database_sqlite import Database; Database()"
```

### 7. Run the Application

```bash
python app.py
```

The backend server will start at:

```text
http://localhost:5000
```

### 8. Open the Dashboard

Open `dashboard.html` in your browser to view:

- AWS Resources
- CloudWatch Metrics
- Cost Analysis
- Optimization Recommendations

---

## 📊 Sample Results

### AWS Resources Detected

| Resource Name | Type | Instance Type | Region | Status |
|--------------|------|---------------|---------|---------|
| myinstance1 | EC2 | t3.micro | eu-north-1 | Running |
| myinstance | EC2 | t3.micro | eu-north-1 | Running |
| instance2 | EC2 | t3.micro | eu-north-1 | Running |
| test-instance | EC2 | t3.micro | eu-north-1 | Running |

### CloudWatch Analysis

| Metric | Value |
|----------|---------|
| Average CPU Utilization | 0.24% |
| Active Recommendations | 4 |
| High Priority Recommendations | 4 |

### Optimization Recommendations

| Resource | Recommendation | Estimated Savings |
|-----------|---------------|-------------------|
| myinstance1 | Stop Idle Instance | $8.50/month |
| myinstance | Stop Idle Instance | $8.50/month |
| instance2 | Stop Idle Instance | $8.50/month |
| test-instance | Stop Idle Instance | $8.50/month |

### Total Savings

- 💰 Monthly Savings: **$34**
- 💰 Annual Savings: **$408**

---

## 🔌 API Endpoints

### Get Resource Inventory

```http
GET /api/resources
```

### Get CloudWatch Metrics

```http
GET /api/metrics
```

### Get Recommendations

```http
GET /api/recommendations
```

### Trigger Resource Scan

```http
POST /api/scan
```

---

## 📈 Dashboard Features

- Resource Summary Cards
- CPU Utilization Monitoring
- Cost Estimation Statistics
- Resource Inventory Table
- Optimization Recommendations Table
- Real-Time Updates
- Manual Refresh Button
- Savings Analysis

---

## 🧪 Verification Results

✅ AWS Connection Successful

✅ CloudWatch Metrics Collected

✅ EC2 Resources Detected

✅ Database Connected

✅ Recommendations Generated

✅ Dashboard Operational

✅ REST APIs Responding

✅ AWS Free Tier Compatible

---

## 🔮 Future Enhancements

- Automatic Resource Shutdown
- Email Notifications
- Cost Forecasting with Machine Learning
- Multi-Region Monitoring
- Kubernetes Cost Optimization
- AWS Lambda Integration
- Multi-Cloud Support (AWS, Azure, GCP)

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to your branch
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 👩‍💻 Author

**VANNA SAHANA**

Cloud Computing Project | AWS Free Tier

GitHub: https://github.com/sahanareddy22

---

## ⭐ Support

If you found this project useful, please consider giving it a ⭐ on GitHub.
