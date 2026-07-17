import React from "react";
import { Route, Routes, Navigate, useNavigate, useLocation } from "react-router-dom";
import { useSelector } from "react-redux";
import { useAction } from "./state/actions/index.action";
import Cart from "./screens/Cart";
import SignIn from "./screens/Signin";
import SignUp from "./screens/Signup";
import Home from "./screens/Home";
import NavBar from "./components/Navbar";
import SideBar from "./components/Sidebar";
import Orders from "./screens/Orders";
import Payments from "./screens/Payments";
import Profile from "./screens/Profile";
import AdminDashboard from "./screens/admin/AdminDashboard";
import AdminOrders from "./screens/admin/AdminOrders";
import AdminUsers from "./screens/admin/AdminUsers";
import AdminReviews from "./screens/admin/AdminReviews";
import AdminMenuAnalytics from "./screens/admin/AdminMenuAnalytics";
import AdminRecommendations from "./screens/admin/AdminRecommendations";
import AdminLogs from "./screens/admin/AdminLogs";
import AdminMenu from "./screens/admin/AdminMenu";
import FoodDetail from "./screens/FoodDetail";

function App() {
  const auth = useSelector((state) => state.auth);
  const navigate = useNavigate();
  const location = useLocation();
  const { isUserLoggedIn, getCartItems, getOrders } = useAction();
  
  React.useEffect(() => {
    if (!auth.authenticated) {
      isUserLoggedIn();
    }
  }, []);

  React.useEffect(() => {
    if (auth.authenticated && auth.token) {
      getCartItems();
      getOrders();
    }
  }, [auth.authenticated, auth.token]);

  // Auto-redirect admin to /admin after login
  React.useEffect(() => {
    if (auth.authenticated && auth.user) {
      const isAdmin = auth.user.role === 'admin' || auth.user.isAdmin === true;
      // Only redirect to admin if on signin page and user is admin
      if (isAdmin && location.pathname === '/signin') {
        navigate('/admin', { replace: true });
      }
    }
  }, [auth.authenticated, auth.user, location.pathname, navigate]);

  const [state, setState] = React.useState({
    left: false,
  });
  const toggleDrawer = (anchor, open) => (event) => {
    if (
      event.type === "keydown" &&
      (event.key === "Tab" || event.key === "Shift")
    ) {
      return;
    }

    setState({ [anchor]: open });
  };

  return (
    <>
      <NavBar toggleDrawer={toggleDrawer} drawerState={state} />
      <SideBar toggleDrawer={toggleDrawer} drawerState={state} />

      <Routes>
        <Route path="/" element={<Navigate replace to="/home" />} />
        <Route path="/home" element={<Home />} />
        <Route path="/signin" element={<SignIn />} />
        <Route path="/signup" element={<SignUp />} />
        <Route path="/cart" element={<Cart />} />
        <Route path="/orders" element={<Orders />} />
        <Route path="/payments" element={<Payments />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/food/:id" element={<FoodDetail />} />
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/admin/orders" element={<AdminOrders />} />
        <Route path="/admin/users" element={<AdminUsers />} />
        <Route path="/admin/reviews" element={<AdminReviews />} />
        <Route path="/admin/menu-analytics" element={<AdminMenuAnalytics />} />
        <Route path="/admin/recommendations" element={<AdminRecommendations />} />
        <Route path="/admin/logs" element={<AdminLogs />} />
        <Route path="/admin/menu" element={<AdminMenu />} />
      </Routes>
    </>
  );
}

export default App;
