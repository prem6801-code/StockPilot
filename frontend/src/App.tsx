import { useEffect, useMemo, useState } from "react";
import {
  Alert, Box, Button, Chip, CircularProgress, Dialog, DialogContent, DialogTitle,
  Divider, Grid, InputAdornment, LinearProgress, Paper, Stack, TextField, Typography
} from "@mui/material";
import SearchRoundedIcon from "@mui/icons-material/SearchRounded";
import RefreshRoundedIcon from "@mui/icons-material/RefreshRounded";
import ShowChartRoundedIcon from "@mui/icons-material/ShowChartRounded";
import { getReport } from "./api";
import type { Report, Stock } from "./types";

const money=(v:number|null)=>v==null?"—":v.toLocaleString("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2});
const fmt=(v:number|null)=>v==null?"—":v.toFixed(2);
const color=(s:string):"success"|"warning"|"error"|"default"=>s==="BUY_CANDIDATE"?"success":s==="WATCH"?"warning":s==="WEAK"?"error":"default";

function Metric({label,value,helper}:{label:string;value:string;helper:string}){
 return <Paper className="metric-card" elevation={0}><Typography variant="caption" color="text.secondary">{label}</Typography><Typography variant="h5" fontWeight={800} mt={.7}>{value}</Typography><Typography variant="caption" color="text.secondary">{helper}</Typography></Paper>;
}

function Detail({stock,onClose}:{stock:Stock|null;onClose:()=>void}){
 return <Dialog open={Boolean(stock)} onClose={onClose} fullWidth maxWidth="sm">
  {stock&&<>
   <DialogTitle><Stack direction="row" justifyContent="space-between" alignItems="center"><Box><Typography variant="h6" fontWeight={800}>{stock.name}</Typography><Typography variant="caption" color="text.secondary">{stock.symbol} · {stock.sector}</Typography></Box><Chip color={color(stock.signal)} label={stock.signal.replaceAll("_"," ")}/></Stack></DialogTitle>
   <DialogContent dividers>
    <Grid container spacing={2}>
     {[["Last close",money(stock.price)],["Day change",stock.change_pct==null?"—":stock.change_pct+"%"],["Screen score",stock.score+"/100"],["RSI (14)",fmt(stock.indicators.rsi14)],["EMA 20",money(stock.indicators.ema20)],["EMA 50",money(stock.indicators.ema50)],["EMA 200",money(stock.indicators.ema200)],["ATR (14)",money(stock.indicators.atr14)],["Volume ratio",fmt(stock.indicators.volume_ratio)]].map(([k,v])=><Grid item xs={6} key={k}><Typography variant="caption" color="text.secondary">{k}</Typography><Typography fontWeight={700}>{v}</Typography></Grid>)}
    </Grid>
    <Divider sx={{my:2}}/><Typography fontWeight={800} mb={1}>Positive factors</Typography>
    {stock.reasons.length?stock.reasons.map(x=><Typography variant="body2" key={x} mb={.7}>• {x}</Typography>):<Typography variant="body2" color="text.secondary">No positive factors confirmed.</Typography>}
    <Typography fontWeight={800} mt={2} mb={1}>Risks / missing confirmations</Typography>
    {stock.risks.map(x=><Typography variant="body2" key={x} mb={.7}>• {x}</Typography>)}
    <Typography display="block" variant="caption" color="text.secondary" mt={2}>{stock.methodology}</Typography>
   </DialogContent>
  </>}
 </Dialog>;
}

export default function App(){
 const [report,setReport]=useState<Report|null>(null);
 const [selected,setSelected]=useState<Stock|null>(null);
 const [search,setSearch]=useState("");
 const [loading,setLoading]=useState(true);
 const [refreshing,setRefreshing]=useState(false);
 const [error,setError]=useState("");
 async function load(refresh=false){
  refresh?setRefreshing(true):setLoading(true);setError("");
  try{setReport(await getReport(refresh));}
  catch(e:any){setError(e?.response?.data?.detail||e?.message||"Unable to load market report.");}
  finally{setLoading(false);setRefreshing(false);}
 }
 useEffect(()=>{void load();},[]);
 const filtered=useMemo(()=>{
  const q=search.trim().toLowerCase();
  return (report?.items||[]).filter(x=>!q||x.name.toLowerCase().includes(q)||x.symbol.toLowerCase().includes(q)||x.sector.toLowerCase().includes(q));
 },[report,search]);
 const candidates=report?.items.filter(x=>x.signal==="BUY_CANDIDATE").length||0;
 const watch=report?.items.filter(x=>x.signal==="WATCH").length||0;
 const avg=report?.items.length?Math.round(report.items.reduce((s,x)=>s+x.score,0)/report.items.length):0;
 return <Box className="app-shell">
  <Box className="topbar"><Stack direction="row" spacing={1.3} alignItems="center"><Box className="brand-mark"><ShowChartRoundedIcon/></Box><Box><Typography fontWeight={850}>StockPilot <span className="brand-ai">AI</span></Typography><Typography variant="caption" color="text.secondary">Daily market intelligence</Typography></Box></Stack>
   <Stack direction="row" spacing={1} alignItems="center"><Chip size="small" label="NIFTY 50 universe" variant="outlined"/><Button variant="contained" startIcon={refreshing?<CircularProgress size={15} color="inherit"/>:<RefreshRoundedIcon/>} disabled={loading||refreshing} onClick={()=>void load(true)}>Refresh data</Button></Stack>
  </Box>
  <Box className="content"><Box mb={3}><Typography variant="overline" color="primary.main" fontWeight={800}>DAILY RESEARCH · SWING TRADING</Typography><Typography variant="h4" fontWeight={850} letterSpacing="-.04em">Market overview</Typography><Typography color="text.secondary" mt={.6}>Daily-candle screening across NIFTY 50 constituents. No intraday feed.</Typography></Box>
   {error&&<Alert severity="error" sx={{mb:2}}>{error}</Alert>}
   {loading&&!report?<Paper className="loading-card"><CircularProgress/><Typography color="text.secondary">Fetching historical daily candles and calculating indicators for NIFTY 50…</Typography><Typography variant="caption" color="text.secondary">First load may take a little while.</Typography></Paper>:report&&<>
    <Grid container spacing={2} mb={3}><Grid item xs={12} sm={6} md={3}><Metric label="Stocks analysed" value={String(report.successful_count)} helper={`of ${report.constituent_count} constituents`}/></Grid><Grid item xs={12} sm={6} md={3}><Metric label="Buy candidates" value={String(candidates)} helper="Rule-based screening only"/></Grid><Grid item xs={12} sm={6} md={3}><Metric label="On watchlist" value={String(watch)} helper="Needs confirmation"/></Grid><Grid item xs={12} sm={6} md={3}><Metric label="Average score" value={avg+"/100"} helper="Not a probability of profit"/></Grid></Grid>
    <Paper className="report-banner" elevation={0}><Stack direction={{xs:"column",md:"row"}} justifyContent="space-between" alignItems={{md:"center"}} spacing={1}><Box><Typography fontWeight={800}>Daily screening report</Typography><Typography variant="caption" color="text.secondary">Generated {new Date(report.generated_at).toLocaleString("en-IN")} · each stock displays its latest candle date</Typography></Box><Chip size="small" label={report.data_mode.replaceAll("_"," ")}/></Stack></Paper>
    {report.failed_count>0&&<Alert severity="warning" sx={{mb:2}}>Data unavailable for {report.failed_count} constituents. See retrieval issues below.</Alert>}
    <Paper className="table-panel" elevation={0}><Stack direction={{xs:"column",sm:"row"}} justifyContent="space-between" alignItems={{sm:"center"}} spacing={2} p={2}><Box><Typography fontWeight={800}>Stock opportunities</Typography><Typography variant="caption" color="text.secondary">Ranked by transparent technical screening score</Typography></Box><TextField size="small" placeholder="Search stock or sector" value={search} onChange={e=>setSearch(e.target.value)} InputProps={{startAdornment:<InputAdornment position="start"><SearchRoundedIcon fontSize="small"/></InputAdornment>}}/></Stack><Divider/><Box className="table-scroll"><table className="stocks-table"><thead><tr><th>Company</th><th>Last close</th><th>Day change</th><th>RSI</th><th>EMA trend</th><th>Score</th><th>Signal</th></tr></thead><tbody>
     {filtered.map(stock=>{const trend=stock.indicators.ema50!=null&&stock.indicators.ema200!=null?(stock.indicators.ema50>stock.indicators.ema200?"Bullish":"Weak"):"—";return <tr key={stock.symbol} onClick={()=>setSelected(stock)}><td><strong>{stock.name}</strong><small>{stock.symbol} · {stock.sector} · {stock.as_of}</small></td><td>{money(stock.price)}</td><td className={stock.change_pct!=null&&stock.change_pct>=0?"positive":"negative"}>{stock.change_pct==null?"—":(stock.change_pct>0?"+":"")+stock.change_pct+"%"}</td><td>{fmt(stock.indicators.rsi14)}</td><td><span className={trend==="Bullish"?"positive":"muted"}>{trend}</span></td><td><Stack direction="row" spacing={1} alignItems="center"><Box width={48}><LinearProgress variant="determinate" value={stock.score}/></Box><strong>{stock.score}</strong></Stack></td><td><Chip size="small" color={color(stock.signal)} label={stock.signal.replaceAll("_"," ")}/></td></tr>;})}
    </tbody></table>{filtered.length===0&&<Typography textAlign="center" color="text.secondary" p={4}>No matching stocks found.</Typography>}</Box><Box p={1.5}><Typography variant="caption" color="text.secondary">Select any stock to inspect indicators, positive factors and risks.</Typography></Box></Paper>
    {report.errors.length>0&&<Paper className="table-panel" elevation={0} sx={{p:2,mt:2}}><Typography fontWeight={800} mb={1}>Data retrieval issues</Typography>{report.errors.map(x=><Typography key={x.symbol} variant="caption" display="block" color="text.secondary">{x.symbol}: {x.message}</Typography>)}</Paper>}
    <Alert severity="info" sx={{mt:2}}>{report.disclaimer} This POC does not yet include fundamentals, news, an LLM, backtesting, costs or order execution.</Alert>
   </>}
  </Box><Detail stock={selected} onClose={()=>setSelected(null)}/>
 </Box>;
}
