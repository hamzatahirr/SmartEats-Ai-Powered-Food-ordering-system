import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Chip, TextField, CircularProgress, Rating, Pagination, Grid, Avatar } from "@mui/material";
import { TrendingUp, TrendingDown, Visibility, TouchApp } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

function AdminMenuAnalytics() {
  const { getMenuAnalytics } = useAction();
  const [loading, setLoading] = useState(true);
  const [items, setItems] = useState([]);
  const [search, setSearch] = useState("");

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    const result = await getMenuAnalytics();
    if (result) {
      setItems(result.data.items);
    }
    setLoading(false);
  };

  const filteredItems = items.filter(item => 
    item.name.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) {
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
          Menu Analytics
        </Typography>

        {/* Search */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent>
            <TextField
              label="Search items"
              size="small"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              sx={{ minWidth: 300 }}
              placeholder="Search by item name..."
            />
          </CardContent>
        </Card>

        {/* Summary Cards */}
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="body2" color="text.secondary">Total Items</Typography>
                <Typography variant="h4" sx={{ fontWeight: 700, color: "var(--primary)" }}>{items.length}</Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="body2" color="text.secondary">Total Revenue</Typography>
                <Typography variant="h4" sx={{ fontWeight: 700, color: "var(--success)" }}>
                  ${items.reduce((sum, i) => sum + i.revenue, 0).toLocaleString()}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="body2" color="text.secondary">Total Orders</Typography>
                <Typography variant="h4" sx={{ fontWeight: 700, color: "var(--accent)" }}>
                  {items.reduce((sum, i) => sum + i.total_orders, 0).toLocaleString()}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
              <CardContent>
                <Typography variant="body2" color="text.secondary">Avg CTR</Typography>
                <Typography variant="h4" sx={{ fontWeight: 700, color: "#FBBC04" }}>
                  {(items.reduce((sum, i) => sum + i.ctr, 0) / items.length || 0).toFixed(1)}%
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Items Table */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Item</TableCell>
                  <TableCell>Category</TableCell>
                  <TableCell align="center">Rating</TableCell>
                  <TableCell align="right">Orders</TableCell>
                  <TableCell align="right">Revenue</TableCell>
                  <TableCell align="right">Reviews</TableCell>
                  <TableCell align="center">Recommendations</TableCell>
                  <TableCell align="center">CTR</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {filteredItems.map((item) => (
                  <TableRow key={item.id} hover>
                    <TableCell>
                      <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                        <Avatar sx={{ width: 32, height: 32, bgcolor: "var(--primary-light)", fontSize: "0.7rem", color: "var(--primary)" }}>
                          {item.name?.[0]}
                        </Avatar>
                        <Box>
                          <Typography variant="body2" sx={{ fontWeight: 600 }}>{item.name}</Typography>
                          <Typography variant="caption" color="text.secondary">${item.price}</Typography>
                        </Box>
                      </Box>
                    </TableCell>
                    <TableCell>{item.category || "N/A"}</TableCell>
                    <TableCell align="center">
                      <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                        <Rating value={item.avg_rating || 0} readOnly size="small" />
                        <Typography variant="caption">({item.review_count})</Typography>
                      </Box>
                    </TableCell>
                    <TableCell align="right">{item.total_orders}</TableCell>
                    <TableCell align="right">${item.revenue?.toLocaleString()}</TableCell>
                    <TableCell align="right">{item.review_count}</TableCell>
                    <TableCell align="center">
                      <Chip 
                        icon={<Visibility sx={{ fontSize: 14 }} />} 
                        label={item.rec_shown} 
                        size="small" 
                        variant="outlined"
                        sx={{ mr: 0.5 }}
                      />
                      <Chip 
                        icon={<TouchApp sx={{ fontSize: 14 }} />} 
                        label={item.rec_clicked} 
                        size="small" 
                        variant="outlined"
                        color="primary"
                      />
                    </TableCell>
                    <TableCell align="center">
                      <Chip 
                        label={`${item.ctr}%`} 
                        color={item.ctr > 10 ? "success" : item.ctr > 5 ? "warning" : "default"} 
                        size="small" 
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Card>
      </Box>
    </AdminLayout>
  );
}

export default AdminMenuAnalytics;
