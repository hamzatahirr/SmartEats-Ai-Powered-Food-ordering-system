import React from "react";
import { Box, Typography, Skeleton, Button } from "@mui/material";
import GridView from "./Gridview";
import { useAction } from "../state/actions/index.action";
import { useSelector } from "react-redux";

function ForYouSection() {
  const { getPersonalizedRecommendations, getTrendingItems } = useAction();
  const [recommendations, setRecommendations] = React.useState([]);
  const [loading, setLoading] = React.useState(true);
  
  const authState = useSelector((state) => state.auth);
  const isAuthenticated = authState?.authenticated ?? !!localStorage.getItem("token");

  React.useEffect(() => {
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    setLoading(true);
    try {
      if (isAuthenticated) {
        const result = await getPersonalizedRecommendations(3);
        const data = result?.data || result;
        if (data?.recommendations && data.recommendations.length > 0) {
          const items = data.recommendations
            .map(rec => rec.menu_item)
            .filter(Boolean);
          setRecommendations(items);
        } else {
          setRecommendations([]);
        }
      } else {
        const result = await getTrendingItems(3);
        const data = result?.data || result;
        if (data?.trending && data.trending.length > 0) {
          setRecommendations(data.trending);
        } else {
          setRecommendations([]);
        }
      }
    } catch (error) {
      console.error("Failed to load recommendations:", error);
      setRecommendations([]);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ px: { xs: 1, sm: 2, md: 3 }, py: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 600, mb: 2, color: "#1A1A2E" }}>
          {isAuthenticated ? "For You" : "Trending Now"}
        </Typography>
        <Box sx={{ display: "flex", gap: 2, overflow: "hidden" }}>
          {[1, 2, 3].map((i) => (
            <Box key={i} sx={{ minWidth: 250, maxWidth: 250 }}>
              <Skeleton variant="rectangular" height={140} sx={{ borderRadius: 2 }} />
              <Skeleton width="60%" height={24} sx={{ mt: 1 }} />
              <Skeleton width="80%" height={20} />
              <Skeleton width="40%" height={24} />
            </Box>
          ))}
        </Box>
      </Box>
    );
  }

  if (!recommendations || recommendations.length === 0) {
    return null;
  }

  return (
    <Box sx={{ px: { xs: 1, sm: 2, md: 3 }, py: 3, clear: "both" }}>
      <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 2 }}>
        <Typography variant="h5" sx={{ fontWeight: 600, color: "#1A1A2E" }}>
          {isAuthenticated ? "For You" : "Trending Now 🔥"}
        </Typography>
        <Button 
          size="small" 
          onClick={loadRecommendations}
          sx={{ color: "#1A73E8" }}
        >
          Refresh
        </Button>
      </Box>
      <GridView products={recommendations} />
    </Box>
  );
}

export default ForYouSection;