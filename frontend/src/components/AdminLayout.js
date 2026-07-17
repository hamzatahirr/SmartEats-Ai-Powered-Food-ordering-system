import React from "react";
import { Box, useMediaQuery, useTheme, CircularProgress } from "@mui/material";
import { useNavigate } from "react-router-dom";
import AdminSidebar, { drawerWidth } from "./AdminSidebar";
import { useSelector } from "react-redux";

function AdminLayout({ children }) {
  const [mobileOpen, setMobileOpen] = React.useState(false);
  const [checking, setChecking] = React.useState(true);
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down("md"));
  const auth = useSelector((state) => state.auth);
  const navigate = useNavigate();

  React.useEffect(() => {
    // Wait for auth to be loaded
    if (auth.authenticating) {
      return;
    }

    // If not authenticated, redirect to signin
    if (!auth.authenticated) {
      navigate("/signin");
      setChecking(false);
      return;
    }

    // Check if user is admin (support both role and isAdmin property)
    const isAdmin = auth.user?.role === 'admin' || auth.user?.isAdmin === true;
    
    if (!isAdmin) {
      // Not an admin - redirect to home
      navigate("/home");
      setChecking(false);
      return;
    }

    // User is admin, allow access
    setChecking(false);
  }, [auth.authenticated, auth.user, auth.authenticating, navigate]);

  const handleToggle = (open) => {
    setMobileOpen(open);
  };

  if (checking) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "100vh" }}>
        <CircularProgress />
      </Box>
    );
  }

  // Double check - if somehow still not admin, don't render
  const isAdmin = auth.user?.role === 'admin' || auth.user?.isAdmin === true;
  if (!isAdmin) {
    return null;
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "var(--page-bg)" }}>
      <AdminSidebar open={mobileOpen} onToggle={handleToggle} />
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: { xs: 2, md: 3 },
          pl: { xs: 2, md: `calc(${drawerWidth}px + 24px)` },
          pt: { xs: 10, md: 11 },
          minHeight: "100vh",
        }}
      >
        {children}
      </Box>
    </Box>
  );
}

export default AdminLayout;
