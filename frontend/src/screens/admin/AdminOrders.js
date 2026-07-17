import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Chip, TextField, MenuItem, Select, FormControl, InputLabel, IconButton, CircularProgress, Dialog, DialogTitle, DialogContent, DialogActions, Button, Grid, Pagination } from "@mui/material";
import { Search, Visibility, Edit, FilterList } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

const statusColors = {
  pending: "warning",
  confirmed: "info",
  preparing: "primary",
  out_for_delivery: "secondary",
  delivered: "success",
  cancelled: "error",
};

const statusOptions = ["pending", "confirmed", "preparing", "out_for_delivery", "delivered", "cancelled"];

function AdminOrders() {
  const { getAllOrders, updateOrderStatus } = useAction();
  const [loading, setLoading] = useState(true);
  const [orders, setOrders] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, per_page: 20, total: 0, pages: 0 });
  const [filters, setFilters] = useState({ status: "", search: "" });
  const [editDialog, setEditDialog] = useState({ open: false, order: null, newStatus: "" });
  const [updating, setUpdating] = useState(false);

  useEffect(() => {
    loadOrders();
  }, [pagination.page, filters.status]);

  const loadOrders = async () => {
    setLoading(true);
    const filterParams = { page: pagination.page, per_page: pagination.per_page };
    if (filters.status) filterParams.status = filters.status;
    if (filters.search) filterParams.search = filters.search;

    const result = await getAllOrders(filterParams);
    console.log("Orders result:", result);
    if (result) {
      setOrders(result.data || []);
      setPagination(prev => ({
        ...prev,
        total: result.pagination?.total || 0,
        pages: result.pagination?.pages || 0
      }));
    }
    setLoading(false);
  };

  const handleStatusUpdate = async () => {
    setUpdating(true);
    try {
      await updateOrderStatus(editDialog.order.id, editDialog.newStatus);
      setEditDialog({ open: false, order: null, newStatus: "" });
      loadOrders();
    } catch (error) {
      console.error("Failed to update status");
    }
    setUpdating(false);
  };

  const handlePageChange = (event, value) => {
    setPagination(prev => ({ ...prev, page: value }));
  };

  if (loading && orders.length === 0) {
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
        <Typography variant="h5" sx={{ fontWeight: 700, color: "var(--text-primary)", mb: 3 }}>
          Order Management
        </Typography>

        {/* Filters */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent sx={{ display: "flex", gap: 2, flexWrap: "wrap" }}>
            <TextField
              label="Search Order ID"
              size="small"
              value={filters.search}
              onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
              sx={{ minWidth: 200 }}
            />
            <FormControl size="small" sx={{ minWidth: 180 }}>
              <InputLabel>Status</InputLabel>
              <Select
                value={filters.status}
                label="Status"
                onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
              >
                <MenuItem value="">All</MenuItem>
                {statusOptions.map(status => (
                  <MenuItem key={status} value={status} sx={{ textTransform: "capitalize" }}>
                    {status.replace("_", " ")}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </CardContent>
        </Card>

        {/* Orders Table */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Order ID</TableCell>
                  <TableCell>Customer</TableCell>
                  <TableCell>Items</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell align="right">Total</TableCell>
                  <TableCell>Date</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {orders.map((order) => (
                  <TableRow key={order.id} hover>
                    <TableCell sx={{ fontWeight: 600 }}>#{order.order_id}</TableCell>
                    <TableCell>{order.user?.email || "Unknown"}</TableCell>
                    <TableCell>{order.items?.length || 0} items</TableCell>
                    <TableCell>
                      <Chip
                        label={order.status}
                        color={statusColors[order.status] || "default"}
                        size="small"
                        sx={{ textTransform: "capitalize" }}
                      />
                    </TableCell>
                    <TableCell align="right">${order.total_amount?.toLocaleString()}</TableCell>
                    <TableCell>{new Date(order.orderedAt).toLocaleDateString()}</TableCell>
                    <TableCell align="center">
                      <IconButton
                        size="small"
                        onClick={() => setEditDialog({ open: true, order, newStatus: order.status })}
                        disabled={order.status === "delivered" || order.status === "cancelled"}
                      >
                        <Edit fontSize="small" />
                      </IconButton>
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

        {/* Edit Status Dialog */}
        <Dialog open={editDialog.open} onClose={() => setEditDialog({ open: false, order: null, newStatus: "" })}>
          <DialogTitle>Update Order Status</DialogTitle>
          <DialogContent>
            <Typography variant="body2" sx={{ mb: 2 }}>
              Order #{editDialog.order?.order_id}
            </Typography>
            <FormControl fullWidth sx={{ mt: 1 }}>
              <InputLabel>New Status</InputLabel>
              <Select
                value={editDialog.newStatus}
                label="New Status"
                onChange={(e) => setEditDialog(prev => ({ ...prev, newStatus: e.target.value }))}
              >
                {statusOptions.map(status => (
                  <MenuItem key={status} value={status} sx={{ textTransform: "capitalize" }}>
                    {status.replace("_", " ")}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setEditDialog({ open: false, order: null, newStatus: "" })}>Cancel</Button>
            <Button
              onClick={handleStatusUpdate}
              variant="contained"
              disabled={updating || editDialog.newStatus === editDialog.order?.status}
            >
              {updating ? <CircularProgress size={20} /> : "Update"}
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </AdminLayout>
  );
}

export default AdminOrders;
