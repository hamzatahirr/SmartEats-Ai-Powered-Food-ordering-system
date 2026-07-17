import axios from "../../utils/helper";
import { order as orderKeys } from "../keys";

export const getOrders = (status = null, page = 1, perPage = 20) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      dispatch({ type: orderKeys.ADD_TO_ORDER_REQUEST });
      const res = await axios.post(`/orders/get`, { status, page, per_page: perPage });
      if (res.status === 200) {
        const responseData = res.data.data || res.data;
        dispatch({
          type: orderKeys.ADD_TO_ORDER_SUCCESS,
          payload: { orderedItems: Array.isArray(responseData) ? responseData : [] },
        });
        return responseData;
      }
    } catch (error) {
      dispatch({ type: orderKeys.ADD_TO_ORDER_FAILURE });
    }
  };
};

export const getOrderById = (orderId) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      const res = await axios.post(`/orders/single`, { order_id: orderId });
      if (res.status === 200) {
        const responseData = res.data.data || res.data;
        return responseData.order;
      }
    } catch (error) {
      console.error("Failed to get order:", error);
    }
  };
};

export const addToOrders = (orderData) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    dispatch({ type: orderKeys.ADD_TO_ORDER_REQUEST });
    try {
      const res = await axios.post(`/orders/add`, orderData);
      if (res.status === 201) {
        dispatch(getOrders());
        return res.data;
      }
    } catch (err) {
      dispatch({ type: orderKeys.ADD_TO_ORDER_FAILURE });
      throw err;
    }
  };
};

export const cancelOrder = (orderId) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      dispatch({ type: orderKeys.REMOVE_ORDER_ITEM_REQUEST });
      const res = await axios.post(`/orders/cancel`, { order_id: orderId });
      if (res.status === 200) {
        dispatch({ type: orderKeys.REMOVE_ORDER_ITEM_SUCCESS });
        dispatch(getOrders());
        return res.data;
      }
    } catch (error) {
      dispatch({ type: orderKeys.REMOVE_ORDER_ITEM_FAILURE });
      throw error;
    }
  };
};

export const validatePromoCode = (code) => {
  return async () => {
    const token = localStorage.getItem("token");
    if (!token) return { is_valid: false, message: "Not authenticated" };
    
    try {
      const res = await axios.get(`/orders/validate-promo?code=${code}`);
      return res.data;
    } catch (error) {
      return { is_valid: false, message: "Invalid promo code" };
    }
  };
};

export const removeOrder = (payload) => {
  return async (dispatch) => {
    console.log("removeOrder called with:", payload);
  };
};

export const updateOrder = () => {
  return;
};
