import React from "react";
import PropTypes from "prop-types";
import Box from "@mui/material/Box";
import { Button, Divider } from "@mui/material";
import { Link } from "react-router-dom";
import { useSelector } from "react-redux";

function Item(props) {
  const { sx, ...other } = props;
  return (
    <Box
      sx={{
        bgcolor: "primary.main",
        color: "white",
        p: 1,
        borderRadius: 1,
        textAlign: "center",
        fontSize: "1rem",
        fontWeight: "700",
        ...sx,
      }}
      {...other}
    />
  );
}

Item.propTypes = {
  sx: PropTypes.oneOfType([
    PropTypes.arrayOf(
      PropTypes.oneOfType([PropTypes.func, PropTypes.object, PropTypes.bool])
    ),
    PropTypes.func,
    PropTypes.object,
  ]),
};

function Body() {
  const auth = useSelector((state) => state.auth);
  return (
    <div className="body">
      <Box
        sx={{
          display: "flex",
          height: "60vh",
          minHeight: 400,
          background:
            "linear-gradient(135deg, rgba(13, 27, 42, 0.85) 0%, rgba(26, 115, 232, 0.6) 100%), url('https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=1920&q=80') center/cover no-repeat",
          backgroundRepeat: "no-repeat",
          backgroundSize: "cover",
          backgroundPosition: "50%",
        }}
        className="body__banner"
      >
        <Box
          sx={{
            flex: 1,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
          className="body__banner"
        >
          <div style={{ textAlign: "center", padding: "2rem" }}>
            <h1
              style={{
                fontSize: "3rem",
                fontWeight: 600,
                fontFamily: "Poppins, sans-serif",
                color: "#fff",
                marginBottom: "1rem",
              }}
            >
              What are you craving today?
            </h1>
            <p style={{ fontSize: "1.25rem", color: "rgba(255,255,255,0.9)", marginBottom: "2rem" }}>
              AI-powered recommendations just for you
            </p>
            
            {!auth.authenticated ? (
              <Box
                sx={{
                  display: "flex",
                  gap: 1,
                  justifyContent: "center",
                  flexWrap: "wrap",
                }}
                className="body__bannerbox"
              >
                <Link to="/signin" style={{ textDecoration: "none" }}>
                  <Button
                    style={{
                      border: "1px solid #fff",
                      color: "#fff",
                      minWidth: "140px",
                      padding: "0.75rem 1.75rem",
                      fontWeight: 500,
                    }}
                  >
                    Sign In
                  </Button>
                </Link>
                <Link to="/signup" style={{ textDecoration: "none" }}>
                  <Button 
                    variant="contained" 
                    style={{
                      backgroundColor: "#1A73E8",
                      color: "#fff",
                      minWidth: "140px",
                      padding: "0.75rem 1.75rem",
                      fontWeight: 500,
                    }}
                  >
                    Sign Up
                  </Button>
                </Link>
              </Box>
            ) : null}
          </div>
        </Box>
      </Box>
    </div>
  );
}

export default Body;
