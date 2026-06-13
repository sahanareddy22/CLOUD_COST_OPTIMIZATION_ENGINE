import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  IconButton,
  Collapse,
  Box,
  CircularProgress,
  Alert
} from '@mui/material';
import {
  Computer,
  Storage,
  KeyboardArrowDown,
  KeyboardArrowUp,
  CheckCircle,
  Cancel,
  Pause
} from '@mui/icons-material';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

function ResourceRow({ resource, metrics }) {
  const [open, setOpen] = useState(false);
  const resourceMetrics = metrics.filter(m => m.resource_id === resource.resource_id);

  const getStateIcon = (state) => {
    switch(state) {
      case 'running': return <CheckCircle sx={{ color: '#2e7d32' }} />;
      case 'stopped': return <Pause sx={{ color: '#ed6c02' }} />;
      default: return <Cancel sx={{ color: '#dc004e' }} />;
    }
  };

  return (
    <>
      <TableRow sx={{ '& > *': { borderBottom: 'unset' } }}>
        <TableCell>
          <IconButton size="small" onClick={() => setOpen(!open)}>
            {open ? <KeyboardArrowUp /> : <KeyboardArrowDown />}
          </IconButton>
        </TableCell>
        <TableCell>
          <Box display="flex" alignItems="center" gap={1}>
            {resource.resource_type === 'EC2' ? <Computer /> : <Storage />}
            {resource.resource_name}
          </Box>
        </TableCell>
        <TableCell>{resource.resource_type}</TableCell>
        <TableCell>{resource.instance_type || '-'}</TableCell>
        <TableCell>{resource.region}</TableCell>
        <TableCell>
          <Box display="flex" alignItems="center" gap={1}>
            {getStateIcon(resource.state)}
            {resource.state}
          </Box>
        </TableCell>
      </TableRow>
      <TableRow>
        <TableCell style={{ paddingBottom: 0, paddingTop: 0 }} colSpan={6}>
          <Collapse in={open} timeout="auto" unmountOnExit>
            <Box sx={{ margin: 1 }}>
              <Typography variant="h6" gutterBottom component="div">
                Metrics History
              </Typography>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>Timestamp</TableCell>
                    <TableCell>CPU (%)</TableCell>
                    <TableCell>Network In (MB)</TableCell>
                    <TableCell>Network Out (MB)</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {resourceMetrics.slice(0, 5).map((metric, idx) => (
                    <TableRow key={idx}>
                      <TableCell>{new Date(metric.timestamp).toLocaleString()}</TableCell>
                      <TableCell>
                        <Chip
                          label={`${metric.cpu_utilization}%`}
                          size="small"
                          color={metric.cpu_utilization > 80 ? 'error' : metric.cpu_utilization > 50 ? 'warning' : 'success'}
                        />
                      </TableCell>
                      <TableCell>{metric.network_in || 0}</TableCell>
                      <TableCell>{metric.network_out || 0}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </Box>
          </Collapse>
        </TableCell>
      </TableRow>
    </>
  );
}

function Resources() {
  const [resources, setResources] = useState([]);
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchResources();
  }, []);

  const fetchResources = async () => {
    try {
      const [resourcesRes, metricsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/resources`),
        axios.get(`${API_BASE_URL}/metrics`)
      ]);
      setResources(resourcesRes.data);
      setMetrics(metricsRes.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch resources');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  const ec2Count = resources.filter(r => r.resource_type === 'EC2').length;
  const s3Count = resources.filter(r => r.resource_type === 'S3').length;
  const runningCount = resources.filter(r => r.state === 'running').length;

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Resource Inventory
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Resources
              </Typography>
              <Typography variant="h3">{resources.length}</Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                EC2 Instances
              </Typography>
              <Typography variant="h3">{ec2Count}</Typography>
              <Typography variant="caption" color="textSecondary">
                {runningCount} running / {ec2Count - runningCount} stopped
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                S3 Buckets
              </Typography>
              <Typography variant="h3">{s3Count}</Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow sx={{ bgcolor: '#f5f5f5' }}>
              <TableCell width={50} />
              <TableCell>Resource Name</TableCell>
              <TableCell>Type</TableCell>
              <TableCell>Instance Type</TableCell>
              <TableCell>Region</TableCell>
              <TableCell>Status</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {resources.map((resource) => (
              <ResourceRow key={resource.resource_id} resource={resource} metrics={metrics} />
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  );
}

export default Resources;