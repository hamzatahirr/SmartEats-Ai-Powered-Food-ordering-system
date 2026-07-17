import React from "react";
import { Box, Drawer, List, ListItem, ListItemIcon, ListItemText, IconButton, Avatar, useMediaQuery, useTheme } from "@mui/material";
import { useNavigate, useLocation } from "react-router-dom";
import { useSelector } from "react-redux";
import {
  Dashboard, People, ShoppingCart, RateReview, Analytics,
  ThumbUp, History, Menu, X, Restaurant, AddCircle
} from "@mui/icons-material";
import { store } from "../state/store.state";

const drawerWidth = 260;

const menuItems = [
  { name: "Dashboard", icon: <Dashboard />, path: "/admin" },
  { name: "Menu Items", icon: <Restaurant />, path: "/admin/menu" },
  { name: "Orders", icon: <ShoppingCart />, path: "/admin/orders" },
  { name: "Users", icon: <People />, path: "/admin/users" },
  { name: "Reviews", icon: <RateReview />, path: "/admin/reviews" },
  { name: "Menu Analytics", icon: <Analytics />, path: "/admin/menu-analytics" },
  { name: "Recommendations", icon: <ThumbUp />, path: "/admin/recommendations" },
  { name: "Activity Logs", icon: <History />, path: "/admin/logs" },
];

function AdminSidebar({ open, onToggle }) {
  const navigate = useNavigate();
  const location = useLocation();
  const auth = useSelector((state) => state.auth);
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down("md"));

  const handleNavigate = (path) => {
    navigate(path);
    if (isMobile) onToggle(false);
  };

  const isActive = (path) => {
    if (path === "/admin") {
      return location.pathname === "/admin";
    }
    return location.pathname === path;
  };

  const drawerContent = (
    <Box
      sx={{
        width: drawerWidth,
        height: "100%",
        display: "flex",
        flexDirection: "column",
        bgcolor: "var(--dark-bg)",
      }}
    >
      {/* Header */}
      <Box sx={{ p: 2.5, borderBottom: "1px solid rgba(255,255,255,0.1)" }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
          <Box
            sx={{
              width: 40,
              height: 40,
              borderRadius: "12px",
              bgcolor: "var(--primary)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Dashboard sx={{ color: "white", fontSize: 22 }} />
          </Box>
          <Box>
            <Box sx={{ color: "white", fontWeight: 700, fontSize: "1.1rem", fontFamily: "var(--font-heading)" }}>
              SmartEats
            </Box>
            <Box sx={{ color: "rgba(255,255,255,0.5)", fontSize: "0.7rem" }}>
              Admin Portal
            </Box>
          </Box>
        </Box>
      </Box>

      {/* Menu Items */}
      <List sx={{ flex: 1, py: 2, px: 1 }}>
        {menuItems.map((item) => (
          <ListItem
            button
            key={item.name}
            onClick={() => handleNavigate(item.path)}
            sx={{
              borderRadius: 2,
              mb: 0.5,
              bgcolor: isActive(item.path) ? "rgba(26, 115, 232, 0.15)" : "transparent",
              borderLeft: isActive(item.path) ? "3px solid var(--primary)" : "3px solid transparent",
              "&:hover": {
                bgcolor: isActive(item.path) ? "rgba(26, 115, 232, 0.2)" : "rgba(255,255,255,0.08)",
              },
            }}
          >
            <ListItemIcon sx={{ color: isActive(item.path) ? "var(--primary)" : "rgba(255,255,255,0.6)", minWidth: 40 }}>
              {item.icon}
            </ListItemIcon>
            <ListItemText
              primary={item.name}
              sx={{
                "& .MuiListItemText-primary": {
                  color: isActive(item.path) ? "white" : "rgba(255,255,255,0.8)",
                  fontWeight: isActive(item.path) ? 600 : 500,
                  fontSize: "0.9rem",
                },
              }}
            />
          </ListItem>
        ))}
      </List>

      {/* User Section */}
      <Box sx={{ p: 2, borderTop: "1px solid rgba(255,255,255,0.1)" }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
          <Avatar
            sx={{ width: 36, height: 36, bgcolor: "var(--accent)", fontSize: "0.9rem" }}
          >
            {auth.user?.firstName?.[0] || "A"}
          </Avatar>
          <Box sx={{ flex: 1 }}>
            <Box sx={{ color: "white", fontWeight: 500, fontSize: "0.85rem" }}>
              {auth.user?.firstName} {auth.user?.lastName}
            </Box>
            <Box sx={{ color: "rgba(255,255,255,0.5)", fontSize: "0.7rem" }}>
              Administrator
            </Box>
          </Box>
        </Box>
      </Box>
    </Box>
  );

  return (
    <>
      {/* Mobile toggle button */}
      {isMobile && !open && (
        <IconButton
          onClick={() => onToggle(true)}
          sx={{
            position: "fixed",
            top: 10,
            left: 10,
            zIndex: 1200,
            bgcolor: "var(--dark-bg)",
            color: "white",
            "&:hover": { bgcolor: "var(--primary)" },
          }}
        >
          <Menu />
        </IconButton>
      )}

      <Drawer
        variant={isMobile ? "temporary" : "permanent"}
        open={isMobile ? open : true}
        onClose={() => onToggle(false)}
        sx={{
          width: isMobile ? drawerWidth : drawerWidth,
          flexShrink: 0,
          display: { xs: isMobile ? "block" : "block", md: "block" },
          "& .MuiDrawer-paper": {
            width: drawerWidth,
            bgcolor: "var(--dark-bg)",
            borderRight: "none",
            position: isMobile ? "fixed" : "fixed",
            left: 0,
            top: 0,
            height: "100vh",
          },
        }}
      >
        {drawerContent}
      </Drawer>
    </>
  );
}

export default AdminSidebar;
export { drawerWidth };
