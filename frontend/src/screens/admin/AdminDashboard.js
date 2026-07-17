import React, { useEffect, useState } from "react";
import { Box, Grid, Card, CardContent, Typography, Chip, CircularProgress, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, IconButton } from "@mui/material";
import { TrendingUp, TrendingDown, People, ShoppingCart, AttachMoney, Star, Restaurant, Refresh } from "@mui/icons-material";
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

function AdminDashboard() {
  const { getDashboardStats } = useAction();
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    const result = await getDashboardStats();
    if (result) {
      setData(result.data);
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <AdminLayout>
        <Box sx={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "60vh" }}>
          <CircularProgress />
        </Box>
      </AdminLayout>
    );
  }

  const { overview, revenue_chart, orders_by_status, top_items, category_breakdown, recent_orders, model_status } = data || {};

  return (
    <AdminLayout>
      <Box sx={{ p: 3 }}>
        {/* Header */}
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 3 }}>
          <Typography variant="h5" sx={{ fontWeight: 700, color: "var(--text-primary)" }}>
            Dashboard Overview
          </Typography>
          <Chip icon={<Refresh />} label="Refresh" onClick={loadData} variant="outlined" />
        </Box>

        {/* Stats Cards */}
        <Grid container spacing={3} sx={{ mb: 4 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>Total Users</Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: "var(--primary)" }}>{overview?.total_users || 0}</Typography>
                    <Typography variant="caption" color="success.main">
                      <TrendingUp sx={{ fontSize: 14 }} /> +{overview?.new_users_today || 0} today
                    </Typography>
                  </Box>
                  <Box sx={{ bgcolor: "var(--primary-light)", p: 1.5, borderRadius: "50%" }}>
                    <People sx={{ color: "var(--primary)", fontSize: 28 }} />
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>Total Orders</Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: "var(--accent)" }}>{overview?.total_orders || 0}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {overview?.orders_today || 0} today
                    </Typography>
                  </Box>
                  <Box sx={{ bgcolor: "#E0F7F6", p: 1.5, borderRadius: "50%" }}>
                    <ShoppingCart sx={{ color: "var(--accent)", fontSize: 28 }} />
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>Revenue (Month)</Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: "var(--success)" }}>${overview?.revenue_month?.toLocaleString() || 0}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      ${overview?.revenue_week?.toLocaleString() || 0} this week
                    </Typography>
                  </Box>
                  <Box sx={{ bgcolor: "#E8F5E9", p: 1.5, borderRadius: "50%" }}>
                    <AttachMoney sx={{ color: "var(--success)", fontSize: 28 }} />
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Box sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <Box>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 0.5 }}>Avg Rating</Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: "#FBBC04" }}>{overview?.average_rating || "N/A"}</Typography>
                    <Typography variant="caption" color="text.secondary">
                      {overview?.menu_items_count || 0} menu items
                    </Typography>
                  </Box>
                  <Box sx={{ bgcolor: "#FFF8E1", p: 1.5, borderRadius: "50%" }}>
                    <Star sx={{ color: "#FBBC04", fontSize: 28 }} />
                  </Box>
                </Box>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Charts and Tables */}
        <Grid container spacing={3}>
          {/* Revenue Chart */}
          <Grid item xs={12} lg={8}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>Revenue (Last 30 Days)</Typography>
                <Box sx={{ height: 250, display: "flex", alignItems: "flex-end", gap: 1, px: 1 }}>
                  {revenue_chart?.slice(-14).map((day, idx) => {
                    const maxRevenue = Math.max(...revenue_chart.map(d => d.revenue));
                    const height = maxRevenue > 0 ? (day.revenue / maxRevenue) * 200 : 0;
                    return (
                      <Box key={idx} sx={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", gap: 0.5 }}>
                        <Box sx={{ 
                          width: "100%", 
                          height: Math.max(height, 4), 
                          bgcolor: "var(--primary)", 
                          borderRadius: "4px 4px 0 0",
                          transition: "height 0.3s"
                        }} />
                        <Typography variant="caption" sx={{ fontSize: "0.6rem", color: "text.secondary" }}>
                          {new Date(day.date).getDate()}
                        </Typography>
                      </Box>
                    );
                  })}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {/* Orders by Status */}
          <Grid item xs={12} lg={4}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>Orders by Status</Typography>
                <Box sx={{ display: "flex", flexDirection: "column", gap: 1.5 }}>
                  {orders_by_status?.map((item) => (
                    <Box key={item.status} sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                      <Chip 
                        label={item.status.replace("_", " ")} 
                        color={statusColors[item.status] || "default"} 
                        size="small" 
                        sx={{ textTransform: "capitalize" }}
                      />
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>{item.count}</Typography>
                    </Box>
                  ))}
                </Box>
              </CardContent>
            </Card>
          </Grid>

          {/* Top Items */}
          <Grid item xs={12} lg={6}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>Top Selling Items</Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Item</TableCell>
                        <TableCell align="right">Orders</TableCell>
                        <TableCell align="right">Revenue</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {top_items?.slice(0, 5).map((item) => (
                        <TableRow key={item.id} hover>
                          <TableCell sx={{ fontWeight: 500 }}>{item.name}</TableCell>
                          <TableCell align="right">{item.total_orders}</TableCell>
                          <TableCell align="right">${item.total_revenue?.toLocaleString()}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>

          {/* Category Breakdown */}
          <Grid item xs={12} lg={6}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>Category Performance</Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Category</TableCell>
                        <TableCell align="right">Orders</TableCell>
                        <TableCell align="right">Revenue</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {category_breakdown?.map((cat, idx) => (
                        <TableRow key={idx} hover>
                          <TableCell sx={{ fontWeight: 500 }}>{cat.category}</TableCell>
                          <TableCell align="right">{cat.order_count}</TableCell>
                          <TableCell align="right">${cat.revenue?.toLocaleString()}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>

          {/* Recent Orders */}
          <Grid item xs={12}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>Recent Orders</Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Order ID</TableCell>
                        <TableCell>Customer</TableCell>
                        <TableCell>Status</TableCell>
                        <TableCell align="right">Total</TableCell>
                        <TableCell>Date</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {recent_orders?.map((order) => (
                        <TableRow key={order.id} hover>
                          <TableCell sx={{ fontWeight: 500 }}>#{order.order_id}</TableCell>
                          <TableCell>{order.user_email}</TableCell>
                          <TableCell>
                            <Chip 
                              label={order.status} 
                              color={statusColors[order.status] || "default"} 
                              size="small" 
                              sx={{ textTransform: "capitalize" }}
                            />
                          </TableCell>
                          <TableCell align="right">${order.total?.toLocaleString()}</TableCell>
                          <TableCell>{new Date(order.ordered_at).toLocaleDateString()}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>

          {/* Model Status */}
          <Grid item xs={12}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", bgcolor: model_status?.exists ? "var(--success)" : "var(--warning)", color: "white" }}>
              <CardContent sx={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                <Box>
                  <Typography variant="h6" sx={{ fontWeight: 600 }}>ML Model Status</Typography>
                  <Typography variant="body2">
                    {model_status?.exists 
                      ? `Version: ${model_status?.model_version || "N/A"} | Training Data: ${model_status?.activity_count || 0} interactions`
                      : "No trained model found. Train model to enable recommendations."
                    }
                  </Typography>
                </Box>
                <Chip 
                  label={model_status?.exists ? "Active" : "Inactive"} 
                  sx={{ bgcolor: "rgba(255,255,255,0.2)", color: "white" }} 
                />
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Box>
    </AdminLayout>
  );
}

export default AdminDashboard;
