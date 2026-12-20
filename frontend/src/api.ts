import axios from "axios";
import type { Report, Stock } from "./types";

const api = axios.create({ baseURL: "/api", timeout: 610_000 });

export async function getReport(refresh = false): Promise<Report> {
  const response = await api.get<Report>("/report", {
    params: refresh ? { refresh: true } : undefined
  });
  return response.data;
}

export async function getStock(symbol: string): Promise<Stock> {
  const response = await api.get<Stock>(`/stocks/${encodeURIComponent(symbol)}`);
  return response.data;
}
