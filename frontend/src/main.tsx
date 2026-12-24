import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "@lumen/ui/styles.css";
import "./app.css";
import { App } from "./App";
import { AuthProvider } from "./auth/AuthContext";
import { publicProfile } from "./lib/profile";

if (publicProfile.name) document.title = publicProfile.name;

const container = document.getElementById("root");
if (!container) throw new Error("Root element not found");

createRoot(container).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <App />
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
);
