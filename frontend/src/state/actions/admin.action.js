import axios from "../../utils/helper";

export const getDashboardStats = () => {
  return async () => {
    try {
      const res = await axios.get(`/admin/dashboard`);
      return res.data;
    } catch (error) {
      console.error("Failed to get dashboard:", error);
      return null;
    }
  };
};

export const getAllUsers = (page = 1, perPage = 50, search = "", role = "", isActive = "") => {
  return async () => {
    try {
      const params = new URLSearchParams();
      params.append("page", page);
      params.append("per_page", perPage);
      if (search) params.append("search", search);
      if (role) params.append("role", role);
      if (isActive) params.append("is_active", isActive);

      const res = await axios.get(`/admin/users?${params.toString()}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get users:", error);
      return null;
    }
  };
};

export const getUserById = (userId) => {
  return async () => {
    try {
      const res = await axios.get(`/admin/users/${userId}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get user:", error);
      return null;
    }
  };
};

export const toggleUserActive = (userId) => {
  return async () => {
    try {
      const res = await axios.post(`/admin/users/${userId}/toggle-active`);
      return res.data;
    } catch (error) {
      console.error("Failed to toggle user:", error);
      throw error;
    }
  };
};

export const getAllOrders = (filters = {}) => {
  return async () => {
    try {
      const res = await axios.post(`/admin/orders`, filters);
      return res.data;
    } catch (error) {
      console.error("Failed to get orders:", error);
      return null;
    }
  };
};

export const updateOrderStatus = (orderId, status) => {
  return async () => {
    try {
      const res = await axios.put(`/admin/orders/${orderId}/status`, { status });
      return res.data;
    } catch (error) {
      console.error("Failed to update order:", error);
      throw error;
    }
  };
};

export const getAllReviews = (filters = {}) => {
  return async () => {
    try {
      const res = await axios.post(`/admin/feedback/reviews`, filters);
      return res.data;
    } catch (error) {
      console.error("Failed to get reviews:", error);
      return null;
    }
  };
};

export const approveReview = (reviewId) => {
  return async () => {
    try {
      const res = await axios.put(`/admin/feedback/reviews/${reviewId}/approve`);
      return res.data;
    } catch (error) {
      console.error("Failed to approve review:", error);
      throw error;
    }
  };
};

export const flagReview = (reviewId) => {
  return async () => {
    try {
      const res = await axios.put(`/admin/feedback/reviews/${reviewId}/flag`);
      return res.data;
    } catch (error) {
      console.error("Failed to flag review:", error);
      throw error;
    }
  };
};

export const getMenuAnalytics = () => {
  return async () => {
    try {
      const res = await axios.get(`/admin/menu/analytics`);
      return res.data;
    } catch (error) {
      console.error("Failed to get menu analytics:", error);
      return null;
    }
  };
};

export const getAdminLogs = (page = 1, perPage = 50, adminId = "", action = "") => {
  return async () => {
    try {
      const params = new URLSearchParams();
      params.append("page", page);
      params.append("per_page", perPage);
      if (adminId) params.append("admin_id", adminId);
      if (action) params.append("action", action);

      const res = await axios.get(`/admin/logs?${params.toString()}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get logs:", error);
      return null;
    }
  };
};

export const getActivityFeed = () => {
  return async () => {
    try {
      const res = await axios.get(`/admin/activity-feed`);
      return res.data;
    } catch (error) {
      console.error("Failed to get activity feed:", error);
      return null;
    }
  };
};

export const retrainModel = () => {
  return async () => {
    try {
      const res = await axios.post(`/admin/recommendations/retrain`);
      return res.data;
    } catch (error) {
      console.error("Failed to retrain model:", error);
      throw error;
    }
  };
};

export const getModelStatus = () => {
  return async () => {
    try {
      const res = await axios.get(`/admin/recommendations/status`);
      return res.data;
    } catch (error) {
      console.error("Failed to get model status:", error);
      return null;
    }
  };
};

export const getMenuItems = (page = 1, perPage = 50, search = "") => {
  return async () => {
    try {
      const params = new URLSearchParams();
      params.append("page", page);
      params.append("per_page", perPage);
      if (search) params.append("search", search);

      const res = await axios.get(`/admin/menu/items?${params.toString()}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get menu items:", error);
      return null;
    }
  };
};

export const getMenuItemById = (itemId) => {
  return async () => {
    try {
      const res = await axios.get(`/menu/items/${itemId}`);
      return res.data;
    } catch (error) {
      console.error("Failed to get menu item:", error);
      return null;
    }
  };
};

export const createMenuItem = (data) => {
  return async () => {
    try {
      const res = await axios.post(`/menu/admin/items`, data, {
        headers: { "Content-Type": "application/json" },
      });
      return res.data;
    } catch (error) {
      console.error("Failed to create menu item:", error);
      throw error;
    }
  };
};

export const updateMenuItem = (itemId, data) => {
  return async () => {
    try {
      const res = await axios.put(`/menu/admin/items/${itemId}`, data, {
        headers: { "Content-Type": "application/json" },
      });
      return res.data;
    } catch (error) {
      console.error("Failed to update menu item:", error);
      console.error("Error response:", error.response?.data);
      throw error;
    }
  };
};

export const deleteMenuItem = (itemId) => {
  return async () => {
    try {
      const res = await axios.post(`/menu/admin/items/${itemId}/deactivate`);
      return res.data;
    } catch (error) {
      console.error("Failed to delete menu item:", error);
      throw error;
    }
  };
};

export const getCategories = () => {
  return async () => {
    try {
      const res = await axios.get(`/menu/categories`);
      return res.data;
    } catch (error) {
      console.error("Failed to get categories:", error);
      return null;
    }
  };
};
