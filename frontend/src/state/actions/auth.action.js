import { auth, cart } from "../keys";
import axios from "../../utils/helper";

const getStoredUser = () => {
  try {
    const userStr = localStorage.getItem("user");
    if (!userStr || userStr === "undefined") return {};
    return JSON.parse(userStr);
  } catch {
    return {};
  }
};

export const signup = (user) => {
  return async (dispatch) => {
    let res;
    try {
      dispatch({ type: auth.SIGNUP_REQUEST });
      res = await axios.post(`/auth/register`, user);
      if (res.status === 200) {
        dispatch({ type: auth.SIGNUP_SUCCESS });
        const responseData = res.data.data || res.data;
        const { token, user, message, onboarding_required, onboarding_steps } = responseData;
        localStorage.setItem("token", token);
        localStorage.setItem("refresh_token", responseData.refresh_token);
        localStorage.setItem("user", JSON.stringify(user));
        localStorage.setItem("onboarding_required", onboarding_required);
        dispatch({
          type: auth.LOGIN_SUCCESS,
          payload: {
            token,
            user,
            message,
            onboarding_required,
            onboarding_steps,
          },
        });
      } else {
        const { message } = res.data;
        dispatch({ type: auth.SIGNUP_FAILURE, payload: { message } });
      }
    } catch (error) {
      const message = error.response?.data?.error || error.response?.data?.message || "Registration failed";
      dispatch({
        type: auth.SIGNUP_FAILURE,
        payload: { message },
      });
      dispatch({
        type: auth.LOGIN_FAILURE,
        payload: { message },
      });
    }
  };
};

export const signin = (user) => {
  return async (dispatch) => {
    dispatch({ type: auth.LOGIN_REQUEST });

    let res;
    try {
      res = await axios.post(`/auth/login`, {
        ...user,
      });
      if (res.status === 200) {
        const responseData = res.data.data || res.data;
        const { token, user, message, onboarding_required, onboarding_steps } = responseData;
        localStorage.setItem("token", token);
        localStorage.setItem("refresh_token", responseData.refresh_token);
        localStorage.setItem("user", JSON.stringify(user));
        localStorage.setItem("onboarding_required", onboarding_required);
        dispatch({
          type: auth.LOGIN_SUCCESS,
          payload: {
            token,
            user,
            message,
            onboarding_required,
            onboarding_steps,
          },
        });
      }
    } catch (err) {
      const message = err.response?.data?.error || err.response?.data?.message || "Login failed";
      dispatch({
        type: auth.LOGIN_FAILURE,
        payload: { message },
      });
    }
  };
};

export const isUserLoggedIn = () => {
  return async (dispatch) => {
    const token = localStorage.getItem("token");
    if (token) {
      const user = getStoredUser();
      dispatch({
        type: auth.LOGIN_SUCCESS,
        payload: {
          token,
          user,
        },
      });
    } else {
      dispatch({
        type: auth.LOGIN_FAILURE,
        payload: { message: "Failed to signin" },
      });
    }
  };
};

export const signout = () => {
  return async (dispatch) => {
    dispatch({ type: auth.LOGOUT_REQUEST });
    try {
      await axios.post(`/auth/logout`);
    } catch (err) {
      // Continue with logout even if API call fails
    }
    localStorage.clear();
    dispatch({ type: auth.LOGOUT_SUCCESS });
    dispatch({ type: cart.RESET_CART });
  };
};

export const getProfile = () => {
  return async (dispatch) => {
    try {
      const res = await axios.get(`/auth/me`);
      if (res.status === 200) {
        localStorage.setItem("user", JSON.stringify(res.data));
        localStorage.setItem("onboarding_required", res.data.onboarding_required);
        dispatch({
          type: auth.LOGIN_SUCCESS,
          payload: {
            token: localStorage.getItem("token"),
            user: res.data,
            onboarding_required: res.data.onboarding_required,
          },
        });
      }
    } catch (err) {
      console.error("Failed to get profile:", err);
    }
  };
};

export const updateProfile = (profileData) => {
  return async (dispatch) => {
    try {
      const res = await axios.put(`/auth/me`, profileData);
      if (res.status === 200) {
        localStorage.setItem("user", JSON.stringify(res.data));
        dispatch({
          type: auth.LOGIN_SUCCESS,
          payload: {
            token: localStorage.getItem("token"),
            user: res.data,
          },
        });
      }
    } catch (err) {
      console.error("Failed to update profile:", err);
    }
  };
};

export const updatePreferences = (preferences) => {
  return async (dispatch) => {
    try {
      const res = await axios.put(`/auth/preferences`, preferences);
      if (res.status === 200) {
        const user = getStoredUser();
        user.preferences = res.data;
        localStorage.setItem("user", JSON.stringify(user));
      }
    } catch (err) {
      console.error("Failed to update preferences:", err);
    }
  };
};

export const refreshToken = () => {
  return async (dispatch) => {
    const refresh_token = localStorage.getItem("refresh_token");
    if (!refresh_token) {
      dispatch({ type: auth.LOGOUT_SUCCESS });
      return;
    }
    try {
      const res = await axios.post(`/auth/refresh`);
      if (res.status === 200) {
        const responseData = res.data.data || res.data;
        localStorage.setItem("token", responseData.access_token);
        dispatch({
          type: auth.LOGIN_SUCCESS,
          payload: {
            token: responseData.access_token,
            user: getStoredUser(),
          },
        });
      }
    } catch (err) {
      dispatch(signout());
    }
  };
};

export const processOnboarding = (step, data) => {
  return async (dispatch) => {
    const res = await axios.post(`/auth/onboarding`, { step, ...data });
    const responseData = res.data.data || res.data;
    
    if (res.status === 200) {
      const user = getStoredUser();
      if (step === 1) {
        user.firstName = data.firstName || user.firstName;
        user.lastName = data.lastName || user.lastName;
        user.phone = data.phone || user.phone;
      } else if (step === 2) {
        user.defaultAddress = data.defaultAddress || user.defaultAddress;
        user.city = data.city || user.city;
        user.zipCode = data.zipCode || user.zipCode;
      } else if (step === 3) {
        user.preferences = user.preferences || {};
        user.preferences.vegetarian = data.vegetarian !== undefined ? data.vegetarian : user.preferences.vegetarian;
        user.preferences.vegan = data.vegan !== undefined ? data.vegan : user.preferences.vegan;
        user.preferences.halal = data.halal !== undefined ? data.halal : user.preferences.halal;
        user.preferences.gluten_free = data.glutenFree !== undefined ? data.glutenFree : user.preferences.gluten_free;
      } else if (step === 4) {
        user.preferences = user.preferences || {};
        user.preferences.preferred_cuisines = data.cuisine || user.preferences.preferred_cuisines || [];
        user.preferences.spice_tolerance = data.spiceTolerance !== undefined ? data.spiceTolerance : user.preferences.spice_tolerance;
        user.preferences.budget_min = data.budgetMin !== undefined ? data.budgetMin : user.preferences.budget_min;
        user.preferences.budget_max = data.budgetMax !== undefined ? data.budgetMax : user.preferences.budget_max;
      }
      localStorage.setItem("user", JSON.stringify(user));
      localStorage.setItem("onboarding_required", responseData.onboarding_required);
      dispatch({
        type: auth.LOGIN_SUCCESS,
        payload: {
          token: localStorage.getItem("token"),
          user,
          onboarding_required: responseData.onboarding_required,
        },
      });
      return responseData;
    }
    throw new Error("Failed to process onboarding");
  };
};
