import React from "react";
import ReactDOM from "react-dom/client";
import { CssBaseline, ThemeProvider, createTheme } from "@mui/material";
import App from "./App";
import "./styles.css";

const theme = createTheme({
  palette: {
    mode: "light",
    primary: { main: "#315ee7", light: "#edf2ff", dark: "#2347b8" },
    secondary: { main: "#64748b" },
    success: { main: "#16845b" },
    warning: { main: "#b7791f" },
    error: { main: "#c2414b" },
    background: { default: "#f5f7fb", paper: "#ffffff" },
    text: { primary: "#172033", secondary: "#68758b" },
    divider: "#e8edf4"
  },
  typography: {
    fontFamily: 'Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    h4: { fontWeight: 800, letterSpacing: "-0.045em" },
    h5: { fontWeight: 750, letterSpacing: "-0.03em" },
    button: { textTransform: "none", fontWeight: 700 }
  },
  shape: { borderRadius: 14 },
  components: {
    MuiButton: { styleOverrides: { root: { borderRadius: 10, boxShadow: "none" } } },
    MuiPaper: { styleOverrides: { rounded: { borderRadius: 14 } } },
    MuiChip: { styleOverrides: { root: { fontWeight: 700 } } },
    MuiOutlinedInput: { styleOverrides: { root: { borderRadius: 10 } } }
  }
});

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <App />
    </ThemeProvider>
  </React.StrictMode>
);
