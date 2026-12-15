export interface Stock {
  symbol: string;
  name: string;
  sector: string;
  price: number | null;
  change_pct: number | null;
  as_of: string;
  score: number;
  signal: string;
  indicators: {
    ema20: number | null;
    ema50: number | null;
    ema200: number | null;
    rsi14: number | null;
    macd: number | null;
    macd_signal: number | null;
    atr14: number | null;
    volume: number | null;
    average_volume20: number | null;
    volume_ratio: number | null;
  };
  reasons: string[];
  risks: string[];
  methodology: string;
}

export interface Report {
  generated_at: string;
  data_mode: string;
  constituent_count: number;
  successful_count: number;
  failed_count: number;
  items: Stock[];
  errors: { symbol: string; message: string }[];
  disclaimer: string;
}
