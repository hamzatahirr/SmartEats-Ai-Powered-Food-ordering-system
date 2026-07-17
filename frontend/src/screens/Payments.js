import { Alert, Button, Container, Stack, Box, Typography, TextField, Snackbar } from "@mui/material";
import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAction } from "../state/actions/index.action";
import { useSelector } from "react-redux";
import { store } from "../state/store.state";

function Payments() {
  const navigate = useNavigate();
  const { placeOrder, validatePromoCode, clearCart } = useAction();
  const { auth } = store.getState();
  const cartList = useSelector((state) => state.cart?.cartList);
  
  const [promoCode, setPromoCode] = useState("");
  const [promoResult, setPromoResult] = useState(null);
  const [paymentMethod, setPaymentMethod] = useState("COD");
  const [snackbar, setSnackbar] = useState({ open: false, message: "", severity: "success" });

  const calculateTotal = () => {
    if (!cartList || cartList.length === 0) return 0;
    return cartList.reduce((sum, item) => {
      const price = item.menu_item?.price || item.product?.price || 0;
      return sum + (price * (item.quantity || item.qty || 1));
    }, 0);
  };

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

  const handlePlaceOrder = async () => {
    if (!auth.authenticated) {
      navigate("/signin");
      return;
    }

    if (!cartList || cartList.length === 0) {
      navigate("/cart");
      return;
    }

    try {
      const orderData = {
        items: cartList.map(item => ({
          menu_item_id: item.menu_item?.id || item.product?.id,
          quantity: item.quantity || item.qty || 1,
          special_instructions: item.special_instructions
        })),
        promo_code: promoResult?.is_valid ? promoCode : undefined,
        delivery_address: auth.user?.defaultAddress || "",
        delivery_city: auth.user?.city || "",
        payment_method: paymentMethod
      };

      await placeOrder(orderData);
      await clearCart();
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

  const total = calculateTotal();
  const finalTotal = promoResult?.is_valid ? total * (1 - promoResult.discount_rate) : total;

  return (
    <>
      <Snackbar open={snackbar.open} autoHideDuration={3000} onClose={handleCloseSnackbar}>
        <Alert severity={snackbar.severity} sx={{ width: "100%" }}>
          {snackbar.message}
        </Alert>
      </Snackbar>

      <Container sx={{ paddingTop: "10vh", minHeight: "100vh", width: "40vw" }}>
        <Typography variant="h5" sx={{ mb: 3, color: "#d23f57" }}>
          Checkout
        </Typography>

        <Box sx={{ background: "#ffffff", boxShadow: "0 0 10px #3333", padding: "1.5rem 2rem", borderRadius: "10px", mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>Order Summary</Typography>
          {cartList && cartList.map((item, index) => (
            <Stack key={index} direction="row" justifyContent="space-between" sx={{ mb: 1 }}>
              <Typography>{item.menu_item?.name || item.product?.name} x {item.quantity || item.qty}</Typography>
              <Typography>₹{((item.menu_item?.price || item.product?.price || 0) * (item.quantity || item.qty || 1)).toFixed(2)}</Typography>
            </Stack>
          ))}
        </Box>

        <Box sx={{ background: "#ffffff", boxShadow: "0 0 10px #3333", padding: "1.5rem 2rem", borderRadius: "10px", mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>Promo Code</Typography>
          <Stack direction="row" spacing={2}>
            <TextField
              size="small"
              fullWidth
              placeholder="Enter promo code"
              value={promoCode}
              onChange={(e) => setPromoCode(e.target.value)}
            />
            <Button variant="outlined" onClick={handleApplyPromo}>
              Apply
            </Button>
          </Stack>
          {promoResult?.is_valid && (
            <Alert severity="success" sx={{ mt: 2 }}>
              {promoResult.message} - {(promoResult.discount_rate * 100).toFixed(0)}% off
            </Alert>
          )}
        </Box>

        <Box sx={{ background: "#ffffff", boxShadow: "0 0 10px #3333", padding: "1.5rem 2rem", borderRadius: "10px", mb: 3 }}>
          <Typography variant="h6" sx={{ mb: 2 }}>Payment Method</Typography>
          <Stack spacing={2}>
            <Button
              variant={paymentMethod === "COD" ? "contained" : "outlined"}
              onClick={() => setPaymentMethod("COD")}
              sx={{ textTransform: "none", background: paymentMethod === "COD" ? "#d23f57" : "transparent", color: paymentMethod === "COD" ? "white" : "#d23f57" }}
            >
              Cash on Delivery
            </Button>
            <Button
              variant={paymentMethod === "CARD" ? "contained" : "outlined"}
              onClick={() => setPaymentMethod("CARD")}
              sx={{ textTransform: "none", background: paymentMethod === "CARD" ? "#d23f57" : "transparent", color: paymentMethod === "CARD" ? "white" : "#d23f57" }}
            >
              Card Payment (Coming Soon)
            </Button>
          </Stack>
        </Box>

        <Box sx={{ background: "#f5f5f5", padding: "1.5rem 2rem", borderRadius: "10px" }}>
          <Stack direction="row" justifyContent="space-between" sx={{ mb: 1 }}>
            <Typography>Subtotal:</Typography>
            <Typography>₹{total.toFixed(2)}</Typography>
          </Stack>
          {promoResult?.is_valid && (
            <Stack direction="row" justifyContent="space-between" sx={{ mb: 1 }}>
              <Typography>Discount:</Typography>
              <Typography color="success">-₹{(total * promoResult.discount_rate).toFixed(2)}</Typography>
            </Stack>
          )}
          <Stack direction="row" justifyContent="space-between" sx={{ pt: 2, borderTop: "1px solid #ddd" }}>
            <Typography variant="h6">Total:</Typography>
            <Typography variant="h6" sx={{ color: "#d23f57" }}>₹{finalTotal.toFixed(2)}</Typography>
          </Stack>
        </Box>

        <Button
          variant="contained"
          fullWidth
          sx={{ mt: 3, textTransform: "none", background: "#d23f57", padding: "0.7rem 2rem" }}
          onClick={handlePlaceOrder}
        >
          Place Order
        </Button>
      </Container>
    </>
  );
}

export default Payments;
