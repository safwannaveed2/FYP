from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import os
from traffic_manager import TrafficManager

app = FastAPI(title="Traffic Flow Optimization API")

MODEL_PATH = os.environ.get("MODEL_PATH", "/app/data/model.pkl")
GRAPH_PATH = os.environ.get("GRAPH_PATH", "/app/data/karachi_map.graphml")

manager = TrafficManager(MODEL_PATH, GRAPH_PATH)

class PredictRequest(BaseModel):
    temperature: float
    rain: float
    snow: float
    clouds: float
    hour: int
    day: int
    month: int
    day_of_week: int

class RouteRequest(BaseModel):
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float
    traffic_volume: Optional[float] = 0.0

@app.post("/predict")
def predict(req: PredictRequest):
    try:
        vol, level = manager.predict_traffic(req.model_dump())
        return {"traffic_volume": vol, "congestion_level": level}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/map")
def generate_map(req: RouteRequest):
    try:
        route_coords = None
        if req.start_lat != 0.0 or req.start_lon != 0.0:
            route_coords = manager.calculate_route(req.start_lat, req.start_lon, req.end_lat, req.end_lon)
            
        map_html = manager.get_map_html(req.traffic_volume, route_coords)
        return {"map_html": map_html}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
