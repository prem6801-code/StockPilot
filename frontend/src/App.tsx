import { useEffect, useMemo, useState } from "react";
import {
  Alert, Box, Button, Chip, CircularProgress, Dialog, DialogContent,
  DialogTitle, Divider, Grid, IconButton, InputAdornment, LinearProgress,
  Paper, Stack, TextField, Typography
} from "@mui/material";
import SearchRoundedIcon from "@mui/icons-material/SearchRounded";
import RefreshRoundedIcon from "@mui/icons-material/RefreshRounded";
import TrendingUpRoundedIcon from "@mui/icons-material/TrendingUpRounded";
import ShowChartRoundedIcon from "@mui/icons-material/ShowChartRounded";
import ErrorOutlineRoundedIcon from "@mui/icons-material/ErrorOutlineRounded";
import { getReport } from "./api";
import type { Report, Stock } from "./types";

const money = (value: number | null) =>
  value == null ? "—" : value.toLocaleString("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 });

const number = (value: number | null, digits = 2) =>
  value == null ? "—" : value.toFixed(digits);

function signalColor(signal: string): "success" | "warning" | "error" | "default" {
  if (signal === "BUY_CANDIDATE") return "success";
  if (signal === "WATCH") return "warning";
  if (signal === "WEAK") return "error";
  return "default";
}

function Metric({ label, value, helper }: { label: string; value: string; helper?: string }) {
  return (
    <Paper className="metric-card" elevation={0}>
      <Typography variant="caption" color="text.secondary">{label}</Typography>
      <Typography variant="h5" fontWeight={750} sx={{ mt: 0.7 }}>{value}</Typography>
      {helper && <Typography variant="caption" color="text.secondary">{helper}</Typography>}
    </Paper>
  );
}

function StockDetail({ stock, onClose }: { stock: Stock | null; onClose: () => void }) {
  return (
    <Dialog open={Boolean(stock)} onClose={onClose} fullWidth maxWidth="sm">
      {stock && <>
        <DialogTitle>
          <Stack direction="row" alignItems="center" justifyContent="space-between">
            <Box>
              <Typography variant="h6" fontWeight={750}>{stock.name}</Typography>
              <Typography color="text.secondary" variant="caption">{stock.symbol} · {stock.sector}</Typography>
            </Box>
            <Chip label={stock.signal.replaceAll("_", " ")} color={signalColor(stock.signal)} />
          </Stack>
        </DialogTitle>
        <DialogContent dividers>
          <Grid container spacing={2}>
            {[
              ["Last close", money(stock.price)],
              ["Daily change", stock.change_pct == null ? "—" : `${stock.change_pct}%`],
              ["Screen score", `${stock.score}/100`],
              ["RSI (14)", number(stock.indicators.rsi14)],
              ["EMA 20", money(stock.indicators.ema20)],
              ["EMA 50", money(stock.indicators.ema50)],
              ["EMA 200", money(stock.indicators.ema200)],
              ["ATR (14)", money(stock.indicators.atr14)],
              ["Volume ratio", number(stock.indicators.volume_ratio, 2)]
            ].map(([label, value]) => (
              <Grid item xs={6} key={label}>
                <Typography variant="caption" color="text.secondary">{label}</Typography>
                <Typography fontWeight={650}>{value}</Typography>
              </Grid>
            ))}
          </Grid>
          <Divider sx={{ my: 2 }} />
          <Typography fontWeight={700} mb={1}>Positive factors</Typography>
          {stock.reasons.length ? stock.reasons.map((reason) => <Typography key={reason} variant="body2" sx={{ mb: 0.8 }}>• {reason}</Typography>) : <Typography color="text.secondary" variant="body2">No positive factors confirmed.</Typography>}
          <Typography fontWeight={700} mt={2} mb={1}>Risks / missing confirmations</Typography>
          {stock.risks.map((risk) => <Typography key={risk} variant="body2" sx={{ mb: 0.8 }}>• {risk}</Typography>)}
          <Typography variant="caption" color="text.secondary" display="block" mt={2}>{stock.methodology}</Typography>
        </DialogContent>
      </>}
    </Dialog>
  );
}

export default function App() {
  const [report, setReport] = useState<Report | null>(null);
  const [selected, setSelected] = useState<Stock | null>(null);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  async function loadReport(refresh = false) {
    refresh ? setRefreshing(true) : setLoading(true);
    setError("");
    try {
      const data = await getReport(refresh);
      setReport(data);
    } catch (err: any) {
      setError(err?.response?.data?.detail || err?.message || "Unable to load market report.");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }

  useEffect(() => { void loadReport(); }, []);

  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return report?.items ?? [];
    return (report?.items ?? []).filter((stock) =>
      stock.name.toLowerCase().includes(query) ||
      stock.symbol.toLowerCase().includes(query) ||
      stock.sector.toLowerCase().includes(query)
    );
  }, [report, search]);

  const candidates = report?.items.filter((stock) => stock.signal === "BUY_CANDIDATE").length ?? 0;
  const watch = report?.items.filter((stock) => stock.signal === "WATCH").length ?? 0;
  const averageScore = report?.items.length
    ? Math.round(report.items.reduce((sum, stock) => sum + stock.score, 0) / report.items.length)
    : 0;

  return (
    <Box className="app-shell">
      <Box className="topbar">
        <Stack direction="row" alignItems="center" spacing={1.3}>
          <Box className="brand-mark"><ShowChartRoundedIcon /></Box>
          <Box>
            <Typography fontWeight={800} letterSpacing="-0.03em">StockPilot <span className="brand-ai">AI</span></Typography>
            <Typography variant="caption" color="text.secondary">Daily market intelligence</Typography>
          </Box>
        </Stack>
        <Stack direction="row" spacing={1} alignItems="center">
          <Chip size="small" label="NIFTY 50 universe" variant="outlined" />
          <Button
            variant="contained"
            startIcon={refreshing ? <CircularProgress size={15} color="inherit" /> : <RefreshRoundedIcon />}
            onClick={() => void loadReport(true)}
            disabled={loading || refreshing}
          >
            Refresh data
          </Button>
        </Stack>
      </Box>

      <Box className="content">
        <Box sx={{ mb: 3 }}>
          <Typography variant="overline" color="primary.main" fontWeight={700}>DAILY RESEARCH · SWING TRADING</Typography>
          <Typography variant="h4" fontWeight={800} letterSpacing="-0.04em">Market overview</Typography>
          <Typography color="text.secondary" sx={{ mt: 0.6 }}>
            A rule-based view of NIFTY 50 constituents using completed daily candles.
          </Typography>
        </Box>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
        {loading && !report ? (
          <Paper className="loading-card">
            <CircularProgress />
            <Typography color="text.secondary">Fetching daily market history and calculating indicators for the NIFTY 50…</Typography>
            <Typography variant="caption" color="text.secondary">The first load can take a little while.</Typography>
          </Paper>
        ) : report && <>
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={12} sm={6} md={3}><Metric label="Stocks analysed" value={String(report.successful_count)} helper={`of ${report.constituent_count} constituents`} /></Grid>
            <Grid item xs={12} sm={6} md={3}><Metric label="Buy candidates" value={String(candidates)} helper="Rule-based screening only" /></Grid>
            <Grid item xs={12} sm={6} md={3}><Metric label="On watchlist" value={String(watch)} helper="Needs additional confirmation" /></Grid>
            <Grid item xs={12} sm={6} md={3}><Metric label="Average score" value={`${averageScore}/100`} helper="Not a probability of profit" /></Grid>
          </Grid>

          <Paper className="report-banner" elevation={0}>
            <Stack direction={{ xs: "column", md: "row" }} alignItems={{ xs: "flex-start", md: "center" }} justifyContent="space-between" spacing={1}>
              <Box>
                <Typography fontWeight={750}>Daily screening report</Typography>
                <Typography variant="caption" color="text.secondary">
                  Generated {new Date(report.generated_at).toLocaleString("en-IN")} · Latest candle dates shown per stock
                </Typography>
              </Box>
              <Chip icon={<TrendingUpRoundedIcon />} label={report.data_mode.replaceAll("_", " ")} size="small" />
            </Stack>
          </Paper>

          {report.failed_count > 0 && <Alert severity="warning" sx={{ mb: 2 }}>
            Data was unavailable for {report.failed_count} constituents. Failed symbols are listed below the table.
          </Alert>}

          <Paper className="table-panel" elevation={0}>
            <Stack direction={{ xs: "column", sm: "row" }} alignItems={{ sm: "center" }} justifyContent="space-between" spacing={2} sx={{ p: 2 }}>
              <Box>
                <Typography fontWeight={750}>Stock opportunities</Typography>
                <Typography variant="caption" color="text.secondary">Ranked by transparent technical screening score</Typography>
              </Box>
              <TextField
                size="small"
                placeholder="Search stock or sector"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                InputProps={{ startAdornment: <InputAdornment position="start"><SearchRoundedIcon fontSize="small" /></InputAdornment> }}
              />
            </Stack>
            <Divider />
            <Box className="table-scroll">
              <table className="stocks-table">
                <thead>
                  <tr><th>Company</th><th>Last close</th><th>Day change</th><th>RSI</th><th>EMA trend</th><th>Score</th><th>Signal</th></tr>
                </thead>
                <tbody>
                  {filtered.map((stock) => {
                    const trend = stock.indicators.ema50 != null && stock.indicators.ema200 != null
                      ? stock.indicators.ema50 > stock.indicators.ema200 ? "Bullish" : "Weak"
                      : "—";
                    return (
                      <tr key={stock.symbol} onClick={() => setSelected(stock)}>
                        <td><strong>{stock.name}</strong><small>{stock.symbol} · {stock.sector}</small></td>
                        <td>{money(stock.price)}</td>
                        <td className={stock.change_pct != null && stock.change_pct >= 0 ? "positive" : "negative"}>
                          {stock.change_pct == null ? "—" : `${stock.change_pct > 0 ? "+" : ""}${stock.change_pct}%`}
                        </td>
                        <td>{number(stock.indicators.rsi14)}</td>
                        <td><span className={trend === "Bullish" ? "positive" : "muted"}>{trend}</span></td>
                        <td>
                          <Stack direction="row" alignItems="center" spacing={1}>
                            <Box sx={{ width: 48 }}><LinearProgress variant="determinate" value={stock.score} /></Box>
                            <strong>{stock.score}</strong>
                          </Stack>
                        </td>
                        <td><Chip size="small" color={signalColor(stock.signal)} label={stock.signal.replaceAll("_", " ")} /></td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
              {filtered.length === 0 && <Typography color="text.secondary" textAlign="center" p={4}>No matching stocks found.</Typography>}
            </Box>
            <Box sx={{ p: 1.5 }}><Typography variant="caption" color="text.secondary">Select a stock to inspect indicators, positive factors and risks.</Typography></Box>
          </Paper>

          {report.errors.length > 0 && (
            <Paper className="table-panel" elevation={0} sx={{ p: 2, mt: 2 }}>
              <Stack direction="row" alignItems="center" spacing={1} mb={1}>
                <ErrorOutlineRoundedIcon color="warning" />
                <Typography fontWeight={700}>Data retrieval issues</Typography>
              </Stack>
              {report.errors.map((item) => <Typography variant="caption" color="text.secondary" display="block" key={item.symbol}>{item.symbol}: {item.message}</Typography>)}
            </Paper>
          )}

          <Alert severity="info" sx={{ mt: 2 }}>{report.disclaimer} This POC does not yet include fundamentals, news, an LLM, backtesting, brokerage costs or order execution.</Alert>
        </>}
      </Box>
      <StockDetail stock={selected} onClose={() => setSelected(null)} />
    </Box>
  );
}
