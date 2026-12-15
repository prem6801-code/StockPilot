import express from "express";
import cors from "cors";
import dotenv from "dotenv";
dotenv.config();

const app = express();
const port = Number(process.env.PORT || 4000);
const quantUrl = process.env.QUANT_ENGINE_URL || "http://localhost:8000";

app.use(cors({ origin: process.env.FRONTEND_ORIGIN || "http://localhost:5173" }));
app.use(express.json());

app.get("/health", (_req, res) => res.json({ status: "ok", service: "stockpilot-backend" }));

async function proxy(path, res) {
  try {
    const response = await fetch(`${quantUrl}${path}`, {
      headers: { accept: "application/json" },
      signal: AbortSignal.timeout(120000)
    });
    const body = await response.json();
    return res.status(response.status).json(body);
  } catch (error) {
    return res.status(502).json({ error: "Quant engine unavailable", message: error.message });
  }
}

app.get("/api/report", (req, res) =>
  proxy(`/api/v1/report${req.query.refresh === "true" ? "?refresh=true" : ""}`, res)
);
app.get("/api/universe", (_req, res) => proxy("/api/v1/universe", res));
app.get("/api/stocks/:symbol", (req, res) =>
  proxy(`/api/v1/stocks/${encodeURIComponent(req.params.symbol)}`, res)
);

app.listen(port, () => console.log(`StockPilot API listening on :${port}`));
