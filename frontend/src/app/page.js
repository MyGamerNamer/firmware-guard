'use client';

import { useState, useEffect } from 'react';
import { 
  Container, 
  Typography, 
  Paper, 
  Button, 
  Table, 
  TableBody, 
  TableCell, 
  TableContainer, 
  TableHead, 
  TableRow, 
  Box, 
  Chip, 
  Card, 
  CardContent, 
  Grid, 
  Alert,
  CircularProgress,
  AppBar,
  Toolbar
} from '@mui/material';
import { 
  Search as SearchIcon, 
  Download as DownloadIcon, 
  Security as SecurityIcon,
  Computer as ComputerIcon,
  Warning as WarningIcon,
  CheckCircle as CheckCircleIcon
} from '@mui/icons-material';

export default function Dashboard() {
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const runDiscovery = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/discover', { method: 'POST' });
      if (!response.ok) throw new Error('Discovery failed');
      
      // Wait a moment then fetch devices
      setTimeout(fetchDevices, 2000);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchDevices = async () => {
    try {
      const response = await fetch('/api/devices');
      if (!response.ok) throw new Error('Failed to fetch devices');
      
      const data = await response.json();
      setDevices(data.devices || []);
    } catch (err) {
      setError(err.message);
    }
  };

  const exportReport = async () => {
    try {
      const response = await fetch('/api/export', { method: 'POST' });
      if (!response.ok) throw new Error('Export failed');
      
      // Create blob and download
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'fwguard-report.json';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    fetchDevices();
  }, []);

  return (
    <Box sx={{ minHeight: '100vh', backgroundColor: '#f5f5f5' }}>
      {/* AppBar Header */}
      <AppBar position="static" sx={{ backgroundColor: '#1976d2', boxShadow: 3 }}>
        <Toolbar>
          <SecurityIcon sx={{ mr: 2 }} />
          <Typography variant="h5" component="div" sx={{ flexGrow: 1, fontWeight: 'bold' }}>
            FWGuard Dashboard
          </Typography>
          <Chip 
            icon={<ComputerIcon />}
            label={`${devices.length} device${devices.length !== 1 ? 's' : ''} found`}
            color="secondary"
            variant="outlined"
            sx={{ color: 'white', borderColor: 'white' }}
          />
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ py: 4 }}>
        <Typography variant="h6" color="textSecondary" sx={{ mb: 4 }}>
          Local network security scanner & vulnerability detector
        </Typography>

        {/* Control Panel */}
        <Card sx={{ mb: 4, boxShadow: 4 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
              <SecurityIcon sx={{ mr: 1 }} />
              Control Panel
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6} md={4}>
                <Button
                  variant="contained"
                  color="primary"
                  size="large"
                  fullWidth
                  startIcon={loading ? <CircularProgress size={20} color="inherit" /> : <SearchIcon />}
                  onClick={runDiscovery}
                  disabled={loading}
                  sx={{ 
                    py: 2, 
                    fontSize: '1rem',
                    boxShadow: 3,
                    '&:hover': { boxShadow: 6 }
                  }}
                >
                  {loading ? 'Scanning Network...' : 'Run Discovery Scan'}
                </Button>
              </Grid>
              <Grid item xs={12} sm={6} md={4}>
                <Button
                  variant="contained"
                  color="success"
                  size="large"
                  fullWidth
                  startIcon={<DownloadIcon />}
                  onClick={exportReport}
                  disabled={devices.length === 0}
                  sx={{ 
                    py: 2, 
                    fontSize: '1rem',
                    boxShadow: 3,
                    '&:hover': { boxShadow: 6 }
                  }}
                >
                  Export Security Report
                </Button>
              </Grid>
            </Grid>
          </CardContent>
        </Card>

        {/* Error Display */}
        {error && (
          <Alert 
            severity="error" 
            sx={{ mb: 4 }}
            icon={<WarningIcon />}
          >
            <Typography variant="h6">Error Detected</Typography>
            {error}
          </Alert>
        )}

        {/* Devices Table */}
        <Card sx={{ boxShadow: 4 }}>
          <CardContent>
            <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center', mb: 3 }}>
              <ComputerIcon sx={{ mr: 1 }} />
              Network Devices
            </Typography>
            <Typography variant="body2" color="textSecondary" sx={{ mb: 3 }}>
              Comprehensive security analysis of discovered network devices
            </Typography>
            
            <TableContainer component={Paper} sx={{ boxShadow: 2 }}>
              <Table>
                <TableHead>
                  <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                    <TableCell sx={{ fontWeight: 'bold' }}>IP Address</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Vendor</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Device Model</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Firmware</TableCell>
                    <TableCell sx={{ fontWeight: 'bold' }}>Security Status</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {devices.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={5} align="center" sx={{ py: 8 }}>
                        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                          <ComputerIcon sx={{ fontSize: 60, color: 'text.disabled', mb: 2 }} />
                          <Typography variant="h6" color="textSecondary">
                            No devices detected
                          </Typography>
                          <Typography variant="body2" color="textSecondary">
                            Click "Run Discovery Scan" to analyze your network
                          </Typography>
                        </Box>
                      </TableCell>
                    </TableRow>
                  ) : (
                    devices.map((device, index) => (
                      <TableRow 
                        key={device.id} 
                        sx={{ 
                          '&:hover': { backgroundColor: '#f9f9f9' },
                          backgroundColor: index % 2 === 0 ? 'white' : '#fafafa'
                        }}
                      >
                        <TableCell>
                          <Typography variant="body2" sx={{ fontFamily: 'monospace', fontWeight: 'bold' }}>
                            {device.ip}
                          </Typography>
                        </TableCell>
                        <TableCell>
                          {device.vendor ? (
                            <Typography variant="body2">{device.vendor}</Typography>
                          ) : (
                            <Chip label="Unknown" size="small" variant="outlined" />
                          )}
                        </TableCell>
                        <TableCell>
                          {device.model ? (
                            <Typography variant="body2">{device.model}</Typography>
                          ) : (
                            <Chip label="Unknown" size="small" variant="outlined" />
                          )}
                        </TableCell>
                        <TableCell>
                          {device.firmware ? (
                            <Chip 
                              label={device.firmware} 
                              size="small" 
                              color="info" 
                              sx={{ fontFamily: 'monospace' }}
                            />
                          ) : (
                            <Chip label="Unknown" size="small" variant="outlined" />
                          )}
                        </TableCell>
                        <TableCell>
                          {device.risks.length > 0 ? (
                            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                              {device.risks.map((risk, idx) => (
                                <Chip
                                  key={idx}
                                  icon={<WarningIcon />}
                                  label={risk.note || risk.kind}
                                  color="error"
                                  size="small"
                                />
                              ))}
                            </Box>
                          ) : (
                            <Chip
                              icon={<CheckCircleIcon />}
                              label="Secure - No vulnerabilities"
                              color="success"
                              size="small"
                            />
                          )}
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      </Container>
    </Box>
  );
}