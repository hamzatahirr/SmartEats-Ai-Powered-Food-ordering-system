import * as React from "react";
import AppBar from "@mui/material/AppBar";
import Box from "@mui/material/Box";
import Toolbar from "@mui/material/Toolbar";
import IconButton from "@mui/material/IconButton";
import Typography from "@mui/material/Typography";
import Badge from "@mui/material/Badge";
import MenuIcon from "@mui/icons-material/Menu";
import AccountCircle from "@mui/icons-material/AccountCircle";
import ShoppingCartIcon from "@mui/icons-material/ShoppingCart";
import { useSelector } from "react-redux";
import { Home, LoginRounded, LogoutRounded, ShoppingBag } from "@mui/icons-material";
import { useAction } from "../state/actions/index.action";
import { Link, useNavigate } from "react-router-dom";
import { useContextSelector } from "../context/context";
import { Tooltip } from "@mui/material";

export default function NavBar({ toggleDrawer, drawerState }) {
  const auth = useSelector((state) => state?.auth);
  const { getCartItems, signout } = useAction();
  const navigate = useNavigate();
  const { cartLength, setCartLength } = useContextSelector();
  const cart = useSelector((state) => state.cart?.cartItems);

  React.useEffect(() => {
    if (auth.authenticated) {
      getCartItems();
    }
  }, []);

  React.useEffect(() => {
    setCartLength(() => Object.keys(cart).length);
  }, [cart, auth]);

  return (
    <Box sx={{ flexGrow: 1 }} className="navbar">
      <AppBar
        position="fixed"
        sx={{ 
          backgroundColor: "#0D1B2A",
          px: { xs: 1, sm: 2, md: 4 }
        }}
      >
        <Toolbar sx={{ minHeight: { xs: 56, sm: 64 } }}>
          <IconButton
            size="large"
            edge="start"
            color="inherit"
            aria-label="open menu"
            onClick={toggleDrawer("left", !drawerState.left)}
          >
            <MenuIcon />
          </IconButton>
          
          <Link to="/" style={{ textDecoration: "none", color: "#ffffff" }}>
            <Typography
              variant="h6"
              noWrap
              component="div"
              className="navbar__brand"
              sx={{
                display: "flex",
                alignItems: "center",
                fontWeight: 700,
                fontSize: { xs: "1.1rem", sm: "1.3rem", md: "1.5rem" },
                ml: { xs: 1, sm: 2 }
              }}
            >
              SmartEats
            </Typography>
          </Link>

          <Box sx={{ flexGrow: 1 }} />

          <Box sx={{ display: { xs: "none", sm: "flex" }, gap: 0.5 }}>
            <Tooltip title="Home" placement="bottom">
              <IconButton
                size="large"
                color="inherit"
                onClick={() => navigate("/")}
              >
                <Home />
              </IconButton>
            </Tooltip>
            <Tooltip title="Cart" placement="bottom">
              <IconButton
                size="large"
                color="inherit"
                onClick={() => navigate("/cart")}
              >
                <Badge badgeContent={cartLength} color="primary">
                  <ShoppingCartIcon />
                </Badge>
              </IconButton>
            </Tooltip>
            <Tooltip title="Orders" placement="bottom">
              <IconButton
                size="large"
                color="inherit"
                onClick={() => navigate("/orders")}
              >
                <ShoppingBag />
              </IconButton>
            </Tooltip>

            {auth.authenticated ? (
              <>
                <Tooltip title="Profile" placement="bottom">
                  <IconButton
                    size="large"
                    edge="end"
                    color="inherit"
                    onClick={() => navigate("/profile")}
                  >
                    <AccountCircle />
                  </IconButton>
                </Tooltip>
                <Tooltip title="Logout" placement="bottom">
                  <IconButton
                    size="large"
                    edge="end"
                    color="inherit"
                    onClick={signout}
                  >
                    <LogoutRounded />
                  </IconButton>
                </Tooltip>
              </>
            ) : (
              <Tooltip title="Login" placement="bottom">
                <IconButton
                  size="large"
                  edge="end"
                  color="inherit"
                  onClick={() => navigate("/signin")}
                >
                  <LoginRounded />
                </IconButton>
              </Tooltip>
            )}
          </Box>

          {/* Mobile icons - show only on xs */}
          <Box sx={{ display: { xs: "flex", sm: "none" }, gap: 0.5 }}>
            <Tooltip title="Cart" placement="bottom">
              <IconButton
                size="small"
                color="inherit"
                onClick={() => navigate("/cart")}
              >
                <Badge badgeContent={cartLength} color="primary">
                  <ShoppingCartIcon fontSize="small" />
                </Badge>
              </IconButton>
            </Tooltip>
            <Tooltip title="Orders" placement="bottom">
              <IconButton
                size="small"
                color="inherit"
                onClick={() => navigate("/orders")}
              >
                <ShoppingBag fontSize="small" />
              </IconButton>
            </Tooltip>
            {auth.authenticated ? (
              <Tooltip title="Profile" placement="bottom">
                <IconButton
                  size="small"
                  color="inherit"
                  onClick={() => navigate("/profile")}
                >
                  <AccountCircle fontSize="small" />
                </IconButton>
              </Tooltip>
            ) : (
              <Tooltip title="Login" placement="bottom">
                <IconButton
                  size="small"
                  color="inherit"
                  onClick={() => navigate("/signin")}
                >
                  <LoginRounded fontSize="small" />
                </IconButton>
              </Tooltip>
            )}
          </Box>
        </Toolbar>
      </AppBar>
    </Box>
  );
}
