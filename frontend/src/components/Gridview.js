import * as React from "react";
import Box from "@mui/material/Box";
import Grid from "@mui/material/Grid";
import Card from "./Card";
import Typography from "@mui/material/Typography";

export default function GridView({ products }) {
  if (!products || products.length === 0) {
    return (
      <Box sx={{ p: 4, textAlign: "center" }}>
        <Typography color="text.secondary">No items available</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ flexGrow: 1, px: { xs: 1, sm: 2, md: 3 }, py: 2 }}>
      <Grid container spacing={2}>
        {products.map((product, index) => (
          <Card product={product} key={product.id || index} />
        ))}
      </Grid>
    </Box>
  );
}
