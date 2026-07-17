import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Chip, TextField, MenuItem, Select, FormControl, InputLabel, CircularProgress, Pagination, Avatar, Grid, CardHeader } from "@mui/material";
import { AdminPanelSettings, Person, History, Flag, ToggleOn, Refresh } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

const actionLabels = {
  user_toggle_active: "User Status Changed",
  recommendation_model_retrain: "Model Retrained",
  order_status_changed: "Order Status Changed",
  review_approved: "Review Approved",
  review_flagged: "Review Flagged",
};

const actionColors = {
  user_toggle_active: "info",
  recommendation_model_retrain: "success",
  order_status_changed: "warning",
  review_approved: "success",
  review_flagged: "error",
};

function AdminLogs() {
  const { getAdminLogs } = useAction();
  const [loading, setLoading] = useState(true);
  const [logs, setLogs] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, per_page: 20, total: 0, pages: 0 });
  const [filters, setFilters] = useState({ admin_id: "", action: "" });

  useEffect(() => {
    loadLogs();
  }, [pagination.page, filters.admin_id, filters.action]);

  const loadLogs = async () => {
    setLoading(true);
    const result = await getAdminLogs(pagination.page, pagination.per_page, filters.admin_id, filters.action);
    if (result) {
      setLogs(result.data || []);
      setPagination(prev => ({
        ...prev,
        total: result.pagination?.total || 0,
        pages: result.pagination?.pages || 0
      }));
    }
    setLoading(false);
  };

  const handlePageChange = (event, value) => {
    setPagination(prev => ({ ...prev, page: value }));
  };

  if (loading && logs.length === 0) {
    return (
      <AdminLayout>
        <Box sx={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "60vh" }}>
          <CircularProgress />
        </Box>
      </AdminLayout>
    );
  }

  return (
    <AdminLayout>
      <Box sx={{ p: 3 }}>
        {/* Header */}
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 3 }}>
          <Typography variant="h5" sx={{ fontWeight: 700, color: "var(--text-primary)" }}>
            Activity Logs
          </Typography>
        </Box>

        {/* Filters */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent sx={{ display: "flex", gap: 2, flexWrap: "wrap" }}>
            <FormControl size="small" sx={{ minWidth: 180 }}>
              <InputLabel>Action Type</InputLabel>
              <Select
                value={filters.action}
                label="Action Type"
                onChange={(e) => setFilters(prev => ({ ...prev, action: e.target.value }))}
              >
                <MenuItem value="">All Actions</MenuItem>
                <MenuItem value="user_toggle_active">User Status Changed</MenuItem>
                <MenuItem value="recommendation_model_retrain">Model Retrained</MenuItem>
                <MenuItem value="order_status_changed">Order Status Changed</MenuItem>
                <MenuItem value="review_approved">Review Approved</MenuItem>
                <MenuItem value="review_flagged">Review Flagged</MenuItem>
              </Select>
            </FormControl>
          </CardContent>
        </Card>

        {/* Stats Cards */}
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={6} sm={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                <Avatar sx={{ bgcolor: "var(--primary-light)" }}>
                  <History sx={{ color: "var(--primary)" }} />
                </Avatar>
                <Box>
                  <Typography variant="h5" sx={{ fontWeight: 700 }}>{pagination.total}</Typography>
                  <Typography variant="caption" color="text.secondary">Total Logs</Typography>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Logs Table */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Timestamp</TableCell>
                  <TableCell>Admin</TableCell>
                  <TableCell>Action</TableCell>
                  <TableCell>Target</TableCell>
                  <TableCell>Details</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {logs.map((log) => (
                  <TableRow key={log.id} hover>
                    <TableCell>
                      <Typography variant="body2">
                        {new Date(log.created_at).toLocaleString()}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                        <Avatar sx={{ width: 28, height: 28, bgcolor: "var(--accent)", fontSize: "0.7rem" }}>
                          {log.admin_email?.[0] || "?"}
                        </Avatar>
                        <Typography variant="body2">
                          {log.admin_email || "System"}
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={actionLabels[log.action] || log.action} 
                        color={actionColors[log.action] || "default"} 
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" sx={{ textTransform: "capitalize" }}>
                        {log.target_type} #{log.target_id}
                      </Typography>
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 200 }}>
                        {log.details || "—"}
                      </Typography>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
          
          {/* Pagination */}
          {pagination.pages > 1 && (
            <Box sx={{ p: 2, display: "flex", justifyContent: "center" }}>
              <Pagination 
                count={pagination.pages} 
                page={pagination.page} 
                onChange={handlePageChange} 
                color="primary" 
              />
            </Box>
          )}
        </Card>
      </Box>
    </AdminLayout>
  );
}

export default AdminLogs;
