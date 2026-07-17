import React from "react";
import { Alert, Box, IconButton, Snackbar, Typography } from "@mui/material";
import { AddShoppingCartTwoTone } from "@mui/icons-material";
import Tooltip from "@mui/material/Tooltip";
import Grid from "@mui/material/Grid";
import { useAction } from "../state/actions/index.action";
import { store } from "../state/store.state";
import { useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { useContextSelector } from "../context/context";

function Card({ product }) {
  const { auth } = store.getState();
  const navigate = useNavigate();
  const [message, setMessage] = React.useState("");
  const [open, setOpen] = React.useState(false);
  const [severity, setSeverity] = React.useState("error");
  const { addToCart, getCartItems } = useAction();
  const cart = useSelector((state) => state.cart?.cartItems);
  const { cartLength, setCartLength } = useContextSelector();

  const itemId = product.id || product._id;
  const itemName = product.name || "Unknown";
  const itemDesc = product.description || product.desc || "";
  const itemPrice = product.price || 0;
  const itemImage = product.image_url || product.image || null;

  const addToCartHandler = () => {
    if (!auth.authenticated) {
      navigate("/signin");
      return;
    }

    const cartItem = cart?.[itemId];
    if (cartItem) {
      setMessage("Already in cart");
      setSeverity("error");
      setOpen(true);
      setTimeout(() => setOpen(false), 1000);
      return;
    }

    setMessage("Added to cart");
    setSeverity("success");
    setOpen(true);

    addToCart(product);
    setCartLength(cartLength + 1);

    setTimeout(() => setOpen(false), 1000);
  };

  React.useEffect(() => {
    if (auth.authenticated) {
      getCartItems();
    }
  }, []);

  return (
    <>
      <Snackbar
        anchorOrigin={{ vertical: "top", horizontal: "center" }}
        open={open}
        autoHideDuration={2000}
      >
        <Alert severity={severity} sx={{ width: "100%" }}>
          {message}
        </Alert>
      </Snackbar>
      <Grid item xs={12} sm={6} md={4} lg={3}>
        <Box
          onClick={() => navigate(`/food/${itemId}`)}
          sx={{
            width: "320px",
            height: "320px",
            display: "flex",
            flexDirection: "column",
            boxShadow: "0 0 10px #eee",
            borderRadius: "10px",
            overflow: "hidden",
            position: "relative",
            transition: "transform 0.2s",
            cursor: "pointer",
            "&:hover": {
              transform: "translateY(-4px)",
              boxShadow: "0 4px 20px rgba(0,0,0,0.1)"
            }
          }}
        >
          <Box
            sx={{
              height: "140px",
              flexShrink: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              background: "#f8f8f8",
              overflow: "hidden"
            }}
          >
            {itemImage ? (
              <img
                src={itemImage}
                alt={itemName}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                }}
              />
            ) : (
              <Typography variant="h3" sx={{ color: "#ddd" }}>🍽️</Typography>
            )}
          </Box>

          <Box
            sx={{
              flex: "0 0 auto",
              height: "120px",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              p: 1.5,
              minWidth: 0,
            }}
          >
            <Box sx={{ overflow: "hidden", minWidth: 0 }}>
              <Typography
                sx={{
                  color: "#d23f57",
                  fontWeight: "bold",
                  fontSize: "0.9rem",
                  display: "-webkit-box",
                  WebkitLineClamp: 1,
                  WebkitBoxOrient: "vertical",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                }}
              >
                {itemName}
              </Typography>
              <Typography
                sx={{
                  color: "gray",
                  fontSize: "0.75rem",
                  display: "-webkit-box",
                  WebkitLineClamp: 2,
                  WebkitBoxOrient: "vertical",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                  mt: 0.5,
                  lineHeight: 1.3,
                }}
              >
                {itemDesc}
              </Typography>
            </Box>

            <Box
              sx={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                mt: "auto"
              }}
            >
              <Typography
                sx={{
                  color: "#d23f57",
                  fontWeight: "bold",
                  fontSize: "1rem",
                }}
              >
                ₹{itemPrice}
              </Typography>
              <Tooltip title="Add to cart" placement="bottom">
                <IconButton
                  onClick={addToCartHandler}
                  sx={{
                    bgcolor: "#d23f57",
                    color: "white",
                    width: 32,
                    height: 32,
                    "&:hover": { bgcolor: "#c7304a" }
                  }}
                >
                  <AddShoppingCartTwoTone fontSize="small" />
                </IconButton>
              </Tooltip>
            </Box>
          </Box>
        </Box>
      </Grid>
    </>
  );
}

export default Card;
