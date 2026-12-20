import { useEffect, useMemo, useState } from "react";
import { Alert, Box, Button, Chip, CircularProgress, Dialog, DialogContent, DialogTitle, Divider, Grid, InputAdornment, Paper, Stack, TextField, Typography } from "@mui/material";
import SearchRoundedIcon from "@mui/icons-material/SearchRounded";
import RefreshRoundedIcon from "@mui/icons-material/RefreshRounded";
import ShowChartRoundedIcon from "@mui/icons-material/ShowChartRounded";
import { getReport } from "./api";
import type { Report, Stock } from "./types";

const money=(v:number|null)=>v==null?"—":v.toLocaleString("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2});
const fmt=(v:number|null)=>v==null?"—":v.toFixed(2);
const chipColor=(s:string):"success"|"warning"|"error"|"default"=>s==="BUY_CANDIDATE"?"success":s==="WAIT"||s==="WATCH"?"warning":s==="AVOID"||s==="WEAK"?"error":"default";
function Metric({label,value,helper}:{label:string;value:string;helper:string}){
 return <Paper className="metric-card" elevation={0}><Typography variant="caption" color="text.secondary">{label}</Typography><Typography variant="h5" fontWeight={800} mt={.7}>{value}</Typography><Typography variant="caption" color="text.secondary">{helper}</Typography></Paper>;
}
function Detail({stock,onClose}:{stock:Stock|null;onClose:()=>void}){
 return <Dialog open={Boolean(stock)} onClose={onClose} fullWidth maxWidth="sm">{stock&&<>
  <DialogTitle><Stack direction="row" justifyContent="space-between" alignItems="center"><Box><Typography variant="h6" fontWeight={800}>{stock.name}</Typography><Typography variant="caption" color="text.secondary">{stock.symbol} · {stock.sector}</Typography></Box><Chip color={chipColor(stock.signal)} label={stock.signal.replaceAll("_"," ")}/></Stack></DialogTitle>
  <DialogContent dividers><Grid container spacing={2}>
   {[[ "Last close",money(stock.price) ],[ "Daily change",stock.change_pct==null?"—":stock.change_pct+"%" ],[ "Score",stock.score+"/100" ],[ "RSI 14",fmt(stock.indicators.rsi14) ],[ "EMA 20",money(stock.indicators.ema20) ],[ "EMA 50",money(stock.indicators.ema50) ],[ "EMA 200",money(stock.indicators.ema200) ],[ "ATR 14",money(stock.indicators.atr14) ],[ "Volume ratio",fmt(stock.indicators.volume_ratio) ]].map(([k,v])=><Grid item xs={6} key={k}><Typography variant="caption" color="text.secondary">{k}</Typography><Typography fontWeight={700}>{v}</Typography></Grid>)}
  </Grid><Divider sx={{my:2}}/><Typography fontWeight={800} mb={1}>Positive factors</Typography>
  {stock.reasons.length?stock.reasons.map(x=><Typography variant="body2" key={x} mb={.7}>• {x}</Typography>):<Typography variant="body2" color="text.secondary">No positive factors confirmed.</Typography>}
  <Typography fontWeight={800} mt={2} mb={1}>Risks / missing confirmations</Typography>{stock.risks.map(x=><Typography variant="body2" key={x} mb={.7}>• {x}</Typography>)}
  <Typography display="block" variant="caption" color="text.secondary" mt={2}>{stock.methodology}</Typography></DialogContent>
 </>}</Dialog>;
}
export default function App(){
 const [report,setReport]=useState<Report|null>(null),[selected,setSelected]=useState<Stock|null>(null);
 const [search,setSearch]=useState(""),[loading,setLoading]=useState(true),[refreshing,setRefreshing]=useState(false),[error,setError]=useState("");
 async function load(refresh=false){refresh?setRefreshing(true):setLoading(true);setError("");try{setReport(await getReport(refresh));}catch(e:any){setError(e?.response?.data?.detail||e?.message||"Unable to load report.");}finally{setLoading(false);setRefreshing(false);}}
 useEffect(()=>{void load();},[]);
 const rows=useMemo(()=>{const q=search.trim().toLowerCase();return (report?.items||[]).filter(s=>!q||s.name.toLowerCase().includes(q)||s.symbol.toLowerCase().includes(q)||s.sector.toLowerCase().includes(q));},[report,search]);
 const buys=report?.items.filter(s=>s.short_term?.decision==="BUY_CANDIDATE").length||0,watch=report?.items.filter(s=>s.short_term?.decision==="WAIT").length||0;
 const average=report?.items.length?Math.round(report.items.reduce((n,s)=>n+s.score,0)/report.items.length):0;
 return <Box className="app-shell">
  <Box className="topbar"><Stack direction="row" spacing={1.3} alignItems="center"><Box className="brand-mark"><ShowChartRoundedIcon/></Box><Box><Typography fontWeight={850}>StockPilot <span className="brand-ai">AI</span></Typography><Typography variant="caption" color="text.secondary">Daily market intelligence</Typography></Box></Stack>
   <Stack direction="row" spacing={1} alignItems="center"><Chip size="small" label="NIFTY 500 universe" variant="outlined"/><Button variant="contained" startIcon={refreshing?<CircularProgress size={15} color="inherit"/>:<RefreshRoundedIcon/>} disabled={loading||refreshing} onClick={()=>void load(true)}>Refresh data</Button></Stack></Box>
  <Box className="content"><Box mb={3}><Typography variant="overline" color="primary.main" fontWeight={800}>DAILY RESEARCH · SHORT + LONG TERM</Typography><Typography variant="h4" fontWeight={850} letterSpacing="-.04em">Market overview</Typography><Typography color="text.secondary" mt={.6}>Daily-candle screening across NIFTY 500 constituents. No intraday feed.</Typography></Box>
   {error&&<Alert severity="error" sx={{mb:2}}>{error}</Alert>}
   {loading&&!report?<Paper className="loading-card"><CircularProgress/><Typography color="text.secondary">Fetching historical daily candles and calculating indicators for NIFTY 500…</Typography><Typography variant="caption" color="text.secondary">First load may take a little while.</Typography></Paper>:report&&<>
    <Grid container spacing={2} mb={3}><Grid item xs={12} sm={6} md={3}><Metric label="Stocks analysed" value={String(report.successful_count)} helper={`of ${report.constituent_count} constituents`}/></Grid><Grid item xs={12} sm={6} md={3}><Metric label="Buy candidates" value={String(buys)} helper="Rule-based screening"/></Grid><Grid item xs={12} sm={6} md={3}><Metric label="On watchlist" value={String(watch)} helper="Needs confirmation"/></Grid><Grid item xs={12} sm={6} md={3}><Metric label="Average score" value={average+"/100"} helper="Not a probability of profit"/></Grid></Grid>
    <Paper className="report-banner" elevation={0}><Stack direction={{xs:"column",md:"row"}} justifyContent="space-between" alignItems={{md:"center"}} spacing={1}><Box><Typography fontWeight={800}>Daily screening report</Typography><Typography variant="caption" color="text.secondary">Generated {new Date(report.generated_at).toLocaleString("en-IN")} · latest candle date per stock</Typography></Box><Chip size="small" label={report.data_mode.replaceAll("_"," ")}/></Stack></Paper>
    {report.failed_count>0&&<Alert severity="warning" sx={{mb:2}}>Data unavailable for {report.failed_count} constituents. Retrieval issues are listed below.</Alert>}
    <Paper className="table-panel" elevation={0}><Stack direction={{xs:"column",sm:"row"}} justifyContent="space-between" alignItems={{sm:"center"}} spacing={2} p={2}><Box><Typography fontWeight={800}>Stock opportunities</Typography><Typography variant="caption" color="text.secondary">Separate short-term and long-term screening decisions</Typography></Box><TextField size="small" placeholder="Search stock or sector" value={search} onChange={e=>setSearch(e.target.value)} InputProps={{startAdornment:<InputAdornment position="start"><SearchRoundedIcon fontSize="small"/></InputAdornment>}}/></Stack><Divider/><Box className="table-scroll"><table className="stocks-table"><thead><tr><th>Company</th><th>Last close</th><th>Day change</th><th>RSI</th><th>EMA trend</th><th>Short-term</th><th>Long-term</th></tr></thead><tbody>
    {rows.map(s=>{const trend=s.indicators.ema50!=null&&s.indicators.ema200!=null?(s.indicators.ema50>s.indicators.ema200?"Bullish":"Weak"):"—";return <tr key={s.symbol} onClick={()=>setSelected(s)}><td><strong>{s.name}</strong><small>{s.symbol} · {s.sector} · {s.as_of}</small></td><td>{money(s.price)}</td><td className={s.change_pct!=null&&s.change_pct>=0?"positive":"negative"}>{s.change_pct==null?"—":(s.change_pct>0?"+":"")+s.change_pct+"%"}</td><td>{fmt(s.indicators.rsi14)}</td><td><span className={trend==="Bullish"?"positive":"muted"}>{trend}</span></td><td><Stack spacing={.5}><Chip size="small" color={chipColor(s.short_term?.decision||s.signal)} label={(s.short_term?.decision||s.signal).replaceAll("_"," ")}/><Typography variant="caption" color="text.secondary">{s.short_term?.score??s.score}/100</Typography></Stack></td><td><Stack spacing={.5}><Chip size="small" color={chipColor(s.long_term?.decision||"")} label={(s.long_term?.decision||"DATA INSUFFICIENT").replaceAll("_"," ")}/><Typography variant="caption" color="text.secondary">{s.long_term?.score??"—"}/100 · {s.long_term?.coverage_pct??0}% data</Typography></Stack></td></tr>;})}
    </tbody></table>{rows.length===0&&<Typography textAlign="center" color="text.secondary" p={4}>No matching stocks found.</Typography>}</Box><Box p={1.5}><Typography variant="caption" color="text.secondary">Select a stock to inspect its indicators, positive factors and risks.</Typography></Box></Paper>
    {report.errors.length>0&&<Paper className="table-panel" elevation={0} sx={{p:2,mt:2}}><Typography fontWeight={800} mb={1}>Data retrieval issues</Typography>{report.errors.map(e=><Typography key={e.symbol} variant="caption" display="block" color="text.secondary">{e.symbol}: {e.message}</Typography>)}</Paper>}
    <Alert severity="info" sx={{mt:2}}>{report.disclaimer} Fundamental coverage depends on provider availability. AI research, backtesting, transaction-cost modelling and order execution are not included.</Alert>
   </>}
  </Box><Detail stock={selected} onClose={()=>setSelected(null)}/>
 </Box>;
}
