import axios from "../../utils/helper";

export const submitReview = (reviewData) => {
  return async (dispatch) => {
    try {
      const res = await axios.post(`/feedback/submit`, reviewData);
      return res.data;
    } catch (error) {
      throw error.response?.data || error;
    }
  };
};

export const getItemReviews = (menuItemId, page = 1, perPage = 10) => {
  return async () => {
    try {
      const res = await axios.get(`/feedback/item/${menuItemId}?page=${page}&per_page=${perPage}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get reviews:", error);
    }
  };
};

export const getMyReviews = (page = 1, perPage = 20) => {
  return async () => {
    try {
      const res = await axios.get(`/feedback/my-reviews?page=${page}&per_page=${perPage}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get my reviews:", error);
    }
  };
};

export const canReview = (menuItemId) => {
  return async () => {
    try {
      const res = await axios.get(`/feedback/can-review?menu_item_id=${menuItemId}`);
      return res.data;
    } catch (error) {
      return { can_review: false, reason: "Unable to check" };
    }
  };
};
