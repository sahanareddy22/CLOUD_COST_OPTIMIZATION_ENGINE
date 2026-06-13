import React from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Container from '@mui/material/Container';
import AppBar from '@mui/material/AppBar';
import Toolbar from '@mui/material/Toolbar';
import Typography from '@mui/material/Typography';
import Button from '@mui/material/Button';
import Box from '@mui/material/Box';
import Tabs from '@mui/material/Tabs';
import Tab from '@mui/material/Tab';
import Dashboard from './Dashboard';
import Resources from './Resources';
import Recommendations from './Recommendations';
import CloudIcon from '@mui/icons-material/Cloud';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
  },
});

function App() {
  const [tabValue, setTabValue] = React.useState(0);

  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  const handleRefresh = () => {
    fetch('http://localhost:5000/api/scan', { method: 'POST' })
      .then(response => response.json())
      .then(data => {
        alert('Resource scan triggered! Check back in a few minutes.');
      })
      .catch(error => console.error('Error:', error));
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static">
        <Toolbar>
          <CloudIcon sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Cloud Cost Optimization Engine
          </Typography>
          <Button color="inherit" onClick={handleRefresh}>
            🔄 Refresh Scan
          </Button>
        </Toolbar>
      </AppBar>
      <Container maxWidth="xl" sx={{ mt: 3 }}>
        <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
          <Tabs value={tabValue} onChange={handleTabChange}>
            <Tab label="📊 Dashboard" />
            <Tab label="🖥️ Resources" />
            <Tab label="💡 Recommendations" />
          </Tabs>
        </Box>
        {tabValue === 0 && <Dashboard />}
        {tabValue === 1 && <Resources />}
        {tabValue === 2 && <Recommendations />}
      </Container>
    </ThemeProvider>
  );
}

export default App;