export interface Recommendation {
 score:number; decision:"BUY_CANDIDATE"|"WAIT"|"AVOID"; reasons:string[]; risks:string[];
 methodology:string; coverage_pct?:number;
}
export interface Fundamentals {
 revenue_growth:number|null; earnings_growth:number|null; return_on_equity:number|null;
 profit_margin:number|null; debt_to_equity:number|null; trailing_pe:number|null;
 [key:string]:unknown;
}
export interface Stock {
 symbol:string; name:string; sector:string; price:number|null; change_pct:number|null;
 as_of:string; score:number; signal:string;
 indicators:{ema20:number|null;ema50:number|null;ema200:number|null;rsi14:number|null;macd:number|null;
 macd_signal:number|null;atr14:number|null;volume:number|null;average_volume20:number|null;volume_ratio:number|null};
 reasons:string[]; risks:string[]; methodology:string;
 fundamentals?:Fundamentals; short_term?:Recommendation; long_term?:Recommendation;
}
export interface Report {
 generated_at:string; data_mode:string; constituent_count:number; successful_count:number;
 failed_count:number; saved_candles?:number; storage_enabled?:boolean; items:Stock[];
 errors:{symbol:string;message:string}[]; disclaimer:string;
}
