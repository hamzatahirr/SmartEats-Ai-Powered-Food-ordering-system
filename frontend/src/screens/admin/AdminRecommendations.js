import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Grid, Button, CircularProgress, Chip, Alert, Divider } from "@mui/material";
import { Refresh, Analytics, CheckCircle, Cancel, TrendingUp, TouchApp, ShoppingCart } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

function AdminRecommendations() {
  const { getModelStatus, retrainModel, getActivityFeed } = useAction();
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [modelStatus, setModelStatus] = useState(null);
  const [activities, setActivities] = useState([]);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    const [statusResult, activityResult] = await Promise.all([
      getModelStatus(),
      getActivityFeed()
    ]);
    
    if (statusResult) {
      setModelStatus(statusResult.data);
    }
    if (activityResult) {
      setActivities(activityResult.data.activities?.slice(0, 10) || []);
    }
    setLoading(false);
  };

  const handleRetrain = async () => {
    setRetraining(true);
    setMessage(null);
    try {
      const result = await retrainModel();
      if (result) {
        setMessage({ type: "success", text: "Model retrained successfully!" });
        loadData();
      }
    } catch (error) {
      setMessage({ type: "error", text: "Failed to retrain model. Make sure you have enough training data." });
    }
    setRetraining(false);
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

  return (
    <AdminLayout>
      <Box sx={{ p: 3 }}>
        {/* Header */}
        <Typography variant="h5" sx={{ fontWeight: 700, color: "var(--text-primary)", mb: 3 }}>
          Recommendation System
        </Typography>

        {message && (
          <Alert severity={message.type} sx={{ mb: 3 }} onClose={() => setMessage(null)}>
            {message.text}
          </Alert>
        )}

        {/* Model Status Card */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent>
            <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 2 }}>
              <Typography variant="h6" sx={{ fontWeight: 600 }}>ML Model Status</Typography>
              <Chip 
                icon={modelStatus?.exists ? <CheckCircle /> : <Cancel />}
                label={modelStatus?.exists ? "Active" : "Not Trained"} 
                color={modelStatus?.exists ? "success" : "error"} 
              />
            </Box>
            
            {modelStatus?.exists ? (
              <Grid container spacing={3}>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Version</Typography>
                  <Typography variant="h6" sx={{ fontWeight: 600 }}>{modelStatus.model_version || "N/A"}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Training Timestamp</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>
                    {modelStatus.training_timestamp ? new Date(modelStatus.training_timestamp).toLocaleString() : "N/A"}
                  </Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">RMSE</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.rmse?.toFixed(4) || "N/A"}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">MAE</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.mae?.toFixed(4) || "N/A"}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Users in Model</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.num_users || 0}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Items in Model</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.num_items || 0}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Interactions</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.num_interactions || 0}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Rec. rows (shown)</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.total_shown ?? "—"}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">Rec. clicks</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.total_clicked ?? "—"}</Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">CTR %</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>
                    {modelStatus.click_through_rate != null ? modelStatus.click_through_rate : "—"}
                  </Typography>
                </Grid>
                <Grid item xs={6} sm={3}>
                  <Typography variant="body2" color="text.secondary">User activity rows</Typography>
                  <Typography variant="body1" sx={{ fontWeight: 500 }}>{modelStatus.activity_count ?? "—"}</Typography>
                </Grid>
              </Grid>
            ) : (
              <Box sx={{ textAlign: "center", py: 3 }}>
                <Typography variant="body1" color="text.secondary" sx={{ mb: 2 }}>
                  No trained model found. Train the model to enable personalized recommendations.
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  You need at least 50 user interactions before training.
                </Typography>
              </Box>
            )}

            <Divider sx={{ my: 3 }} />

            {/* Retrain Button */}
            <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <Box>
                <Typography variant="body2" color="text.secondary">
                  User activity rows (all types): {modelStatus?.activity_count ?? "—"}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  Training uses aggregated interactions (Module B), not raw activity count alone.
                </Typography>
              </Box>
              <Button 
                variant="contained" 
                startIcon={retraining ? <CircularProgress size={20} color="inherit" /> : <Refresh />}
                onClick={handleRetrain}
                disabled={retraining}
              >
                {retraining ? "Training..." : "Retrain Model"}
              </Button>
            </Box>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <CardContent>
            <Typography variant="h6" sx={{ fontWeight: 600, mb: 2 }}>Recent Activity Feed</Typography>
            
            {activities.length > 0 ? (
              <Box sx={{ display: "flex", flexDirection: "column", gap: 1 }}>
                {activities.map((activity) => (
                  <Box key={activity.id} sx={{ display: "flex", alignItems: "center", gap: 2, p: 1, bgcolor: "var(--page-bg)", borderRadius: 1 }}>
                    <Box sx={{ 
                      width: 32, 
                      height: 32, 
                      borderRadius: "50%", 
                      bgcolor: "var(--primary-light)", 
                      display: "flex", 
                      alignItems: "center", 
                      justifyContent: "center" 
                    }}>
                      {activity.activity_type === "order_placed" ? (
                        <ShoppingCart sx={{ fontSize: 16, color: "var(--primary)" }} />
                      ) : activity.activity_type === "recommendation_click" ? (
                        <TouchApp sx={{ fontSize: 16, color: "var(--primary)" }} />
                      ) : (
                        <TrendingUp sx={{ fontSize: 16, color: "var(--primary)" }} />
                      )}
                    </Box>
                    <Box sx={{ flex: 1 }}>
                      <Typography variant="body2">
                        <strong>{activity.user_email}</strong> - {activity.activity_type.replace(/_/g, " ")}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {activity.target_type} #{activity.target_id}
                      </Typography>
                    </Box>
                    <Typography variant="caption" color="text.secondary">
                      {new Date(activity.created_at).toLocaleString()}
                    </Typography>
                  </Box>
                ))}
              </Box>
            ) : (
              <Typography variant="body2" color="text.secondary" sx={{ textAlign: "center", py: 3 }}>
                No recent activity
              </Typography>
            )}
          </CardContent>
        </Card>
      </Box>
    </AdminLayout>
  );
}

export default AdminRecommendations;
