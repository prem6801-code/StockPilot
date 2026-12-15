import axios from "axios";
import type { Report } from "./types";
const api = axios.create({baseURL:"/api",timeout:130000});
export async function getReport(refresh=false):Promise<Report>{
  const response=await api.get<Report>("/report",{params:refresh?{refresh:true}:undefined});
  return response.data;
}
