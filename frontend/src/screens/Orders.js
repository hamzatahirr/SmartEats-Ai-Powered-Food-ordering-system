import { Container, Stack, Typography } from "@mui/material";
import { useState, useEffect } from "react";
import emptyOrder from "../assets/order_status.svg";
import { useSelector } from "react-redux";
import Copyright from "../components/Copyright";
import OrderItem from "../components/OrderItems";
import EmptyContainer from "../components/EmptyContainer";
import { useAction } from "../state/actions/index.action";
import { store } from "../state/store.state";
import { useNavigate } from "react-router-dom";

function Orders() {
  const { getOrders } = useAction();
  const { auth } = store.getState();
  const orderedItems = useSelector((state) => state?.orders?.orderedItems);
  const [products, setProducts] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    window.scrollTo(0, 0);
    if (auth.authenticated) {
      getOrders();
    }
  }, [auth.authenticated]);

  useEffect(() => {
    if (orderedItems && orderedItems.length > 0) {
      setProducts(orderedItems.slice().reverse());
    } else {
      setProducts([]);
    }
  }, [orderedItems]);

  if (!auth.authenticated) {
    navigate("/signin");
    return null;
  }

  return (
    <Container sx={{ paddingTop: "10vh", minHeight: "100vh", width: "42vw" }}>
      <Typography variant="h5" sx={{ mb: 3, color: "#d23f57" }}>
        My Orders
      </Typography>
      <Stack sx={{ width: "90%", margin: "0 auto" }}>
        {products.length > 0 ? (
          products.map((order, index) => (
            <OrderItem key={index} order={order} />
          ))
        ) : (
          <EmptyContainer
            img={emptyOrder}
            typographies={{
              message: "No orders yet.",
              buttonText: "Start your order.",
            }}
          />
        )}
      </Stack>

      <Copyright />
    </Container>
  );
}

export default Orders;
