from pathlib import Path
import csv,io,json
from typing import Literal
from fastapi import FastAPI,Query
from fastapi.responses import FileResponse,StreamingResponse
from release import review
BASE=Path(__file__).parent
app=FastAPI(title="Privacy Release Utility Workbench")
Scenario=Literal["heterogeneous","homogeneous"]
@app.get("/")
def home():return FileResponse(BASE/"index.html")
@app.get("/style.css")
def css():return FileResponse(BASE/"style.css",media_type="text/css")
@app.get("/ui.js")
def js():return FileResponse(BASE/"ui.js",media_type="text/javascript")
@app.get("/api/benchmark")
def bench():return json.loads((BASE/"benchmark.json").read_text())
@app.get("/api/review")
def replay(seed:int=Query(44,ge=0,le=2147483647),scenario:Scenario="homogeneous",k:int=Query(5,ge=2,le=50),max_share:float=Query(.8,ge=.34,le=1)):
    return review(seed,scenario,k,max_share)
@app.get("/api/evidence.csv")
def evidence(seed:int=Query(44,ge=0,le=2147483647),scenario:Scenario="homogeneous",k:int=Query(5,ge=2,le=50),max_share:float=Query(.8,ge=.34,le=1)):
    d=review(seed,scenario,k,max_share);out=io.StringIO();w=csv.writer(out)
    keys=["level","rule","population","retention","low_k_rate","dominant_rate","retained_dominant_rate","category_tv","regional_gap","resolution_loss","status"]
    w.writerow(["seed","scenario","k","max_share"]+keys)
    for p in d["policies"]:w.writerow([seed,scenario,k,max_share]+[p[x] for x in keys])
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=synthetic-release-policy-summary.csv"})
