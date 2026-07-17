import React from "react";
import { Box, Button, IconButton, Stack, Typography } from "@mui/material";
import {
  AddCircle,
  RemoveCircle,
  CloseRounded as CloseIcon,
} from "@mui/icons-material";
import { useAction } from "../state/actions/index.action";
import { useNavigate } from "react-router-dom";

function CartItem({ product }) {
  const navigate = useNavigate();
  const { removeCartItem, updateCartItemQuantity, addToCart } = useAction();
  
  const menuItem = product.product || product.menu_item || product;
  const itemId = product.id || product._id || product.cartItemId || menuItem?.id;
  const name = menuItem?.name || "Unknown";
  const desc = menuItem?.desc || menuItem?.description || "";
  const image = menuItem?.image || menuItem?.image_url || menuItem?.imageUrl;
  const price = menuItem?.price || 0;
  const quantity = product.quantity || product.qty || 1;

  const [qty, setQty] = React.useState(quantity);

  React.useEffect(() => {
    setQty(quantity);
  }, [quantity]);

  const handleQuantityChange = (newQty) => {
    if (newQty < 1) {
      removeCartItem(product.cartItemId || product.id);
    } else {
      setQty(newQty);
      updateCartItemQuantity(product.cartItemId || product.id, newQty);
    }
  };

  const removeFromCartHandler = () => {
    removeCartItem(product.cartItemId || product.id);
  };

  return (
    <Box
      sx={{
        width: "100%",
        height: "150px",
        boxShadow: "0 0 10px #3333",
        borderRadius: "10px",
        display: "flex",
        alignItems: "center",
        overflow: "hidden",
        marginBottom: "30px",
      }}
    >
      <Stack
        sx={{
          height: "100%",
          background: "#d23f57 ",
          flex: 0.3,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <img src={image} alt={name} width="100px" height="100px" style={{ objectFit: "cover" }} />
      </Stack>
      <Stack
        sx={{
          height: "100%",
          flex: 1,
          display: "flex",
          justifyContent: "space-evenly",
          flexDirection: "column",
          padding: "10px 2rem",
          position: "relative",
        }}
      >
        <IconButton
          aria-label="close"
          onClick={removeFromCartHandler}
          sx={{
            position: "absolute",
            right: 8,
            top: 12,
            color: (theme) => theme.palette.grey[500],
          }}
        >
          <CloseIcon />
        </IconButton>

        <Typography sx={{ color: "#d23f57", fontSize: "1.1rem" }}>
          {name}
        </Typography>
        <Typography sx={{ fontSize: "0.8rem", color: "gray" }} noWrap>
          {desc}
        </Typography>
        <Stack direction="row" spacing={3}>
          <Typography sx={{ display: "flex", alignItems: "center", minWidth: "80px" }}>
            ₹ {price * qty}
          </Typography>

          <Stack direction="row" spacing={2}>
            <IconButton
              onClick={() => handleQuantityChange(qty - 1)}
            >
              <RemoveCircle />
            </IconButton>
            <Typography sx={{ display: "flex", alignItems: "center", minWidth: "30px", justifyContent: "center" }}>
              {qty}
            </Typography>
            <IconButton
              onClick={() => handleQuantityChange(qty + 1)}
            >
              <AddCircle />
            </IconButton>
          </Stack>
        </Stack>
      </Stack>
    </Box>
  );
}

export default CartItem;
