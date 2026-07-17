import * as React from "react";
import { useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import {
  Box, Typography, TextField, Button, Avatar,
  Paper, Grid, Divider, IconButton, CircularProgress,
  Snackbar, Alert, LinearProgress, Chip, FormControlLabel, Checkbox
} from "@mui/material";
import { Edit, Save, ArrowBack, ArrowForward, Check, Close } from "@mui/icons-material";
import { useAction } from "../state/actions/index.action";

const textFieldStyle = {
  "& .MuiOutlinedInput-root": {
    borderRadius: 2,
    "& fieldset": { borderColor: "#E0E5F2" },
    "&:hover fieldset": { borderColor: "#1A73E8" },
    "&.Mui-focused fieldset": { borderColor: "#1A73E8" },
  },
  "& .MuiInputLabel-root": { color: "#6B7A99" },
  "& .MuiInputBase-input": { color: "#1A1A2E" },
};

const stepTitles = ["Personal", "Address", "Diet", "Preferences"];

export default function Profile() {
  const auth = useSelector((state) => state.auth);
  const navigate = useNavigate();
  const { updateProfile, updatePreferences, processOnboarding, signout } = useAction();
  const [isEditing, setIsEditing] = React.useState(false);
  const [loading, setLoading] = React.useState(false);
  const [onboardingStep, setOnboardingStep] = React.useState(0);
  const [snackbar, setSnackbar] = React.useState({ open: false, message: "", severity: "success" });
  const [completedSteps, setCompletedSteps] = React.useState([]);

  const [formData, setFormData] = React.useState({
    firstName: auth.user?.firstName || "",
    lastName: auth.user?.lastName || "",
    email: auth.user?.email || "",
    phone: auth.user?.phone || "",
    defaultAddress: auth.user?.defaultAddress || "",
    city: auth.user?.city || "",
    zipCode: auth.user?.zipCode || "",
  });

  const [preferences, setPreferences] = React.useState({
    vegetarian: auth.user?.preferences?.vegetarian || false,
    vegan: auth.user?.preferences?.vegan || false,
    halal: auth.user?.preferences?.halal || false,
    glutenFree: auth.user?.preferences?.gluten_free || false,
    cuisine: typeof auth.user?.preferences?.preferred_cuisines === 'string'
      ? auth.user?.preferences?.preferred_cuisines.split(',').map(c => c.trim())
      : auth.user?.preferences?.preferred_cuisines || [],
    spiceTolerance: auth.user?.preferences?.spice_tolerance || 3,
    budgetMin: auth.user?.preferences?.budget_min || 100,
    budgetMax: auth.user?.preferences?.budget_max || 500,
  });

  const profileCompletion = auth.user?.profile_completion ||
    (auth.onboarding_required ? 25 : 100);

  React.useEffect(() => {
    if (!auth.authenticated) {
      navigate("/signin");
    }
  }, [auth.authenticated]);

  React.useEffect(() => {
    if (auth.onboarding_required && onboardingStep === 0) {
      setOnboardingStep(1);
    }
  }, [auth.onboarding_required]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData({
      ...formData,
      [name]: type === "checkbox" ? checked : value
    });
  };

  const handlePreferenceChange = (e) => {
    const { name, value, type, checked } = e.target;
    setPreferences({
      ...preferences,
      [name]: type === "checkbox" ? checked : value
    });
  };

  const handleCuisineChange = (e) => {
    const value = e.target.value;
    const cuisines = value.split(',').map(c => c.trim()).filter(c => c);
    setPreferences({ ...preferences, cuisine: cuisines });
  };

  const handleSaveProfile = async () => {
    setLoading(true);
    try {
      await updateProfile({
        firstName: formData.firstName,
        lastName: formData.lastName,
        phone: formData.phone,
        defaultAddress: formData.defaultAddress,
        city: formData.city,
        zipCode: formData.zipCode,
      });
      setSnackbar({ open: true, message: "Profile updated successfully!", severity: "success" });
      setIsEditing(false);
    } catch (error) {
      setSnackbar({ open: true, message: "Failed to update profile", severity: "error" });
    }
    setLoading(false);
  };

  const handleOnboardingStep = async (direction) => {
    const currentStep = onboardingStep;
    const nextStep = direction === "next" ? currentStep + 1 : currentStep - 1;

    if (direction === "next") {
      setLoading(true);
      try {
        let result;
        if (currentStep === 1) {
          result = await processOnboarding(1, {
            firstName: formData.firstName,
            lastName: formData.lastName,
            phone: formData.phone,
          });
        } else if (currentStep === 2) {
          result = await processOnboarding(2, {
            defaultAddress: formData.defaultAddress,
            city: formData.city,
            zipCode: formData.zipCode,
          });
        } else if (currentStep === 3) {
          result = await processOnboarding(3, {
            vegetarian: preferences.vegetarian,
            vegan: preferences.vegan,
            halal: preferences.halal,
            glutenFree: preferences.glutenFree,
          });
        } else if (currentStep === 4) {
          result = await processOnboarding(4, {
            cuisine: Array.isArray(preferences.cuisine) ? preferences.cuisine.join(", ") : preferences.cuisine,
            spiceTolerance: preferences.spiceTolerance,
            budgetMin: preferences.budgetMin,
            budgetMax: preferences.budgetMax,
          });
        }

        if (!completedSteps.includes(currentStep)) {
          setCompletedSteps([...completedSteps, currentStep]);
        }

        // Use next_step from backend response (null means onboarding is complete)
        if (result && result.next_step === null) {
          setOnboardingStep(0);
        } else if (result && result.next_step) {
          setOnboardingStep(result.next_step);
        } else if (nextStep <= 4) {
          setOnboardingStep(nextStep);
        }
      } catch (error) {
        console.error("Onboarding error:", error);
        setSnackbar({ open: true, message: "Failed to save step", severity: "error" });
      }
      setLoading(false);
    } else {
      setOnboardingStep(nextStep);
    }
  };

  const handleLogout = async () => {
    await signout();
    navigate("/signin");
  };

  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  const renderOnboardingStep = (step) => {
    switch (step) {
      case 1:
        return (
          <Box sx={{ animation: "fadeIn 0.3s ease-in" }}>
            <Typography variant="h6" sx={{ mb: 3, color: "#0D1B2A", fontWeight: 600 }}>
              Step 1: Personal Information
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="First Name"
                  name="firstName"
                  value={formData.firstName}
                  onChange={handleChange}
                  required
                  sx={textFieldStyle}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Last Name"
                  name="lastName"
                  value={formData.lastName}
                  onChange={handleChange}
                  required
                  sx={textFieldStyle}
                />
              </Grid>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Phone Number"
                  name="phone"
                  value={formData.phone}
                  onChange={handleChange}
                  sx={textFieldStyle}
                />
              </Grid>
            </Grid>
          </Box>
        );
      case 2:
        return (
          <Box sx={{ animation: "fadeIn 0.3s ease-in" }}>
            <Typography variant="h6" sx={{ mb: 3, color: "#0D1B2A", fontWeight: 600 }}>
              Step 2: Delivery Address
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Street Address"
                  name="defaultAddress"
                  value={formData.defaultAddress}
                  onChange={handleChange}
                  required
                  sx={textFieldStyle}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="City"
                  name="city"
                  value={formData.city}
                  onChange={handleChange}
                  required
                  sx={textFieldStyle}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="ZIP Code"
                  name="zipCode"
                  value={formData.zipCode}
                  onChange={handleChange}
                  required
                  sx={textFieldStyle}
                />
              </Grid>
            </Grid>
          </Box>
        );
      case 3:
        return (
          <Box sx={{ animation: "fadeIn 0.3s ease-in" }}>
            <Typography variant="h6" sx={{ mb: 3, color: "#0D1B2A", fontWeight: 600 }}>
              Step 3: Dietary Preferences
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={6} sm={3}>
                <Paper sx={{ p: 2, textAlign: "center", bgcolor: preferences.vegetarian ? "#E3F2FD" : "#F8F9FA", border: preferences.vegetarian ? "2px solid #1A73E8" : "1px solid #E0E5F2", borderRadius: 2, cursor: "pointer", transition: "all 0.2s", "&:hover": { borderColor: "#1A73E8" } }} onClick={() => setPreferences({ ...preferences, vegetarian: !preferences.vegetarian })}>
                  <Typography variant="body1" sx={{ fontWeight: 500, color: preferences.vegetarian ? "#1A73E8" : "#6B7A99" }}>🥬 Vegetarian</Typography>
                </Paper>
              </Grid>
              <Grid item xs={6} sm={3}>
                <Paper sx={{ p: 2, textAlign: "center", bgcolor: preferences.vegan ? "#E3F2FD" : "#F8F9FA", border: preferences.vegan ? "2px solid #1A73E8" : "1px solid #E0E5F2", borderRadius: 2, cursor: "pointer", transition: "all 0.2s", "&:hover": { borderColor: "#1A73E8" } }} onClick={() => setPreferences({ ...preferences, vegan: !preferences.vegan })}>
                  <Typography variant="body1" sx={{ fontWeight: 500, color: preferences.vegan ? "#1A73E8" : "#6B7A99" }}>🌱 Vegan</Typography>
                </Paper>
              </Grid>
              <Grid item xs={6} sm={3}>
                <Paper sx={{ p: 2, textAlign: "center", bgcolor: preferences.halal ? "#E3F2FD" : "#F8F9FA", border: preferences.halal ? "2px solid #1A73E8" : "1px solid #E0E5F2", borderRadius: 2, cursor: "pointer", transition: "all 0.2s", "&:hover": { borderColor: "#1A73E8" } }} onClick={() => setPreferences({ ...preferences, halal: !preferences.halal })}>
                  <Typography variant="body1" sx={{ fontWeight: 500, color: preferences.halal ? "#1A73E8" : "#6B7A99" }}>🍖 Halal</Typography>
                </Paper>
              </Grid>
              <Grid item xs={6} sm={3}>
                <Paper sx={{ p: 2, textAlign: "center", bgcolor: preferences.glutenFree ? "#E3F2FD" : "#F8F9FA", border: preferences.glutenFree ? "2px solid #1A73E8" : "1px solid #E0E5F2", borderRadius: 2, cursor: "pointer", transition: "all 0.2s", "&:hover": { borderColor: "#1A73E8" } }} onClick={() => setPreferences({ ...preferences, glutenFree: !preferences.glutenFree })}>
                  <Typography variant="body1" sx={{ fontWeight: 500, color: preferences.glutenFree ? "#1A73E8" : "#6B7A99" }}>🌾 Gluten Free</Typography>
                </Paper>
              </Grid>
            </Grid>
          </Box>
        );
      case 4:
        return (
          <Box sx={{ animation: "fadeIn 0.3s ease-in" }}>
            <Typography variant="h6" sx={{ mb: 3, color: "#0D1B2A", fontWeight: 600 }}>
              Step 4: Food Preferences
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <TextField
                  fullWidth
                  label="Favorite Cuisines"
                  placeholder="e.g., Italian, Chinese, Mexican"
                  name="cuisine"
                  value={preferences.cuisine.join(", ")}
                  onChange={handleCuisineChange}
                  sx={textFieldStyle}
                  helperText="Separate multiple cuisines with commas"
                />
              </Grid>
              <Grid item xs={12}>
                <Typography variant="body2" sx={{ mb: 1, color: "#6B7A99" }}>Spice Tolerance</Typography>
                <Box sx={{ display: "flex", gap: 1 }}>
                  {[1, 2, 3, 4, 5].map((level) => (
                    <Paper
                      key={level}
                      onClick={() => setPreferences({ ...preferences, spiceTolerance: level })}
                      sx={{
                        flex: 1,
                        p: 1.5,
                        textAlign: "center",
                        bgcolor: preferences.spiceTolerance >= level ? "#1A73E8" : "#F8F9FA",
                        color: preferences.spiceTolerance >= level ? "#fff" : "#6B7A99",
                        border: "1px solid #E0E5F2",
                        borderRadius: 1,
                        cursor: "pointer",
                        transition: "all 0.2s",
                        "&:hover": { borderColor: "#1A73E8" }
                      }}
                    >
                      <Typography variant="body2" sx={{ fontWeight: 500 }}>{level}</Typography>
                    </Paper>
                  ))}
                </Box>
                <Box sx={{ display: "flex", justifyContent: "space-between", mt: 0.5 }}>
                  <Typography variant="caption" color="text.secondary">Mild</Typography>
                  <Typography variant="caption" color="text.secondary">Hot</Typography>
                </Box>
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Min Budget (PKR)"
                  name="budgetMin"
                  type="number"
                  value={preferences.budgetMin}
                  onChange={handlePreferenceChange}
                  sx={textFieldStyle}
                />
              </Grid>
              <Grid item xs={12} sm={6}>
                <TextField
                  fullWidth
                  label="Max Budget (PKR)"
                  name="budgetMax"
                  type="number"
                  value={preferences.budgetMax}
                  onChange={handlePreferenceChange}
                  sx={textFieldStyle}
                />
              </Grid>
            </Grid>
          </Box>
        );
      default:
        return null;
    }
  };

  if (!auth.authenticated) {
    return null;
  }

  if (auth.onboarding_required && onboardingStep > 0 && onboardingStep <= 4) {
    return (
      <Box sx={{
        minHeight: "100vh",
        bgcolor: "#F4F7FC",
        py: { xs: 2, md: 4 },
        px: { xs: 2, sm: 3, md: 4 },
        display: "flex",
        alignItems: "center",
        justifyContent: "center"
      }}>
        <Paper sx={{
          width: "100%",
          maxWidth: 600,
          p: { xs: 3, sm: 4 },
          borderRadius: 3,
          mx: 2
        }}>
          <Typography variant="h5" sx={{ mb: 3, fontWeight: 600, color: "#0D1B2A", textAlign: "center", fontSize: { xs: "1.5rem", sm: "1.75rem" } }}>
            Welcome to SmartEats!
          </Typography>

          <Box sx={{ mb: 4 }}>
            <LinearProgress variant="determinate" value={(onboardingStep / 4) * 100} sx={{ height: 8, borderRadius: 4, bgcolor: "#E0E5F2" }} />
            <Box sx={{ display: "flex", justifyContent: "space-between", mt: 2, flexWrap: "wrap", gap: 1 }}>
              {stepTitles.map((title, index) => (
                <Chip
                  key={index}
                  label={`${index + 1}. ${title}`}
                  color={onboardingStep > index ? "success" : onboardingStep === index + 1 ? "primary" : "default"}
                  variant={onboardingStep === index + 1 ? "filled" : "outlined"}
                  size="small"
                  sx={{
                    fontSize: { xs: "0.7rem", sm: "0.75rem" },
                    minWidth: { xs: "auto", sm: 80 }
                  }}
                />
              ))}
            </Box>
          </Box>

          {renderOnboardingStep(onboardingStep)}

          <Box sx={{ mt: 4, display: "flex", justifyContent: "space-between", gap: 2 }}>
            <Button
              variant="outlined"
              onClick={() => handleOnboardingStep("back")}
              disabled={onboardingStep === 1 || loading}
              sx={{ borderColor: "#6B7A99", color: "#6B7A99" }}
            >
              Back
            </Button>
            <Button
              variant="contained"
              onClick={() => handleOnboardingStep("next")}
              disabled={loading}
              sx={{ bgcolor: "#1A73E8", "&:hover": { bgcolor: "#1557B0" }, minWidth: 120 }}
              endIcon={loading ? <CircularProgress size={20} color="inherit" /> : <ArrowForward />}
            >
              {onboardingStep === 4 ? "Complete" : "Next"}
            </Button>
          </Box>
        </Paper>

        <Snackbar open={snackbar.open} autoHideDuration={3000} onClose={handleCloseSnackbar}>
          <Alert severity={snackbar.severity} sx={{ width: "100%" }}>{snackbar.message}</Alert>
        </Snackbar>

        <style>{`
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
          }
        `}</style>
      </Box>
    );
  }

  return (
    <Box sx={{ minHeight: "100vh", bgcolor: "#F4F7FC", py: { xs: 2, md: 4, lg: 6 }, px: { xs: 2, sm: 3, md: 4 } }}>
      <Paper sx={{ maxWidth: 800, mx: "auto", p: { xs: 3, sm: 4 }, borderRadius: 5, mt: { lg: 10, xs: 5, sm: 5, md: 8 } }}>
        <Box sx={{ display: "flex", alignItems: "center", mb: 3, }}>
          <IconButton onClick={() => navigate("/")} sx={{ mr: 2 }}>
            <ArrowBack />
          </IconButton>
          <Typography variant="h5" sx={{ fontWeight: 600, color: "#0D1B2A", fontSize: { xs: "1.25rem", sm: "1.5rem" } }}>
            My Profile
          </Typography>
        </Box>

        <Box sx={{ display: "flex", alignItems: "center", mb: 4, gap: 3, flexWrap: "wrap" }}>
          <Avatar
            sx={{
              width: { xs: 80, sm: 100 },
              height: { xs: 80, sm: 100 },
              bgcolor: "#1A73E8",
              fontSize: { xs: "2rem", sm: "2.5rem" },
              fontWeight: 600
            }}
            src={auth.user?.avatar_url}
          >
            {auth.user?.firstName?.[0]}{auth.user?.lastName?.[0]}
          </Avatar>
          <Box sx={{ flex: 1, minWidth: 200 }}>
            <Typography variant="h5" sx={{ fontWeight: 600, color: "#1A1A2E", fontSize: { xs: "1.25rem", sm: "1.5rem" } }}>
              {auth.user?.firstName} {auth.user?.lastName}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {auth.user?.email}
            </Typography>
            <Box sx={{ mt: 1 }}>
              <Typography variant="caption" color="text.secondary">Profile Completion:</Typography>
              <LinearProgress variant="determinate" value={profileCompletion} sx={{ mt: 0.5, height: 6, borderRadius: 3 }} />
            </Box>
          </Box>
        </Box>

        <Divider sx={{ my: 3 }} />

        <Box sx={{ bgcolor: "#FAFBFC", p: { xs: 2, sm: 3 }, borderRadius: 2, border: "1px solid #E0E5F2", mb: 4 }}>
          <Typography variant="h6" sx={{ mb: 3, color: "#0D1B2A", fontWeight: 600 }}>
            Personal Information
          </Typography>

          <Grid container spacing={3}>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="First Name" name="firstName" value={formData.firstName} onChange={handleChange} disabled={!isEditing} sx={textFieldStyle} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Last Name" name="lastName" value={formData.lastName} onChange={handleChange} disabled={!isEditing} sx={textFieldStyle} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Email" name="email" value={formData.email} disabled sx={textFieldStyle} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="Phone" name="phone" value={formData.phone} onChange={handleChange} disabled={!isEditing} sx={textFieldStyle} />
            </Grid>
          </Grid>
        </Box>

        <Box sx={{ bgcolor: "#FAFBFC", p: { xs: 2, sm: 3 }, borderRadius: 2, border: "1px solid #E0E5F2", mb: 4 }}>
          <Typography variant="h6" sx={{ mb: 3, color: "#0D1B2A", fontWeight: 600 }}>
            Delivery Address
          </Typography>

          <Grid container spacing={3}>
            <Grid item xs={12}>
              <TextField fullWidth label="Address" name="defaultAddress" value={formData.defaultAddress} onChange={handleChange} disabled={!isEditing} sx={textFieldStyle} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="City" name="city" value={formData.city} onChange={handleChange} disabled={!isEditing} sx={textFieldStyle} />
            </Grid>
            <Grid item xs={12} sm={6}>
              <TextField fullWidth label="ZIP Code" name="zipCode" value={formData.zipCode} onChange={handleChange} disabled={!isEditing} sx={textFieldStyle} />
            </Grid>
          </Grid>
        </Box>

        <Box sx={{ mt: 4, display: "flex", justifyContent: "flex-end", gap: 2, flexWrap: "wrap" }}>
          <Button variant="outlined" color="error" onClick={handleLogout}>
            Logout
          </Button>
          {isEditing ? (
            <>
              <Button variant="outlined" onClick={() => setIsEditing(false)} sx={{ borderColor: "#6B7A99", color: "#6B7A99" }}>
                Cancel
              </Button>
              <Button variant="contained" onClick={handleSaveProfile} disabled={loading} sx={{ bgcolor: "#1A73E8", "&:hover": { bgcolor: "#1557B0" } }} startIcon={loading ? <CircularProgress size={20} /> : <Save />}>
                Save Changes
              </Button>
            </>
          ) : (
            <Button variant="contained" onClick={() => setIsEditing(true)} sx={{ bgcolor: "#1A73E8", "&:hover": { bgcolor: "#1557B0" } }} startIcon={<Edit />}>
              Edit Profile
            </Button>
          )}
        </Box>
      </Paper>

      <Snackbar open={snackbar.open} autoHideDuration={3000} onClose={handleCloseSnackbar}>
        <Alert severity={snackbar.severity} sx={{ width: "100%" }}>{snackbar.message}</Alert>
      </Snackbar>
    </Box>
  );
}