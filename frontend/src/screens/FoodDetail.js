import React from "react";
import {
  Box, Typography, Button, IconButton, Snackbar, Alert,
  Divider, Chip, Rating
} from "@mui/material";
import {
  AddShoppingCart, ArrowBack, AccessTime, Restaurant,
  LocalFireDepartment, EggAlt
} from "@mui/icons-material";
import { useNavigate, useParams } from "react-router-dom";
import { useSelector } from "react-redux";
import { useAction } from "../state/actions/index.action";
import { useContextSelector } from "../context/context";
import GridView from "../components/Gridview";
import { store } from "../state/store.state";

function FoodDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { addToCart, getCartItems, getItemById } = useAction();
  const cart = useSelector((state) => state.cart?.cartItems);
  const { cartLength, setCartLength } = useContextSelector();
  const auth = store.getState().auth;

  const [product, setProduct] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState(null);
  const [open, setOpen] = React.useState(false);
  const [message, setMessage] = React.useState("");
  const [severity, setSeverity] = React.useState("error");

  React.useEffect(() => {
    const fetchProduct = async () => {
      try {
        setLoading(true);
        const data = await getItemById(id);
        if (data && data.success) {
          setProduct(data.data || data.item);
        } else {
          setError("Product not found");
        }
      } catch (err) {
        console.error("Error fetching product:", err);
        setError("Failed to load product");
      } finally {
        setLoading(false);
      }
    };

    fetchProduct();
  }, [id]);

  React.useEffect(() => {
    if (auth.authenticated) {
      getCartItems();
    }
  }, []);

  const handleAddToCart = () => {
    if (!auth.authenticated) {
      navigate("/signin");
      return;
    }

    const itemId = product.id || product._id;
    if (cart?.[itemId]) {
      setMessage("Already in cart");
      setSeverity("error");
      setOpen(true);
      setTimeout(() => setOpen(false), 2000);
      return;
    }

    setMessage("Added to cart");
    setSeverity("success");
    setOpen(true);
    addToCart(product);
    setCartLength(cartLength + 1);
    setTimeout(() => setOpen(false), 2000);
  };



  if (loading) {
    return (
      <Box sx={{
        p: 4, textAlign: "center", minHeight: "50vh", display: "flex",
        alignItems: "center", justifyContent: "center"
      }}>
        <Typography color="text.secondary">Loading...</Typography>
      </Box>
    );
  }

  if (error || !product) {
    return (
      <Box sx={{
        p: 4, textAlign: "center", minHeight: "50vh", display: "flex",
        alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 2
      }}>
        <Typography variant="h6" color="text.secondary">{error || "Product not found"}</Typography>
        <Button variant="contained" startIcon={<ArrowBack />} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  console.log("Full Product Details:", product);

  const itemName = product.name || "Unknown";
  const itemDesc = product.description || product.desc || "";
  const itemPrice = product.price || 0;
  const itemImage = product.image_url || product.image || null;
  const itemCategory = product.category?.name || product.category_name || "General";
  const itemCalories = product.calories || "N/A";
  const itemSpiceLevel = product.spice_level || "N/A";
  const itemRating = product.avg_rating || product.rating || 0;
  const itemReviews = product.total_orders || product.reviews_count || 0;

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "var(--page-bg)", py: { xs: 2, md: 4 }, px: { xs: 2, md: 4 } }}>
      <Snackbar anchorOrigin={{ vertical: "top", horizontal: "center" }} open={open} autoHideDuration={2000}>
        <Alert severity={severity} sx={{ width: "100%" }}>{message}</Alert>
      </Snackbar>

      <Button
        startIcon={<ArrowBack />}
        onClick={() => navigate(-1)}
        sx={{ mb: 3, color: "var(--text-primary)", fontWeight: 500 }}
      >
        Back
      </Button>

      <Box sx={{
        display: "flex",
        flexDirection: { xs: "column", md: "row" },
        gap: { xs: 3, md: 5 },
        maxWidth: 1200,
        mx: "auto"
      }}>
        <Box sx={{
          flex: { xs: "1 1 auto", md: "0 0 45%" },
          maxWidth: { md: "500px" }
        }}>
          <Box sx={{
            borderRadius: 3,
            overflow: "hidden",
            boxShadow: "0 4px 20px rgba(0,0,0,0.1)",
            bgcolor: "#fff"
          }}>
            {itemImage ? (
              <img
                src={itemImage}
                alt={itemName}
                style={{
                  width: "100%",
                  height: { xs: "250px", sm: "350px", md: "400px" },
                  objectFit: "cover"
                }}
              />
            ) : (
              <Box sx={{
                height: { xs: "250px", sm: "350px", md: "400px" },
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                bgcolor: "#f8f8f8"
              }}>
                <Typography variant="h1" sx={{ color: "#ddd" }}>🍽️</Typography>
              </Box>
            )}
          </Box>
        </Box>

        <Box sx={{ flex: 1 }}>
          <Chip
            label={itemCategory}
            size="small"
            sx={{ mb: 2, bgcolor: "var(--primary)", color: "white" }}
          />

          <Typography variant="h3" sx={{
            fontWeight: 700,
            color: "var(--text-primary)",
            mb: 1,
            fontSize: { xs: "1.75rem", md: "2.25rem" }
          }}>
            {itemName}
          </Typography>

          <Box sx={{ display: "flex", alignItems: "center", gap: 1, mb: 2 }}>
            <Rating value={Number(itemRating)} precision={0.5} readOnly size="small" />
            <Typography variant="body2" color="text.secondary">
              ({itemReviews} reviews)
            </Typography>
          </Box>

          <Typography variant="h4" sx={{
            color: "#d23f57",
            fontWeight: 700,
            mb: 3,
            fontSize: { xs: "1.5rem", md: "2rem" }
          }}>
            ₹{itemPrice}
          </Typography>

          <Divider sx={{ mb: 3 }} />

          <Typography variant="body1" sx={{
            color: "var(--text-secondary)",
            mb: 3,
            lineHeight: 1.7
          }}>
            {itemDesc}
          </Typography>

          <Box sx={{
            display: "flex",
            gap: 3,
            mb: 4,
            flexWrap: "wrap"
          }}>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
              <LocalFireDepartment sx={{ color: "var(--danger)" }} />
              <Typography variant="body2" color="text.secondary">
                {itemSpiceLevel} Spice Level
              </Typography>
            </Box>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
              <LocalFireDepartment sx={{ color: "var(--accent)" }} />
              <Typography variant="body2" color="text.secondary">
                {itemCalories} cal
              </Typography>
            </Box>
            <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
              <Restaurant sx={{ color: "var(--primary)" }} />
              <Typography variant="body2" color="text.secondary">
                {itemCategory}
              </Typography>
            </Box>
          </Box>

          <Button
            variant="contained"
            size="large"
            startIcon={<AddShoppingCart />}
            onClick={handleAddToCart}
            sx={{
              bgcolor: "#d23f57",
              color: "white",
              py: 1.5,
              px: 4,
              borderRadius: 2,
              fontWeight: 600,
              fontSize: "1rem",
              "&:hover": { bgcolor: "#c7304a" },
              width: { xs: "100%", sm: "auto" }
            }}
          >
            Add to Cart
          </Button>
        </Box>
      </Box>
    </Box>
  );
}

export default FoodDetail;