import { Button, Container, Stack, Box, Typography, TextField, Alert, Snackbar } from "@mui/material";
import React, { useState, useEffect } from "react";
import CartItem from "../components/CartItem";
import emptyCart from "../assets/empty-cart.svg";
import { useSelector } from "react-redux";
import Copyright from "../components/Copyright";
import { useAction } from "../state/actions/index.action";
import EmptyContainer from "../components/EmptyContainer";
import { useContextSelector } from "../context/context";
import { useNavigate } from "react-router-dom";
import { store } from "../state/store.state";

function Cart() {
  const { getCartItems, placeOrder, validatePromoCode, getOrders } = useAction();
  const { auth } = store.getState();
  const cartList = useSelector((state) => state.cart?.cartList);
  const cartItems = useSelector((state) => state.cart?.cartItems);
  const { localCart, setLocalCart } = useContextSelector();
  const navigate = useNavigate();
  
  const [promoCode, setPromoCode] = useState("");
  const [promoResult, setPromoResult] = useState(null);
  const [snackbar, setSnackbar] = useState({ open: false, message: "", severity: "success" });

  useEffect(() => {
    window.scrollTo(0, 0);
    if (auth.authenticated) {
      getCartItems();
    }
  }, [auth.authenticated]);

  useEffect(() => {
    setLocalCart(cartItems);
  }, [cartItems, localCart]);

  const handleApplyPromo = async () => {
    if (!promoCode.trim()) return;
    const result = await validatePromoCode(promoCode);
    setPromoResult(result);
    setSnackbar({ 
      open: true, 
      message: result.message || (result.is_valid ? "Promo code applied!" : "Invalid promo code"), 
      severity: result.is_valid ? "success" : "error" 
    });
  };

  const calculateTotal = () => {
    if (!cartList || cartList.length === 0) return 0;
    return cartList.reduce((sum, item) => {
      const menuItem = item.product || item.menu_item;
      const price = menuItem?.price || 0;
      return sum + (price * (item.quantity || item.qty || 1));
    }, 0);
  };

  const handleCheckout = async () => {
    if (!auth.authenticated) {
      navigate("/signin");
      return;
    }

    if (!cartList || cartList.length === 0) {
      setSnackbar({ open: true, message: "Your cart is empty", severity: "error" });
      return;
    }

    try {
      const orderData = {
        items: cartList.map(item => {
          const menuItem = item.product || item.menu_item;
          return {
            menu_item_id: menuItem?.id,
            quantity: item.quantity || item.qty || 1,
            special_instructions: item.special_instructions
          };
        }),
        promo_code: promoResult?.is_valid ? promoCode : undefined,
        delivery_address: auth.user?.defaultAddress || "",
        delivery_city: auth.user?.city || "",
        payment_method: "COD"
      };

      await placeOrder(orderData);
      await getOrders();
      setSnackbar({ open: true, message: "Order placed successfully!", severity: "success" });
      setTimeout(() => navigate("/orders"), 1500);
    } catch (error) {
      setSnackbar({ open: true, message: "Failed to place order", severity: "error" });
    }
  };

  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  if (!auth.authenticated) {
    navigate("/signin");
    return null;
  }

  return (
    <>
      <Snackbar open={snackbar.open} autoHideDuration={3000} onClose={handleCloseSnackbar}>
        <Alert severity={snackbar.severity} sx={{ width: "100%" }}>
          {snackbar.message}
        </Alert>
      </Snackbar>

      <Container sx={{ paddingTop: "10vh", width: "42vw" }}>
        <Typography variant="h5" sx={{ mb: 3, color: "#d23f57" }}>
          My Cart
        </Typography>
        <Stack sx={{ width: "90%", margin: "0 auto" }}>
          {cartList && cartList.length > 0 ? (
            cartList.map((item, index) => (
              <CartItem product={item} key={index} />
            ))
          ) : (
            <EmptyContainer
              img={emptyCart}
              typographies={{
                message: "Your cart is empty.",
                buttonText: "Go shopping.",
              }}
            />
          )}
        </Stack>

        {cartList && cartList.length > 0 && (
          <Box sx={{ mt: 3, p: 2, background: "#f5f5f5", borderRadius: 2 }}>
            <Stack direction="row" spacing={2} sx={{ mb: 2 }}>
              <TextField
                size="small"
                placeholder="Enter promo code"
                value={promoCode}
                onChange={(e) => setPromoCode(e.target.value)}
                sx={{ flex: 1 }}
              />
              <Button variant="outlined" onClick={handleApplyPromo}>
                Apply
              </Button>
            </Stack>
            {promoResult?.is_valid && (
              <Alert severity="success" sx={{ mb: 2 }}>
                {promoResult.message} - Discount: {(promoResult.discount_rate * 100).toFixed(0)}%
              </Alert>
            )}
            <Stack direction="row" justifyContent="space-between" sx={{ mb: 2 }}>
              <Typography>Subtotal:</Typography>
              <Typography>₹{calculateTotal()}</Typography>
            </Stack>
            {promoResult?.is_valid && (
              <Stack direction="row" justifyContent="space-between" sx={{ mb: 2 }}>
                <Typography>Discount:</Typography>
                <Typography color="success">
                  -₹{(calculateTotal() * promoResult.discount_rate).toFixed(2)}
                </Typography>
              </Stack>
            )}
            <Stack direction="row" justifyContent="space-between" sx={{ mb: 2, pt: 2, borderTop: "1px solid #ddd" }}>
              <Typography variant="h6">Total:</Typography>
              <Typography variant="h6" color="#d23f57">
                ₹{promoResult?.is_valid 
                  ? (calculateTotal() * (1 - promoResult.discount_rate)).toFixed(2)
                  : calculateTotal().toFixed(2)}
              </Typography>
            </Stack>
          </Box>
        )}

        {cartList && cartList.length > 0 && (
          <Button
            variant="contained"
            fullWidth
            sx={{
              mt: 3,
              textTransform: "none",
              background: "#d23f57",
              padding: "0.7rem 2rem",
            }}
            onClick={handleCheckout}
          >
            Place Order
          </Button>
        )}
      </Container>

      <Copyright />
    </>
  );
}

export default Cart;
