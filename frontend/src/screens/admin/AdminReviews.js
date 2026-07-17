import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Chip, TextField, MenuItem, Select, FormControl, InputLabel, IconButton, CircularProgress, Rating, Avatar, Pagination, Grid, Button } from "@mui/material";
import { Check, Flag, Visibility } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

function AdminReviews() {
  const { getAllReviews, approveReview, flagReview } = useAction();
  const [loading, setLoading] = useState(true);
  const [reviews, setReviews] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, per_page: 20, total: 0, pages: 0 });
  const [filters, setFilters] = useState({ is_approved: "", is_flagged: "" });
  const [actionLoading, setActionLoading] = useState(null);

  useEffect(() => {
    loadReviews();
  }, [pagination.page, filters.is_approved, filters.is_flagged]);

  const loadReviews = async () => {
    setLoading(true);
    const filterParams = { page: pagination.page, per_page: pagination.per_page };
    if (filters.is_approved) filterParams.is_approved = filters.is_approved;
    if (filters.is_flagged) filterParams.is_flagged = filters.is_flagged;

    const result = await getAllReviews(filterParams);
    console.log("Reviews result:", result);
    if (result) {
      setReviews(result.data || []);
      setPagination(prev => ({
        ...prev,
        total: result.pagination?.total || 0,
        pages: result.pagination?.pages || 0
      }));
    }
    setLoading(false);
  };

  const handleApprove = async (reviewId) => {
    setActionLoading(reviewId);
    try {
      await approveReview(reviewId);
      loadReviews();
    } catch (error) {
      console.error("Failed to approve review");
    }
    setActionLoading(null);
  };

  const handleFlag = async (reviewId) => {
    setActionLoading(reviewId);
    try {
      await flagReview(reviewId);
      loadReviews();
    } catch (error) {
      console.error("Failed to flag review");
    }
    setActionLoading(null);
  };

  const handlePageChange = (event, value) => {
    setPagination(prev => ({ ...prev, page: value }));
  };

  if (loading && reviews.length === 0) {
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
          Review Moderation
        </Typography>

        {/* Filters */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent sx={{ display: "flex", gap: 2, flexWrap: "wrap" }}>
            <FormControl size="small" sx={{ minWidth: 150 }}>
              <InputLabel>Approval</InputLabel>
              <Select
                value={filters.is_approved}
                label="Approval"
                onChange={(e) => setFilters(prev => ({ ...prev, is_approved: e.target.value }))}
              >
                <MenuItem value="">All</MenuItem>
                <MenuItem value="true">Approved</MenuItem>
                <MenuItem value="false">Pending</MenuItem>
              </Select>
            </FormControl>
            <FormControl size="small" sx={{ minWidth: 150 }}>
              <InputLabel>Flagged</InputLabel>
              <Select
                value={filters.is_flagged}
                label="Flagged"
                onChange={(e) => setFilters(prev => ({ ...prev, is_flagged: e.target.value }))}
              >
                <MenuItem value="">All</MenuItem>
                <MenuItem value="true">Flagged</MenuItem>
                <MenuItem value="false">Not Flagged</MenuItem>
              </Select>
            </FormControl>
          </CardContent>
        </Card>

        {/* Reviews Table */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>User</TableCell>
                  <TableCell>Item</TableCell>
                  <TableCell>Rating</TableCell>
                  <TableCell>Review</TableCell>
                  <TableCell align="center">Status</TableCell>
                  <TableCell>Date</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {reviews.map((review) => (
                  <TableRow key={review.id} hover>
                    <TableCell>
                      <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                        <Avatar sx={{ width: 32, height: 32, bgcolor: "var(--primary)", fontSize: "0.8rem" }}>
                          {review.author?.username?.[0]}
                        </Avatar>
                        <Typography variant="body2">
                          {review.author?.email}
                        </Typography>
                      </Box>
                    </TableCell>
                    <TableCell sx={{ fontWeight: 500 }}>{review.menu_item_id}</TableCell>
                    <TableCell>
                      <Rating value={review.rating} readOnly size="small" />
                    </TableCell>
                    <TableCell sx={{ maxWidth: 250 }}>
                      <Typography variant="body2" noWrap>{review.comment}</Typography>
                    </TableCell>
                    <TableCell align="center">
                      <Box sx={{ display: "flex", gap: 0.5, justifyContent: "center" }}>
                        <Chip
                          label={review.is_approved ? "Approved" : "Pending"}
                          color={review.is_approved ? "success" : "warning"}
                          size="small"
                        />
                        {review.is_flagged && (
                          <Chip label="Flagged" color="error" size="small" />
                        )}
                      </Box>
                    </TableCell>
                    <TableCell>{new Date(review.created_at).toLocaleDateString()}</TableCell>
                    <TableCell align="center">
                      <Box sx={{ display: "flex", gap: 0.5, justifyContent: "center" }}>
                        {!review.is_approved && (
                          <IconButton
                            size="small"
                            color="success"
                            onClick={() => handleApprove(review.id)}
                            disabled={actionLoading === review.id}
                          >
                            {actionLoading === review.id ? <CircularProgress size={20} /> : <Check />}
                          </IconButton>
                        )}
                        {!review.is_flagged && (
                          <IconButton
                            size="small"
                            color="warning"
                            onClick={() => handleFlag(review.id)}
                            disabled={actionLoading === review.id}
                          >
                            <Flag />
                          </IconButton>
                        )}
                      </Box>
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

export default AdminReviews;
