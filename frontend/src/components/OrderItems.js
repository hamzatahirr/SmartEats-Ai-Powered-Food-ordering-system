import React from "react";
import { Box, Button, Stack, Typography, Chip, Dialog, DialogTitle, DialogContent, DialogActions, Divider } from "@mui/material";
import { useAction } from "../state/actions/index.action";

const statusColors = {
  pending: "warning",
  confirmed: "info",
  preparing: "primary",
  ready: "success",
  delivered: "success",
  cancelled: "error",
};

function OrderItem({ order }) {
  const { cancelOrder } = useAction();
  const [isDisabled, setIsDisabled] = React.useState(false);
  const [openCancelDialog, setOpenCancelDialog] = React.useState(false);
  const [openDetailsDialog, setOpenDetailsDialog] = React.useState(false);

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getStatusLabel = (status) => {
    return status?.charAt(0).toUpperCase() + status?.slice(1) || "Unknown";
  };

  React.useEffect(() => {
    if (order.status !== "pending" && order.status !== "confirmed") {
      setIsDisabled(true);
    }
  }, [order.status]);

  const handleCancel = async () => {
    setOpenCancelDialog(false);
    try {
      await cancelOrder(order.id);
    } catch (error) {
      console.error("Failed to cancel order:", error);
    }
  };

  const handleOpenCancelDialog = () => {
    setOpenCancelDialog(true);
  };

  const handleCloseCancelDialog = () => {
    setOpenCancelDialog(false);
  };

  const totalAmount = order.total_amount || (order.items?.reduce((sum, item) => {
    return sum + (item.unit_price || item.menu_item?.price || 0) * item.quantity;
  }, 0) || 0);

  return (
    <Box
      sx={{
        width: "100%",
        boxShadow: "0 0 10px #3333",
        borderRadius: "10px",
        overflow: "hidden",
        marginBottom: "30px",
      }}
    >
      <Box
        sx={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "10px 20px",
          background: "#f5f5f5",
        }}
      >
        <Typography sx={{ color: "#333", fontSize: "0.9rem", fontWeight: 600 }}>
          Order #{order.id}
        </Typography>
        <Chip
          label={getStatusLabel(order.status)}
          color={statusColors[order.status] || "default"}
          size="small"
        />
      </Box>

      <Box sx={{ padding: "15px 20px" }}>
        {order.items?.map((item, index) => {
          const itemName = item.item_name || item.menu_item?.name || "Unknown Item";
          const itemPrice = item.unit_price || item.menu_item?.price || 0;
          const itemQty = item.quantity;

          return (
            <Stack key={index} direction="row" spacing={2} sx={{ mb: 1 }}>
              <Typography sx={{ color: "#d23f57", minWidth: "30px" }}>
                {itemQty}x
              </Typography>
              <Typography sx={{ flex: 1 }}>
                {itemName}
              </Typography>
              <Typography>
                ₹{itemPrice * itemQty}
              </Typography>
            </Stack>
          );
        })}

        <Stack
          direction="row"
          justifyContent="space-between"
          sx={{ mt: 2, pt: 2, borderTop: "1px solid #eee" }}
        >
          <Typography sx={{ fontWeight: 600, fontSize: "1.1rem" }}>
            Total: ₹{totalAmount}
          </Typography>
        </Stack>

        <Typography sx={{ color: "#666", fontSize: "0.8rem", mt: 1 }}>
          Ordered on {formatDate(order.orderedAt)}
        </Typography>

        <Stack direction="row" spacing={2} sx={{ mt: 2 }}>
          <Button
            variant="contained"
            color="info"
            sx={{ textTransform: "none", flex: 1 }}
            onClick={() => setOpenDetailsDialog(true)}
          >
            View Details
          </Button>
          <Button
            variant="contained"
            sx={{
              textTransform: "none",
              background: "#d23f57",
              flex: 1,
            }}
            onClick={handleOpenCancelDialog}
            disabled={isDisabled || order.status === "cancelled"}
          >
            {order.status === "cancelled" ? "Cancelled" : "Cancel Order"}
          </Button>
        </Stack>

        <Dialog open={openDetailsDialog} onClose={() => setOpenDetailsDialog(false)} maxWidth="sm" fullWidth>
          <DialogTitle>Order Details #{order.id}</DialogTitle>
          <DialogContent>
            <Box sx={{ mb: 2 }}>
              <Chip
                label={getStatusLabel(order.status)}
                color={statusColors[order.status] || "default"}
                size="small"
                sx={{ mb: 2 }}
              />
              <Typography variant="body2" color="text.secondary">
                Ordered on {formatDate(order.orderedAt)}
              </Typography>
            </Box>

            <Divider sx={{ my: 2 }} />

            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>Items</Typography>
            {order.items?.map((item, index) => {
              const itemName = item.item_name || item.menu_item?.name || "Unknown Item";
              const itemPrice = item.unit_price || item.menu_item?.price || 0;
              return (
                <Stack key={index} direction="row" justifyContent="space-between" sx={{ mb: 1 }}>
                  <Typography>
                    {item.quantity}x {itemName}
                  </Typography>
                  <Typography>₹{itemPrice * item.quantity}</Typography>
                </Stack>
              );
            })}

            <Divider sx={{ my: 2 }} />

            <Stack direction="row" justifyContent="space-between">
              <Typography sx={{ fontWeight: 600 }}>Subtotal</Typography>
              <Typography>₹{order.subtotal || 0}</Typography>
            </Stack>
            <Stack direction="row" justifyContent="space-between">
              <Typography sx={{ fontWeight: 600 }}>Delivery Fee</Typography>
              <Typography>₹{order.delivery_fee || 0}</Typography>
            </Stack>
            <Stack direction="row" justifyContent="space-between">
              <Typography sx={{ fontWeight: 600 }}>Tax</Typography>
              <Typography>₹{order.tax || 0}</Typography>
            </Stack>
            {order.discount_amount > 0 && (
              <Stack direction="row" justifyContent="space-between">
                <Typography sx={{ fontWeight: 600, color: "success.main" }}>Discount</Typography>
                <Typography color="success.main">-₹{order.discount_amount}</Typography>
              </Stack>
            )}
            <Divider sx={{ my: 1 }} />
            <Stack direction="row" justifyContent="space-between">
              <Typography sx={{ fontWeight: 700, fontSize: "1.1rem" }}>Total</Typography>
              <Typography sx={{ fontWeight: 700, fontSize: "1.1rem" }}>₹{order.total_amount}</Typography>
            </Stack>

            {order.delivery_address && (
              <>
                <Divider sx={{ my: 2 }} />
                <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 1 }}>Delivery Address</Typography>
                <Typography variant="body2" color="text.secondary">
                  {order.delivery_address}
                  {order.delivery_city && `, ${order.delivery_city}`}
                </Typography>
                {order.delivery_notes && (
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    Notes: {order.delivery_notes}
                  </Typography>
                )}
              </>
            )}

            {order.payment_method && (
              <>
                <Divider sx={{ my: 2 }} />
                <Stack direction="row" justifyContent="space-between">
                  <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>Payment</Typography>
                  <Typography>{order.payment_method}</Typography>
                </Stack>
              </>
            )}
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenDetailsDialog(false)}>Close</Button>
          </DialogActions>
        </Dialog>

        <Dialog open={openCancelDialog} onClose={handleCloseCancelDialog}>
          <DialogTitle>Cancel Order</DialogTitle>
          <DialogContent>
            <Typography>
              Are you sure you want to cancel this order? This action cannot be undone.
            </Typography>
          </DialogContent>
          <DialogActions>
            <Button onClick={handleCloseCancelDialog}>No, Keep Order</Button>
            <Button onClick={handleCancel} color="error" variant="contained">
              Yes, Cancel Order
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </Box>
  );
}

export default OrderItem;
