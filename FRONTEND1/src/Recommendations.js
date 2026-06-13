import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  Chip,
  Box,
  CircularProgress,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Snackbar
} from '@mui/material';
import {
  TrendingUp,
  CheckCircle,
  Warning,
  Info,
  ThumbUp
} from '@mui/icons-material';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

function Recommendations() {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedRec, setSelectedRec] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [snackbar, setSnackbar] = useState({ open: false, message: '' });

  useEffect(() => {
    fetchRecommendations();
  }, []);

  const fetchRecommendations = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/recommendations`);
      setRecommendations(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch recommendations');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleApplyRecommendation = async (rec) => {
    try {
      await axios.put(`${API_BASE_URL}/recommendations/update`, {
        recommendation_id: rec.recommendation_id,
        status: 'applied'
      });
      setSnackbar({ open: true, message: 'Recommendation marked as applied!' });
      fetchRecommendations();
      setDialogOpen(false);
    } catch (err) {
      setSnackbar({ open: true, message: 'Failed to update recommendation' });
    }
  };

  const handleDismissRecommendation = async (rec) => {
    try {
      await axios.put(`${API_BASE_URL}/recommendations/update`, {
        recommendation_id: rec.recommendation_id,
        status: 'dismissed'
      });
      setSnackbar({ open: true, message: 'Recommendation dismissed' });
      fetchRecommendations();
    } catch (err) {
      setSnackbar({ open: true, message: 'Failed to dismiss recommendation' });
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

  const totalSavings = recommendations.reduce((sum, rec) => sum + (rec.estimated_savings > 0 ? rec.estimated_savings : 0), 0);
  const highSeverity = recommendations.filter(r => r.severity === 'HIGH').length;
  const mediumSeverity = recommendations.filter(r => r.severity === 'MEDIUM').length;

  const getSeverityIcon = (severity) => {
    switch(severity) {
      case 'HIGH': return <Warning sx={{ color: '#dc004e' }} />;
      case 'MEDIUM': return <Warning sx={{ color: '#ed6c02' }} />;
      default: return <Info sx={{ color: '#1976d2' }} />;
    }
  };

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        Optimization Recommendations
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={4}>
          <Card sx={{ bgcolor: '#e8f5e9' }}>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Potential Savings
              </Typography>
              <Typography variant="h3" color="success.main">
                ${totalSavings}/month
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card sx={{ bgcolor: '#ffebee' }}>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                High Priority
              </Typography>
              <Typography variant="h3" color="error.main">
                {highSeverity}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={4}>
          <Card sx={{ bgcolor: '#fff3e0' }}>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Medium Priority
              </Typography>
              <Typography variant="h3" color="warning.main">
                {mediumSeverity}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {recommendations.length === 0 ? (
        <Alert severity="success" icon={<CheckCircle />}>
          No pending recommendations! All resources are optimally configured.
        </Alert>
      ) : (
        <Grid container spacing={2}>
          {recommendations.map((rec, idx) => (
            <Grid item xs={12} key={idx}>
              <Card variant="outlined">
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="flex-start">
                    <Box flex={1}>
                      <Box display="flex" alignItems="center" gap={1} mb={1}>
                        {getSeverityIcon(rec.severity)}
                        <Chip
                          label={rec.severity}
                          size="small"
                          color={rec.severity === 'HIGH' ? 'error' : rec.severity === 'MEDIUM' ? 'warning' : 'info'}
                        />
                        <Typography variant="h6">
                          {rec.resource_name}
                        </Typography>
                      </Box>
                      <Typography variant="body2" color="textSecondary" gutterBottom>
                        Current: {rec.current_value}
                      </Typography>
                      <Typography variant="body1" sx={{ mt: 1, mb: 2 }}>
                        {rec.recommended_action}
                      </Typography>
                      <Typography variant="body2" color="textSecondary">
                        {rec.details}
                      </Typography>
                    </Box>
                    <Box textAlign="right" minWidth={180}>
                      <Typography variant="h5" color="success.main" fontWeight="bold">
                        ${rec.estimated_savings > 0 ? rec.estimated_savings : Math.abs(rec.estimated_savings)}/month
                      </Typography>
                      <Typography variant="caption" color="textSecondary" display="block" gutterBottom>
                        {rec.estimated_savings > 0 ? 'Potential Savings' : 'Estimated Cost Increase'}
                      </Typography>
                      <Box mt={1}>
                        <Button
                          variant="contained"
                          size="small"
                          onClick={() => {
                            setSelectedRec(rec);
                            setDialogOpen(true);
                          }}
                          sx={{ mr: 1 }}
                        >
                          Apply
                        </Button>
                        <Button
                          variant="outlined"
                          size="small"
                          onClick={() => handleDismissRecommendation(rec)}
                        >
                          Dismiss
                        </Button>
                      </Box>
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)}>
        <DialogTitle>Apply Recommendation</DialogTitle>
        <DialogContent>
          <Typography>
            Are you sure you want to apply this recommendation for <strong>{selectedRec?.resource_name}</strong>?
          </Typography>
          <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
            Action: {selectedRec?.recommended_action}
          </Typography>
          <Typography variant="body2" color="success.main" sx={{ mt: 1 }}>
            Estimated Savings: ${selectedRec?.estimated_savings}/month
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button onClick={() => handleApplyRecommendation(selectedRec)} variant="contained" color="primary">
            Confirm Apply
          </Button>
        </DialogActions>
      </Dialog>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={3000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        message={snackbar.message}
      />
    </Box>
  );
}

export default Recommendations;