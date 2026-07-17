import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Chip, TextField, MenuItem, Select, FormControl, InputLabel, IconButton, CircularProgress, Avatar, Switch, Pagination, Grid } from "@mui/material";
import { Search, Edit, Person, Email, CalendarMonth } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

function AdminUsers() {
  const { getAllUsers, toggleUserActive } = useAction();
  const [loading, setLoading] = useState(true);
  const [users, setUsers] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, per_page: 20, total: 0, pages: 0 });
  const [filters, setFilters] = useState({ search: "", role: "", isActive: "" });
  const [toggling, setToggling] = useState(null);

  useEffect(() => {
    loadUsers();
  }, [pagination.page, filters.search, filters.role, filters.isActive]);

  const loadUsers = async () => {
    setLoading(true);
    const result = await getAllUsers(
      pagination.page,
      pagination.per_page,
      filters.search,
      filters.role,
      filters.isActive
    );
    console.log("Users result:", result);
    if (result) {
      setUsers(result.data || []);
      setPagination(prev => ({
        ...prev,
        total: result.pagination?.total || 0,
        pages: result.pagination?.pages || 0
      }));
    }
    setLoading(false);
  };

  const handleToggleActive = async (userId) => {
    setToggling(userId);
    try {
      await toggleUserActive(userId);
      loadUsers();
    } catch (error) {
      console.error("Failed to toggle user status");
    }
    setToggling(null);
  };

  const handlePageChange = (event, value) => {
    setPagination(prev => ({ ...prev, page: value }));
  };

  if (loading && users.length === 0) {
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
          User Management
        </Typography>

        {/* Filters */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent sx={{ display: "flex", gap: 2, flexWrap: "wrap" }}>
            <TextField
              label="Search by email"
              size="small"
              value={filters.search}
              onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
              sx={{ minWidth: 250 }}
            />
            <FormControl size="small" sx={{ minWidth: 150 }}>
              <InputLabel>Role</InputLabel>
              <Select
                value={filters.role}
                label="Role"
                onChange={(e) => setFilters(prev => ({ ...prev, role: e.target.value }))}
              >
                <MenuItem value="">All</MenuItem>
                <MenuItem value="admin">Admin</MenuItem>
                <MenuItem value="customer">Customer</MenuItem>
              </Select>
            </FormControl>
            <FormControl size="small" sx={{ minWidth: 150 }}>
              <InputLabel>Status</InputLabel>
              <Select
                value={filters.isActive}
                label="Status"
                onChange={(e) => setFilters(prev => ({ ...prev, isActive: e.target.value }))}
              >
                <MenuItem value="">All</MenuItem>
                <MenuItem value="true">Active</MenuItem>
                <MenuItem value="false">Inactive</MenuItem>
              </Select>
            </FormControl>
          </CardContent>
        </Card>

        {/* Users Table */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>User</TableCell>
                  <TableCell>Role</TableCell>
                  <TableCell align="center">Orders</TableCell>
                  <TableCell align="right">Total Spent</TableCell>
                  <TableCell align="center">Status</TableCell>
                  <TableCell>Joined</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {users.map((user) => (
                  <TableRow key={user.id} hover>
                    <TableCell>
                      <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
                        <Avatar sx={{ bgcolor: user.is_active ? "var(--primary)" : "grey.400", width: 36, height: 36 }}>
                          {user.first_name?.[0]}{user.last_name?.[0]}
                        </Avatar>
                        <Box>
                          <Typography variant="body2" sx={{ fontWeight: 600 }}>
                            {user.first_name} {user.last_name}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {user.email}
                          </Typography>
                        </Box>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Chip 
                        label={user.role} 
                        color={user.role === "admin" ? "secondary" : "default"} 
                        size="small" 
                        sx={{ textTransform: "capitalize" }}
                      />
                    </TableCell>
                    <TableCell align="center">{user.order_count || 0}</TableCell>
                    <TableCell align="right">${user.total_spent?.toLocaleString() || 0}</TableCell>
                    <TableCell align="center">
                      <Chip 
                        label={user.is_active ? "Active" : "Inactive"} 
                        color={user.is_active ? "success" : "error"} 
                        size="small" 
                      />
                    </TableCell>
                    <TableCell>{new Date(user.created_at).toLocaleDateString()}</TableCell>
                    <TableCell align="center">
                      <Switch
                        checked={user.is_active}
                        onChange={() => handleToggleActive(user.id)}
                        disabled={toggling === user.id}
                        size="small"
                        color="success"
                      />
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

export default AdminUsers;
