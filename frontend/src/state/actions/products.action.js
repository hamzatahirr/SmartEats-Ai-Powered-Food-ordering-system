import { actions } from "../keys";
import axios from "../../utils/helper";

export const getCategories = () => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/menu/categories`);
      if (res.status === 200) {
        dispatch({
          type: actions.GET_CATEGORIES,
          payload: res.data,
        });
      }
    } catch (error) {
      console.error("Failed to get categories:", error);
    }
  };
};

export const getMenuItems = (filters = {}) => {
  return async (dispatch) => {
    try {
      const params = new URLSearchParams();
      Object.keys(filters).forEach(key => {
        if (filters[key] !== undefined && filters[key] !== null && filters[key] !== "") {
          params.append(key, filters[key]);
        }
      });
      
      const res = await axios.get(`/menu/items?${params.toString()}`);
      if (res.status === 200) {
        dispatch({
          type: actions.GET_PRODUCTS,
          payload: res.data,
        });
        return res.data;
      }
    } catch (error) {
      console.error("Failed to get menu items:", error);
    }
  };
};

export const getItemById = (itemId) => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/menu/items/${itemId}`);
      if (res.status === 200) {
        return res.data;
      }
    } catch (error) {
      console.error("Failed to get item:", error);
    }
  };
};

export const getItemBySlug = (slug) => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/menu/items/slug/${slug}`);
      if (res.status === 200) {
        return res.data;
      }
    } catch (error) {
      console.error("Failed to get item:", error);
    }
  };
};

export const searchItems = (query, limit = 10) => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/menu/search?q=${encodeURIComponent(query)}&limit=${limit}`);
      if (res.status === 200) {
        return res.data;
      }
    } catch (error) {
      console.error("Failed to search items:", error);
    }
  };
};

// Keep the old getProducts for backward compatibility
export const getProducts = () => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/menu/items?per_page=200`);
      if (res.status === 200) {
        const data = res.data.data || res.data || [];
        const categories = {};
        
        data.forEach(item => {
          const category = item.category?.name || item.category_name || 'Uncategorized';
          if (!categories[category]) {
            categories[category] = [];
          }
          categories[category].push(item);
        });
        
        dispatch({
          type: actions.GET_PRODUCTS,
          payload: categories,
        });
      }
    } catch (error) {
      dispatch({
        type: actions.GET_PRODUCTS_FAILED,
        payload: error.response?.data?.message || "Failed to fetch products",
      });
    }
  };
};

export const getProductsByCategory = (categorySlug) => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/menu/items?category=${categorySlug}`);
      if (res.status === 200) {
        dispatch({
          type: actions.GET_PRODUCTS,
          payload: res.data,
        });
        return res.data;
      }
    } catch (error) {
      console.error("Failed to get products by category:", error);
    }
  };
};
