import React from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import AppRouter from "./AppRouter";
import { BrowserRouter as Router } from "react-router-dom";
import { Provider } from "react-redux";
import { store } from "./state/store.state";
import { ContextProvider } from "./context/context";

const container = document.getElementById("root");
const root = createRoot(container);

root.render(
  <React.StrictMode>
    <Router>
      <Provider store={store}>
        <ContextProvider>
          <AppRouter />
        </ContextProvider>
      </Provider>
    </Router>
  </React.StrictMode>
);
