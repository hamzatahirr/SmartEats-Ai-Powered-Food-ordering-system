import { actions } from "../keys";

export const reducer = (state = { products: {}, categories: [] }, action) => {
  switch (action.type) {
    case actions.GET_PRODUCTS:
      return { ...state, products: action.payload };
    case actions.GET_PRODUCTS_FAILED:
      return { ...state, products: action.payload };
    case actions.GET_CATEGORIES:
      return { ...state, categories: action.payload };
    case actions.GET_CATEGORIES_FAILED:
      return { ...state, categories: [] };
    default:
      return state;
  }
};
