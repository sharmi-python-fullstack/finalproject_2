import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import { WebsiteContentProvider } from "./siteContent";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <WebsiteContentProvider><App /></WebsiteContentProvider>
  </StrictMode>,
);
