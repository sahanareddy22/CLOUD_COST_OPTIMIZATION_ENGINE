import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Grid,
  Typography,
  Box,
  CircularProgress,
  Alert,
  Chip,
  LinearProgress,
  Paper
} from '@mui/material';
import {
  Computer,
  Storage,
  TrendingDown,
  AttachMoney,
  Warning,
  CheckCircle,
  Speed,
  CloudOff
} from '@mui/icons-material';
import { Line, Pie } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js';
import axios from 'axios';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const API_BASE_URL = 'http://localhost:5000/api';

function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [metrics, setMetrics] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [costAnalysis, setCostAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDashboardData();
    const interval = setInterval(fetchDashboardData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [summaryRes, metricsRes, recommendationsRes, costRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/dashboard/summary`),
        axios.get(`${API_BASE_URL}/metrics`),
        axios.get(`${API_BASE_URL}/recommendations`),
        axios.get(`${API_BASE_URL}/cost-analysis`)
      ]);

      setSummary(summaryRes.data);
      setMetrics(metricsRes.data);
      setRecommendations(recommendationsRes.data);
      setCostAnalysis(costRes.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch dashboard data. Make sure backend is running.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        <CircularProgress />
        <Typography sx={{ ml: 2 }}>Loading dashboard data...</Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ m: 2 }}>
        {error}
      </Alert>
    );
  }

  const cpuChartData = {
    labels: metrics.slice(0, 12).map(m => new Date(m.timestamp).toLocaleTimeString()).reverse(),
    datasets: [
      {
        label: 'CPU Utilization (%)',
        data: metrics.slice(0, 12).map(m => m.cpu_utilization || 0).reverse(),
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        tension: 0.4,
        fill: true
      }
    ]
  };

  const costPieData = {
    labels: costAnalysis?.cost_breakdown?.map(c => c.resource_name) || ['No Data'],
    datasets: [
      {
        data: costAnalysis?.cost_breakdown?.map(c => c.current_cost) || [0],
        backgroundColor: ['#1976d2', '#dc004e', '#2e7d32', '#ed6c02', '#9c27b0'],
        borderWidth: 2
      }
    ]
  };

  const StatCard = ({ title, value, icon, color, subtitle, trend }) => (
    <Card sx={{ height: '100%', background: 'linear-gradient(135deg, #fff 0%, #f8f9fa 100%)' }}>
      <CardContent>
        <Box display="flex" alignItems="center" justifyContent="space-between">
          <Typography color="textSecondary" gutterBottom variant="subtitle2">
            {title}
          </Typography>
          <Box sx={{ color: color }}>{icon}</Box>
        </Box>
        <Typography variant="h4" component="h2" sx={{ my: 1, fontWeight: 'bold' }}>
          {value}
        </Typography>
        {subtitle && (
          <Typography color="textSecondary" variant="body2">
            {subtitle}
          </Typography>
        )}
        {trend && (
          <Chip
            label={trend}
            size="small"
            sx={{ mt: 1 }}
            color={trend.includes('+') ? 'success' : 'error'}
          />
        )}
      </CardContent>
    </Card>
  );

  const severityColor = (severity) => {
    switch(severity) {
      case 'HIGH': return 'error';
      case 'MEDIUM': return 'warning';
      default: return 'info';
    }
  };

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Cloud Cost Optimization Dashboard
      </Typography>

      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Total Resources"
            value={summary.total_resources || 0}
            icon={<Computer fontSize="large" />}
            color="#1976d2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Running EC2"
            value={summary.running_ec2 || 0}
            icon={<Computer fontSize="large" />}
            color="#2e7d32"
            subtitle={`${summary.stopped_ec2 || 0} stopped`}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Monthly Cost"
            value={`$${summary.estimated_monthly_cost || 0}`}
            icon={<AttachMoney fontSize="large" />}
            color="#ed6c02"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Potential Savings"
            value={`$${summary.potential_savings || 0}`}
            icon={<TrendingDown fontSize="large" />}
            color="#dc004e"
            trend={`Save ${costAnalysis?.savings_percentage || 0}%`}
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} md={7}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                CPU Utilization Trend (Last 12 Hours)
              </Typography>
              <Box sx={{ height: 350 }}>
                <Line data={cpuChartData} options={{ responsive: true, maintainAspectRatio: false }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={5}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Cost Breakdown
              </Typography>
              <Box sx={{ height: 300 }}>
                <Pie data={costPieData} options={{ responsive: true, maintainAspectRatio: false }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Key Metrics
              </Typography>
              <Grid container spacing={2}>
                <Grid item xs={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', bgcolor: '#e3f2fd' }}>
                    <Speed sx={{ fontSize: 40, color: '#1976d2' }} />
                    <Typography variant="h5">{summary.average_cpu_utilization || 0}%</Typography>
                    <Typography variant="body2">Average CPU</Typography>
                  </Paper>
                </Grid>
                <Grid item xs={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', bgcolor: '#e8f5e9' }}>
                    <Storage sx={{ fontSize: 40, color: '#2e7d32' }} />
                    <Typography variant="h5">{summary.total_s3 || 0}</Typography>
                    <Typography variant="body2">S3 Buckets</Typography>
                  </Paper>
                </Grid>
                <Grid item xs={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', bgcolor: '#fff3e0' }}>
                    <Warning sx={{ fontSize: 40, color: '#ed6c02' }} />
                    <Typography variant="h5">{summary.active_recommendations || 0}</Typography>
                    <Typography variant="body2">Active Recommendations</Typography>
                  </Paper>
                </Grid>
                <Grid item xs={6} md={3}>
                  <Paper sx={{ p: 2, textAlign: 'center', bgcolor: '#f3e5f5' }}>
                    <CheckCircle sx={{ fontSize: 40, color: '#9c27b0' }} />
                    <Typography variant="h5">{new Date(summary.last_updated).toLocaleTimeString()}</Typography>
                    <Typography variant="body2">Last Updated</Typography>
                  </Paper>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Top Recommendations
              </Typography>
              {recommendations.length === 0 ? (
                <Alert severity="success" icon={<CheckCircle />}>
                  No pending recommendations. All resources are optimally configured! 🎉
                </Alert>
              ) : (
                <Grid container spacing={2}>
                  {recommendations.slice(0, 5).map((rec, idx) => (
                    <Grid item xs={12} key={idx}>
                      <Card variant="outlined" sx={{ bgcolor: '#fafafa' }}>
                        <CardContent>
                          <Box display="flex" justifyContent="space-between" alignItems="flex-start">
                            <Box flex={1}>
                              <Box display="flex" alignItems="center" gap={1} mb={1}>
                                <Chip
                                  label={rec.severity}
                                  color={severityColor(rec.severity)}
                                  size="small"
                                />
                                <Typography variant="subtitle1" fontWeight="bold">
                                  {rec.resource_name}
                                </Typography>
                                <Typography variant="caption" color="textSecondary">
                                  ({rec.instance_type || 'S3'})
                                </Typography>
                              </Box>
                              <Typography variant="body2" color="textSecondary" gutterBottom>
                                Current: {rec.current_value}
                              </Typography>
                              <Typography variant="body2" sx={{ mt: 1 }}>
                                {rec.recommended_action}
                              </Typography>
                            </Box>
                            <Box textAlign="right" minWidth={120}>
                              <Typography variant="h6" color="success.main" fontWeight="bold">
                                ${Math.abs(rec.estimated_savings)}/month
                              </Typography>
                              <Typography variant="caption" color="textSecondary">
                                {rec.estimated_savings > 0 ? 'potential savings' : 'cost increase'}
                              </Typography>
                            </Box>
                          </Box>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
                </Grid>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;