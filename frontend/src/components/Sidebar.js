import * as React from "react";
import Box from "@mui/material/Box";
import Drawer from "@mui/material/Drawer";
import List from "@mui/material/List";
import ListItem from "@mui/material/ListItem";
import ListItemIcon from "@mui/material/ListItemIcon";
import ListItemText from "@mui/material/ListItemText";
import { useNavigate } from "react-router-dom";
import { useSelector } from "react-redux";
import { 
  Home, ShoppingCart, LocalShipping, Person, 
  Logout, RestaurantMenu 
} from "@mui/icons-material";
import Copyright from "./Copyright";

function Sidebar({ toggleDrawer, drawerState }) {
  const navigate = useNavigate();
  const auth = useSelector((state) => state.auth);

  const handleNavigate = (path) => {
    navigate(path);
    toggleDrawer("left", false)();
  };

  const menuItems = [
    { name: "Home", icon: <Home />, path: "/home" },
    { name: "Browse Menu", icon: <RestaurantMenu />, path: "/home" },
    { name: "My Cart", icon: <ShoppingCart />, path: "/cart" },
    { name: "My Orders", icon: <LocalShipping />, path: "/orders" },
    { name: "My Profile", icon: <Person />, path: "/profile" },
  ];

  const list = (anchor) => (
    <Box
      sx={{
        width: anchor === "top" || anchor === "bottom" ? "auto" : 280,
        height: "100%",
        display: "flex",
        flexDirection: "column",
        bgcolor: "#0D1B2A",
      }}
      role="presentation"
    >
      {/* Header */}
      <Box sx={{ p: 3, borderBottom: "1px solid rgba(255,255,255,0.1)" }}>
        <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
          <Box
            sx={{
              width: 50,
              height: 50,
              borderRadius: "50%",
              bgcolor: "#1A73E8",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Person sx={{ color: "white", fontSize: 28 }} />
          </Box>
          <Box>
            <Box sx={{ color: "white", fontWeight: 600, fontSize: "1rem" }}>
              {auth.user?.firstName} {auth.user?.lastName}
            </Box>
            <Box sx={{ color: "rgba(255,255,255,0.6)", fontSize: "0.8rem" }}>
              {auth.user?.email}
            </Box>
          </Box>
        </Box>
      </Box>

      {/* Menu Items */}
      <List sx={{ flex: 1, py: 2 }}>
        {menuItems.map((item) => (
          <ListItem
            button
            key={item.name}
            onClick={() => handleNavigate(item.path)}
            sx={{
              mx: 1,
              borderRadius: 2,
              mb: 0.5,
              "&:hover": {
                bgcolor: "rgba(255,255,255,0.1)",
              },
            }}
          >
            <ListItemIcon sx={{ color: "rgba(255,255,255,0.7)", minWidth: 40 }}>
              {item.icon}
            </ListItemIcon>
            <ListItemText 
              primary={item.name} 
              sx={{ 
                "& .MuiListItemText-primary": { 
                  color: "white",
                  fontWeight: 500,
                } 
              }} 
            />
          </ListItem>
        ))}
      </List>

      {/* Logout */}
      {auth.authenticated && (
        <Box sx={{ p: 2, borderTop: "1px solid rgba(255,255,255,0.1)" }}>
          <ListItem
            button
            onClick={() => {
              // Handle logout
              handleNavigate("/signin");
            }}
            sx={{
              borderRadius: 2,
              "&:hover": {
                bgcolor: "rgba(234, 67, 53, 0.2)",
              },
            }}
          >
            <ListItemIcon sx={{ color: "#EA4335", minWidth: 40 }}>
              <Logout />
            </ListItemIcon>
            <ListItemText 
              primary="Logout" 
              sx={{ 
                "& .MuiListItemText-primary": { 
                  color: "#EA4335",
                  fontWeight: 500,
                } 
              }} 
            />
          </ListItem>
        </Box>
      )}

      {/* Copyright */}
      <Box sx={{ p: 2, textAlign: "center" }}>
        <Copyright style={{ color: "rgba(255,255,255,0.4)", fontSize: "0.75rem" }} />
      </Box>
    </Box>
  );

  return (
    <Drawer
      anchor="left"
      open={drawerState.left}
      onClose={toggleDrawer("left", false)}
      sx={{
        "& .MuiDrawer-paper": {
          bgcolor: "#0D1B2A",
          width: 280,
        },
      }}
    >
      {list("left")}
    </Drawer>
  );
}

export default Sidebar;
