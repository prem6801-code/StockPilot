import express from "express";
import cors from "cors";
import dotenv from "dotenv";

dotenv.config();

const app = express();
const PORT = Number(process.env.PORT || 4000);
const QUANT_ENGINE_URL = process.env.QUANT_ENGINE_URL || "http://localhost:8000";

app.use(cors({
  origin: process.env.FRONTEND_ORIGIN || "http://localhost:5173"
}));
app.use(express.json());

app.get("/health", (_req, res) => {
  res.json({ status: "ok", service: "stockpilot-backend" });
});

async function proxyQuant(path, res) {
  try {
    const response = await fetch(`${QUANT_ENGINE_URL}${path}`, {
      headers: { accept: "application/json" },
      signal: AbortSignal.timeout(120_000)
    });
    const body = await response.json();
    res.status(response.status).json(body);
  } catch (error) {
    res.status(502).json({
      error: "Quant engine unavailable",
      message: error.message
    });
  }
}

app.get("/api/report", (req, res) => {
  const refresh = req.query.refresh === "true";
  return proxyQuant(`/api/v1/report${refresh ? "?refresh=true" : ""}`, res);
});

app.get("/api/universe", (_req, res) => proxyQuant("/api/v1/universe", res));

app.get("/api/stocks/:symbol", (req, res) => {
  const symbol = encodeURIComponent(req.params.symbol);
  return proxyQuant(`/api/v1/stocks/${symbol}`, res);
});

app.listen(PORT, () => {
  console.log(`StockPilot backend running on http://localhost:${PORT}`);
});
