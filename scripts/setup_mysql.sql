-- Create and use database
CREATE DATABASE IF NOT EXISTS cloud_optimizer;
USE cloud_optimizer;

-- Resources table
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
);

-- Metrics table
CREATE TABLE IF NOT EXISTS metrics (
    metric_id INT AUTO_INCREMENT PRIMARY KEY,
    resource_id VARCHAR(100),
    cpu_utilization FLOAT,
    network_in FLOAT,
    network_out FLOAT,
    disk_read_ops FLOAT,
    disk_write_ops FLOAT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resource_id) REFERENCES resources(resource_id) ON DELETE CASCADE,
    INDEX idx_resource_timestamp (resource_id, timestamp)
);

-- Recommendations table
CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
    resource_id VARCHAR(100),
    recommendation_type VARCHAR(50),
    current_value VARCHAR(100),
    recommended_action TEXT,
    estimated_savings DECIMAL(10,2),
    severity VARCHAR(20),
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (resource_id) REFERENCES resources(resource_id) ON DELETE CASCADE,
    INDEX idx_status (status)
);

-- Cost estimates table
CREATE TABLE IF NOT EXISTS cost_estimates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resource_id VARCHAR(100),
    current_cost DECIMAL(10,2),
    suggested_cost DECIMAL(10,2),
    savings DECIMAL(10,2),
    month DATE,
    FOREIGN KEY (resource_id) REFERENCES resources(resource_id) ON DELETE CASCADE
);

-- Show all tables
SHOW TABLES;

-- Verify database is ready
SELECT '✅ Database setup complete!' as Status;