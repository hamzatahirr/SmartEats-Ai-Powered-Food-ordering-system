import axios from "axios";
import { api } from "./urlConfig";
import { store } from "../state/store.state.js";
import { auth } from "../state/keys";

const axiosInstance = axios.create({
  baseURL: api,
  headers: {
    "Content-Type": "application/json",
  },
});

axiosInstance.interceptors.request.use(
  (req) => {
    const token = localStorage.getItem("token");
    if (token) {
      req.headers.Authorization = `Bearer ${token}`;
    }
    return req;
  },
  (error) => {
    return Promise.reject(error);
  }
);

axiosInstance.interceptors.response.use(
  (res) => {
    return res;
  },
  async (error) => {
    const originalRequest = error.config;
    const status = error.response?.status;

    if (status === 401) {
      const refreshToken = localStorage.getItem("refresh_token");
      
      if (refreshToken && !originalRequest._retry) {
        originalRequest._retry = true;
        
        try {
          const res = await axios.post(`${api}/auth/refresh`, {}, {
            headers: { Authorization: `Bearer ${refreshToken}` }
          });
          
          if (res.status === 200) {
            const responseData = res.data.data || res.data;
            localStorage.setItem("token", responseData.access_token);
            originalRequest.headers.Authorization = `Bearer ${responseData.access_token}`;
            return axiosInstance(originalRequest);
          }
        } catch (refreshError) {
          localStorage.clear();
          store.dispatch({ type: auth.LOGOUT_SUCCESS });
          window.location.href = "/signin";
          return Promise.reject(refreshError);
        }
      }
      
      localStorage.clear();
      store.dispatch({ type: auth.LOGOUT_SUCCESS });
      window.location.href = "/signin";
    } else if (status === 403) {
      console.error("Access forbidden");
    }
    
    return Promise.reject(error);
  }
);

export default axiosInstance;
