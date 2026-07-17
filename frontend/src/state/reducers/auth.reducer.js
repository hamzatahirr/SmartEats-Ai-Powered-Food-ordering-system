import { auth } from "../keys.js";

const getStoredUser = () => {
  try {
    const userStr = localStorage.getItem("user");
    if (!userStr || userStr === "undefined") return {};
    return JSON.parse(userStr);
  } catch {
    return {};
  }
};

const initState = {
  token: localStorage.getItem("token") || null,
  user: getStoredUser(),
  authenticated: !!localStorage.getItem("token"),
  authenticating: false,
  loading: false,
  error: null,
  message: "",
  onboarding_required: localStorage.getItem("onboarding_required") === "true",
  onboarding_steps: [],
};

export const reducer = (state = initState, action) => {
  switch (action.type) {
    case auth.LOGIN_REQUEST:
      state = {
        ...state,
        authenticating: true,
      };
      break;
    case auth.LOGIN_SUCCESS:
      state = {
        ...state,
        user: action.payload.user,
        token: action.payload.token,
        message: action.payload.message || "",
        authenticated: true,
        authenticating: false,
        onboarding_required: action.payload.onboarding_required || false,
        onboarding_steps: action.payload.onboarding_steps || [],
      };
      break;
    case auth.LOGOUT_REQUEST:
      state = {
        ...state,
        loading: true,
      };
      break;
    case auth.LOGOUT_SUCCESS:
      state = {
        ...initState,
        token: null,
        user: null,
        authenticated: false,
        message: action?.payload?.message || "",
      };
      break;
    case auth.LOGIN_FAILURE:
      state = {
        ...state,
        message: action.payload.message,
        loading: false,
        authenticated: false,
        authenticating: false,
      };
      break;
    case auth.SIGNUP_REQUEST:
      break;
    case auth.SIGNUP_SUCCESS:
      break;
    case auth.SIGNUP_FAILURE:
      state = {
        ...state,
        message: action.payload.message,
      };
      break;
    default:
      //do nothing
      break;
  }

  return state;
};
