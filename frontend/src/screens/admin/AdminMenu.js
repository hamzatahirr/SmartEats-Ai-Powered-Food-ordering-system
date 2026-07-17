import React, { useEffect, useState } from "react";
import { Box, Card, CardContent, Typography, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper, Chip, TextField, MenuItem, Select, FormControl, InputLabel, IconButton, CircularProgress, Avatar, Switch, Pagination, Grid, Button, Dialog, DialogTitle, DialogContent, DialogActions, Snackbar, Alert } from "@mui/material";
import { Add, Edit, Delete, Search, Image } from "@mui/icons-material";
import AdminLayout from "../../components/AdminLayout";
import { useAction } from "../../state/actions/index.action";

const emptyItem = {
  name: "",
  description: "",
  price: "",
  category_id: "",
  vegetarian: false,
  vegan: false,
  halal: false,
  gluten_free: false,
  allergens: "",
  cuisine_tag: "",
  spice_level: 1,
  calories: "",
  protein: "",
  carbohydrates: "",
  fat: "",
  is_available: true,
};

function AdminMenu() {
  const { getAdminMenuItems: getMenuItems, getAdminCategories: getCategories, createMenuItem, updateMenuItem, deleteMenuItem } = useAction();
  const [loading, setLoading] = useState(true);
  const [items, setItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, per_page: 20, total: 0, pages: 0 });
  const [search, setSearch] = useState("");
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [formData, setFormData] = useState(emptyItem);
  const [saving, setSaving] = useState(false);
  const [snackbar, setSnackbar] = useState({ open: false, message: "", severity: "success" });
  const [deleting, setDeleting] = useState(null);

  useEffect(() => {
    loadCategories();
    loadItems();
  }, [pagination.page, search]);

  const loadCategories = async () => {
    try {
      const result = await getCategories();
      console.log("Categories result:", result);
      console.log("Categories data:", JSON.stringify(result?.data));
      if (result?.success) {
        setCategories(result.data || []);
        console.log("Categories set:", result.data);
      } else {
        console.error("Failed to load categories:", result);
      }
    } catch (err) {
      console.error("Error loading categories:", err);
    }
  };

  const loadItems = async () => {
    setLoading(true);
    try {
      const result = await getMenuItems(pagination.page, pagination.per_page, search);
      console.log("Menu items result:", result);
      if (result?.success) {
        const itemsData = result.data || [];
        setItems(itemsData);

        // Log first item's category structure
        if (itemsData.length > 0) {
          console.log("First item full:", JSON.stringify(itemsData[0]));
          console.log("Pagination data:", JSON.stringify(result));
        }

        setPagination(prev => ({
          ...prev,
          total: result.pagination?.total || result.total || 0,
          pages: result.pagination?.pages || result.total_pages || result.pages || Math.ceil((result.pagination?.total || result.total || 0) / prev.per_page) || 1
        }));
      }
    } catch (err) {
      console.error("Error loading items:", err);
    }
    setLoading(false);
  };

  const handlePageChange = (event, value) => {
    setPagination(prev => ({ ...prev, page: value }));
  };

  const handleOpenDialog = (item = null) => {
    if (item) {
      setEditingItem(item);
      console.log("Editing item:", JSON.stringify(item));
      const catId = item.category_id || item.category?.id;
      console.log("category_id from item:", item.category_id, "category?.id:", item.category?.id, "catId:", catId);
      setFormData({
        name: item.name || "",
        description: item.description || item.desc || "",
        price: item.price || "",
        category_id: catId !== undefined ? String(catId) : "",
        vegetarian: item.vegetarian || false,
        vegan: item.vegan || false,
        halal: item.halal || false,
        gluten_free: item.gluten_free || false,
        allergens: item.allergens || "",
        cuisine_tag: item.cuisine_tag || "",
        spice_level: item.spice_level || 1,
        calories: item.calories || "",
        protein: item.protein || "",
        carbohydrates: item.carbohydrates || "",
        fat: item.fat || "",
        is_available: item.is_available !== false,
      });
    } else {
      setEditingItem(null);
      setFormData({ ...emptyItem });
    }
    setDialogOpen(true);
  };

  const handleCloseDialog = () => {
    setDialogOpen(false);
    setEditingItem(null);
    setFormData(emptyItem);
  };

  const handleFormChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSave = async () => {
    if (!formData.name || !formData.price || !formData.category_id) {
      setSnackbar({ open: true, message: "Name, price, and category are required", severity: "error" });
      return;
    }

    setSaving(true);
    try {
      const data = {
        ...formData,
        price: parseFloat(formData.price),
        category_id: parseInt(formData.category_id),
        spice_level: parseInt(formData.spice_level),
        calories: formData.calories ? parseInt(formData.calories) : null,
        protein: formData.protein ? parseFloat(formData.protein) : null,
        carbohydrates: formData.carbohydrates ? parseFloat(formData.carbohydrates) : null,
        fat: formData.fat ? parseFloat(formData.fat) : null,
      };

      if (editingItem) {
        console.log("Updating item:", editingItem.id, data);
        await updateMenuItem(editingItem.id, data);
        setSnackbar({ open: true, message: "Menu item updated successfully", severity: "success" });
      } else {
        await createMenuItem(data);
        setSnackbar({ open: true, message: "Menu item created successfully", severity: "success" });
      }
      handleCloseDialog();
      loadItems();
    } catch (error) {
      setSnackbar({ open: true, message: error.response?.data?.message || "Failed to save menu item", severity: "error" });
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (item) => {
    if (!window.confirm(`Are you sure you want to deactivate "${item.name}"?`)) {
      return;
    }

    setDeleting(item.id);
    try {
      await deleteMenuItem(item.id);
      setSnackbar({ open: true, message: "Menu item deactivated successfully", severity: "success" });
      loadItems();
    } catch (error) {
      setSnackbar({ open: true, message: "Failed to delete menu item", severity: "error" });
    }
    setDeleting(null);
  };

  if (loading && items.length === 0) {
    return (
      <AdminLayout>
        <Box sx={{ display: "flex", justifyContent: "center", alignItems: "center", minHeight: "60vh" }}>
          <CircularProgress />
        </Box>
      </AdminLayout>
    );
  }

  return (
    <AdminLayout>
      <Box sx={{ p: 3 }}>
        {/* Header */}
        <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 3 }}>
          <Typography variant="h5" sx={{ fontWeight: 700, color: "var(--text-primary)" }}>
            Menu Management
          </Typography>
          <Button
            variant="contained"
            startIcon={<Add />}
            onClick={() => handleOpenDialog()}
            sx={{ bgcolor: "var(--primary)" }}
          >
            Add Item
          </Button>
        </Box>

        {/* Search */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)", mb: 3 }}>
          <CardContent>
            <TextField
              label="Search menu items"
              size="small"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              sx={{ minWidth: 300 }}
              InputProps={{
                endAdornment: <Search sx={{ color: "text.secondary" }} />,
              }}
            />
          </CardContent>
        </Card>

        {/* Items Table */}
        <Card sx={{ borderRadius: "var(--radius-md)", boxShadow: "var(--shadow-sm)" }}>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Item</TableCell>
                  <TableCell>Category</TableCell>
                  <TableCell align="right">Price</TableCell>
                  <TableCell align="center">Available</TableCell>
                  <TableCell align="center">Rating</TableCell>
                  <TableCell align="center">Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {items.map((item) => (
                  <TableRow key={item.id} hover>
                    <TableCell>
                      <Box sx={{ display: "flex", alignItems: "center", gap: 1.5 }}>
                        <Avatar
                          variant="rounded"
                          src={item.image_url || item.image}
                          sx={{ width: 48, height: 48, bgcolor: "grey.200" }}
                        >
                          <Image />
                        </Avatar>
                        <Box>
                          <Typography variant="body2" sx={{ fontWeight: 600 }}>
                            {item.name}
                          </Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ display: "block", maxWidth: 200, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                            {item.description || item.desc || ""}
                          </Typography>
                        </Box>
                      </Box>
                    </TableCell>
                    <TableCell>
                      <Chip
                        label={item.category?.name || item.category_name || "Uncategorized"}
                        size="small"
                        variant="outlined"
                      />
                    </TableCell>
                    <TableCell align="right">${item.price?.toLocaleString()}</TableCell>
                    <TableCell align="center">
                      <Chip
                        label={item.is_available ? "Available" : "Unavailable"}
                        color={item.is_available ? "success" : "error"}
                        size="small"
                      />
                    </TableCell>
                    <TableCell align="center">
                      <Chip label={`★ ${item.avg_rating || 0}`} size="small" sx={{ bgcolor: "#FFF8E1" }} />
                    </TableCell>
                    <TableCell align="center">
                      <IconButton size="small" onClick={() => handleOpenDialog(item)} color="primary">
                        <Edit fontSize="small" />
                      </IconButton>
                      <IconButton
                        size="small"
                        onClick={() => handleDelete(item)}
                        color="error"
                        disabled={deleting === item.id}
                      >
                        <Delete fontSize="small" />
                      </IconButton>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>

          {/* Pagination */}
          {pagination.pages > 1 && (
            <Box sx={{ p: 2, display: "flex", justifyContent: "center" }}>
              <Pagination
                count={pagination.pages}
                page={pagination.page}
                onChange={handlePageChange}
                color="primary"
              />
            </Box>
          )}
        </Card>

        {/* Add/Edit Dialog */}
        <Dialog open={dialogOpen} onClose={handleCloseDialog} maxWidth="md" fullWidth>
          <DialogTitle>{editingItem ? "Edit Menu Item" : "Add Menu Item"}</DialogTitle>
          <DialogContent>
            <Box sx={{ display: "flex", flexDirection: "column", gap: 2, pt: 1 }}>
              <Grid container spacing={2}>
                <Grid size={{ xs: 12, sm: 6 }}>
                  <TextField
                    fullWidth
                    label="Name"
                    value={formData.name}
                    onChange={(e) => handleFormChange("name", e.target.value)}
                    required
                  />
                </Grid>
                <Grid size={{ xs: 12, sm: 6 }}>
                  <TextField
                    fullWidth
                    label="Price"
                    type="number"
                    value={formData.price}
                    onChange={(e) => handleFormChange("price", e.target.value)}
                    required
                    inputProps={{ min: 0, step: 0.01 }}
                  />
                </Grid>
                <Grid size={{ xs: 12, sm: 6 }}>
                  <FormControl fullWidth required error={!formData.category_id}>
                    <InputLabel>Category</InputLabel>
                    <Select
                      value={String(formData.category_id || "")}
                      label="Category"
                      onChange={(e) => handleFormChange("category_id", e.target.value)}
                    >
                      <MenuItem value=""><em>Select Category</em></MenuItem>
                      {categories.map((cat) => (
                        <MenuItem key={cat.id} value={String(cat.id)}>{cat.name}</MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid size={{ xs: 12, sm: 6 }}>
                  <TextField
                    fullWidth
                    label="Cuisine Tag"
                    value={formData.cuisine_tag}
                    onChange={(e) => handleFormChange("cuisine_tag", e.target.value)}
                  />
                </Grid>
                <Grid size={{ xs: 12 }}>
                  <TextField
                    fullWidth
                    label="Description"
                    multiline
                    rows={2}
                    value={formData.description}
                    onChange={(e) => handleFormChange("description", e.target.value)}
                  />
                </Grid>
                <Grid size={{ xs: 12, sm: 6 }}>
                  <TextField
                    fullWidth
                    label="Allergens"
                    value={formData.allergens}
                    onChange={(e) => handleFormChange("allergens", e.target.value)}
                    placeholder="e.g., nuts, dairy"
                  />
                </Grid>
                <Grid size={{ xs: 12, sm: 6 }}>
                  <FormControl fullWidth>
                    <InputLabel>Spice Level</InputLabel>
                    <Select
                      value={formData.spice_level}
                      label="Spice Level"
                      onChange={(e) => handleFormChange("spice_level", e.target.value)}
                    >
                      <MenuItem value={1}>1 - Mild</MenuItem>
                      <MenuItem value={2}>2 - Medium</MenuItem>
                      <MenuItem value={3}>3 - Hot</MenuItem>
                      <MenuItem value={4}>4 - Very Hot</MenuItem>
                      <MenuItem value={5}>5 - Extra Hot</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid size={{ xs: 6, sm: 3 }}>
                  <TextField
                    fullWidth
                    label="Calories"
                    type="number"
                    value={formData.calories}
                    onChange={(e) => handleFormChange("calories", e.target.value)}
                  />
                </Grid>
                <Grid size={{ xs: 6, sm: 3 }}>
                  <TextField
                    fullWidth
                    label="Protein (g)"
                    type="number"
                    value={formData.protein}
                    onChange={(e) => handleFormChange("protein", e.target.value)}
                  />
                </Grid>
                <Grid size={{ xs: 6, sm: 3 }}>
                  <TextField
                    fullWidth
                    label="Carbs (g)"
                    type="number"
                    value={formData.carbohydrates}
                    onChange={(e) => handleFormChange("carbohydrates", e.target.value)}
                  />
                </Grid>
                <Grid size={{ xs: 6, sm: 3 }}>
                  <TextField
                    fullWidth
                    label="Fat (g)"
                    type="number"
                    value={formData.fat}
                    onChange={(e) => handleFormChange("fat", e.target.value)}
                  />
                </Grid>
                <Grid size={{ xs: 12 }}>
                  <Box sx={{ display: "flex", gap: 2, flexWrap: "wrap" }}>
                    <Chip
                      label="Vegetarian"
                      color={formData.vegetarian ? "success" : "default"}
                      onClick={() => handleFormChange("vegetarian", !formData.vegetarian)}
                      clickable
                    />
                    <Chip
                      label="Vegan"
                      color={formData.vegan ? "success" : "default"}
                      onClick={() => handleFormChange("vegan", !formData.vegan)}
                      clickable
                    />
                    <Chip
                      label="Halal"
                      color={formData.halal ? "success" : "default"}
                      onClick={() => handleFormChange("halal", !formData.halal)}
                      clickable
                    />
                    <Chip
                      label="Gluten Free"
                      color={formData.gluten_free ? "success" : "default"}
                      onClick={() => handleFormChange("gluten_free", !formData.gluten_free)}
                      clickable
                    />
                  </Box>
                </Grid>
                <Grid size={{ xs: 12 }}>
                  <Switch
                    checked={formData.is_available}
                    onChange={(e) => handleFormChange("is_available", e.target.checked)}
                    label="Available"
                  />
                  <Typography component="span" sx={{ ml: 1 }}>Available for ordering</Typography>
                </Grid>
              </Grid>
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={handleCloseDialog}>Cancel</Button>
            <Button
              onClick={handleSave}
              variant="contained"
              disabled={saving}
              sx={{ bgcolor: "var(--primary)" }}
            >
              {saving ? "Saving..." : editingItem ? "Update" : "Create"}
            </Button>
          </DialogActions>
        </Dialog>

        {/* Snackbar */}
        <Snackbar
          open={snackbar.open}
          autoHideDuration={4000}
          onClose={() => setSnackbar(prev => ({ ...prev, open: false }))}
        >
          <Alert severity={snackbar.severity} onClose={() => setSnackbar(prev => ({ ...prev, open: false }))}>
            {snackbar.message}
          </Alert>
        </Snackbar>
      </Box>
    </AdminLayout>
  );
}

export default AdminMenu;
