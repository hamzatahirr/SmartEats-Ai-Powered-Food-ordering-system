import axios from "../../utils/helper";
import { cart as cartKeys } from "../keys";

const getCartItems = () => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      dispatch({ type: cartKeys.ADD_TO_CART_REQUEST });
      const res = await axios.get(`/cart/items`);
      if (res.status === 200) {
        const responseData = res.data.data || res.data;
        const items = responseData.items || [];
        const cartItems = {};
        const cartList = items.map(item => {
          const product = item.product || item.menu_item;
          if (product) {
            cartItems[product.id] = {
              ...product,
              qty: item.quantity,
              cartItemId: item.id,
            };
          }
          return { ...item, product };
        });
        dispatch({
          type: cartKeys.ADD_TO_CART_SUCCESS,
          payload: { cartItems, cartList },
        });
      }
    } catch (error) {
      dispatch({ type: cartKeys.ADD_TO_CART_FAILURE });
    }
  };
};

export const addToCart = (product, quantity = 1) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    dispatch({ type: cartKeys.ADD_TO_CART_REQUEST });
    try {
      const res = await axios.post(`/cart/add`, {
        items: [{ menu_item_id: product.id, quantity }]
      });
      if (res.status === 201 || res.status === 200) {
        dispatch(getCartItems());
      }
    } catch (err) {
      dispatch({ type: cartKeys.ADD_TO_CART_FAILURE });
    }
  };
};

export const removeCartItem = (cartItemId) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      dispatch({ type: cartKeys.REMOVE_CART_ITEM_REQUEST });
      const res = await axios.delete(`/cart/items/${cartItemId}`);
      if (res.status === 200) {
        dispatch({ type: cartKeys.REMOVE_CART_ITEM_SUCCESS });
        dispatch(getCartItems());
      }
    } catch (error) {
      dispatch({ type: cartKeys.REMOVE_CART_ITEM_FAILURE });
    }
  };
};

export const updateCartItemQuantity = (cartItemId, quantity) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      const res = await axios.put(`/cart/items/${cartItemId}`, { quantity });
      if (res.status === 200) {
        dispatch(getCartItems());
      }
    } catch (error) {
      console.error("Failed to update cart item:", error);
    }
  };
};

export const clearCart = () => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) return;
    
    try {
      const res = await axios.delete(`/cart/clear`);
      if (res.status === 200) {
        dispatch({ type: cartKeys.ADD_TO_CART_SUCCESS, payload: { cartItems: {}, cartList: [] } });
      }
    } catch (error) {
      console.error("Failed to clear cart:", error);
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

export const placeOrder = (orderData) => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (!token) {
      throw new Error("Not authenticated");
    }
    
    try {
      dispatch({ type: cartKeys.ADD_TO_CART_REQUEST });
      const res = await axios.post(`/orders/add`, orderData);
      if (res.status === 201) {
        dispatch({ type: cartKeys.RESET_CART });
        dispatch(clearCart());
        return res.data;
      }
    } catch (error) {
      dispatch({ type: cartKeys.ADD_TO_CART_FAILURE });
      throw error;
    }
  };
};

export { getCartItems };
