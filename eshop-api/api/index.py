from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import pandas as pd

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health():
    return {"status": "ok", "message": "Pandas is loaded"}

@app.post("/")
async def get_metrics(data: dict):
    # Get values from JSON body
    regions = data.get("regions", [])
    threshold = data.get("threshold_ms", 0)
    
    # Path to file in same directory
    json_path = os.path.join(os.path.dirname(__file__), "q-vercel-latency.json")
    
    df = pd.read_json(json_path)
    df['region'] = df['region'].str.lower()
    
    results = {}
    for region in regions:
        r_name = region.lower()
        rdf = df[df['region'] == r_name]
        if not rdf.empty:
            results[r_name] = {
                "avg_latency": float(rdf['latency_ms'].mean()),
                "p95_latency": float(rdf['latency_ms'].quantile(0.95)),
                "avg_uptime": float(rdf['uptime_pct'].mean()),
                "breaches": int((rdf['latency_ms'] > threshold).sum())
            }
    return results