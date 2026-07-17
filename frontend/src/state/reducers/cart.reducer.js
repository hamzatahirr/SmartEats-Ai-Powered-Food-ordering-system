import { cart } from "../keys";

const initState = {
  cartItems: {},
  cartList: [],
  updatingCart: false,
  error: null,
};

export const reducer = (state = initState, action) => {
  switch (action.type) {
    case cart.ADD_TO_CART_REQUEST:
      return {
        ...state,
        updatingCart: true,
      };
    case cart.ADD_TO_CART_SUCCESS:
      return {
        ...state,
        cartItems: action.payload.cartItems || state.cartItems,
        cartList: action.payload.cartList || state.cartList,
        updatingCart: false,
      };
    case cart.ADD_TO_CART_FAILURE:
      return {
        ...state,
        updatingCart: false,
        error: action.payload?.error || null,
      };
    case cart.REMOVE_CART_ITEM_REQUEST:
      return {
        ...state,
        updatingCart: true,
      };
    case cart.REMOVE_CART_ITEM_SUCCESS:
      return {
        ...state,
        updatingCart: false,
      };
    case cart.REMOVE_CART_ITEM_FAILURE:
      return {
        ...state,
        updatingCart: false,
        error: action.payload?.error || null,
      };
    case cart.RESET_CART:
      return {
        ...initState,
      };
    default:
      return state;
  }
};
