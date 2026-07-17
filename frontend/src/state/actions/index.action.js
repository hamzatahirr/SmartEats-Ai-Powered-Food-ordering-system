import { getProducts, getCategories, getMenuItems, searchItems, getProductsByCategory, getItemById } from "./products.action";
import { getMessage } from "./chatbot.action";
import { isUserLoggedIn, signin, signout, signup, getProfile, updateProfile, updatePreferences, refreshToken, processOnboarding } from "./auth.action";
import {
  getCartItems,
  addToCart,
  removeCartItem,
  updateCartItemQuantity,
  clearCart,
  validatePromoCode,
  placeOrder,
} from "./cart.action";
import {
  getOrders,
  addToOrders,
  removeOrder,
  updateOrder,
  cancelOrder,
  getOrderById,
} from "./order.action";
import { submitReview, getItemReviews, getMyReviews, canReview } from "./review.action";
import { getPersonalizedRecommendations, getTrendingItems, trackRecommendationClick, refreshRecommendations } from "./recommendation.action";
import { getDashboardStats, getAllUsers, toggleUserActive, getAllOrders, updateOrderStatus, getAllReviews, approveReview, flagReview, getMenuAnalytics, getAdminLogs, getActivityFeed, retrainModel, getModelStatus, getMenuItems as getAdminMenuItems, getMenuItemById, createMenuItem, updateMenuItem, deleteMenuItem, getCategories as getAdminCategories } from "./admin.action";
import { bindActionCreators } from "redux";
import { useDispatch } from "react-redux";
const actionCreators = {
  getProducts,
  getCategories,
  getMenuItems,
  searchItems,
  getProductsByCategory,
  getItemById,
  getMessage,
  isUserLoggedIn,
  signin,
  signout,
  signup,
  getProfile,
  updateProfile,
  updatePreferences,
  refreshToken,
  processOnboarding,
  getCartItems,
  addToCart,
  removeCartItem,
  updateCartItemQuantity,
  clearCart,
  validatePromoCode,
  placeOrder,
  getOrders,
  addToOrders,
  removeOrder,
  updateOrder,
  cancelOrder,
  getOrderById,
  submitReview,
  getItemReviews,
  getMyReviews,
  canReview,
  getPersonalizedRecommendations,
  getTrendingItems,
  trackRecommendationClick,
  refreshRecommendations,
  getDashboardStats,
  getAllUsers,
  toggleUserActive,
  getAllOrders,
  updateOrderStatus,
  getAllReviews,
  approveReview,
  flagReview,
  getMenuAnalytics,
  getAdminLogs,
  getActivityFeed,
  retrainModel,
  getModelStatus,
  getAdminMenuItems,
  getMenuItemById,
  createMenuItem,
  updateMenuItem,
  deleteMenuItem,
  getAdminCategories,
};

export const useAction = () => {
  return bindActionCreators(actionCreators, useDispatch());
};
