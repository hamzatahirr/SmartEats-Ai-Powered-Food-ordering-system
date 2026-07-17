import axios from "../../utils/helper";

export const getPersonalizedRecommendations = (count = 10) => {
  return async () => {
    try {
      const res = await axios.get(`/recommend/personalised?count=${count}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get recommendations:", error);
      return { recommendations: [], count: 0 };
    }
  };
};

export const getTrendingItems = (limit = 10) => {
  return async () => {
    try {
      const res = await axios.get(`/recommend/trending?limit=${limit}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get trending items:", error);
      return { trending: [], count: 0 };
    }
  };
};

export const trackRecommendationClick = (menuItemId) => {
  return async () => {
    try {
      await axios.post(`/recommend/click`, { menu_item_id: menuItemId });
    } catch (error) {
      console.error("Failed to track click:", error);
    }
  };
};

export const refreshRecommendations = (count = 10) => {
  return async () => {
    try {
      const res = await axios.post(`/recommend/refresh?count=${count}`);
      return res.data;
    } catch (error) {
      console.error("Failed to refresh recommendations:", error);
      return { recommendations: [], count: 0 };
    }
  };
};
