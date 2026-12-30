"""Synthetic privacy-release diagnostics; no real records or release mechanism."""
from pathlib import Path
from collections import defaultdict
import json
import numpy as np

REGIONS=("District A","District B","District C","District D","District E","District F","District G","District H")
CATEGORIES=("Routine","Special","Complex")
SCENARIOS=("heterogeneous","homogeneous")
LEVELS=("fine","balanced","coarse")

def population(seed,scenario,n=6000):
    if scenario not in SCENARIOS:raise ValueError("Unknown scenario")
    rng=np.random.default_rng(seed)
    region=rng.choice(8,n,p=[.28,.22,.17,.12,.09,.065,.04,.015])
    age=np.clip(np.rint(rng.normal(42+region*1.2,14,n)),18,79).astype(int)
    tenure=np.minimum(np.maximum(0,np.rint(rng.normal(5+age/7,5,n))),age-18).astype(int)
    c=[]
    for a,r in zip(age,region):
        p=np.array([.60,.25,.15]) if a<50 else np.array([.35,.30,.35])
        if scenario=="homogeneous" and r>=5:p=np.array([.97,.02,.01])
        c.append(int(rng.choice(3,p=p)))
    return np.column_stack([region,age,tenure,c])

def generalize(row,level):
    region,age,tenure,_=map(int,row)
    if level=="fine":return (region,age,tenure)
    if level=="balanced":return (region,age//5*5,tenure//5*5)
    if level=="coarse":return (region//2,age//10*10,tenure//10*10)
    raise ValueError("Unknown level")

def distribution(arr):
    return np.bincount(arr,minlength=3)/len(arr) if len(arr) else None

def analyze(data,level,k=5,max_share=.8,rule="joint"):
    if level not in LEVELS or rule not in ("k_only","joint"):raise ValueError("Unknown policy")
    if not isinstance(k,int) or not 2<=k<=50 or not .34<=max_share<=1:raise ValueError("Invalid policy")
    data=np.asarray(data)
    if data.ndim!=2 or data.shape[1]!=4 or len(data)==0 or not np.issubdtype(data.dtype,np.integer):raise ValueError("Synthetic integer data required")
    if ((data[:,0]<0)|(data[:,0]>=8)|(data[:,1]<18)|(data[:,1]>79)|(data[:,2]<0)|(data[:,2]>61)|(data[:,3]<0)|(data[:,3]>=3)).any():raise ValueError("Invalid synthetic field")
    groups=defaultdict(list)
    for i,row in enumerate(data):groups[generalize(row,level)].append(i)
    kept=np.zeros(len(data),dtype=bool)
    low_k=dominant=joint_fail=0;class_count=0;max_retained=0.;min_retained=None;retained_dominant=0
    for indices in groups.values():
        size=len(indices);cat=data[indices,3]
        share=float(np.bincount(cat,minlength=3).max()/size)
        bad_k=size<k;bad_share=share>max_share
        low_k+=size*bad_k;dominant+=size*bad_share;joint_fail+=size*(bad_k or bad_share)
        if not bad_k and (rule=="k_only" or not bad_share):
            kept[indices]=True;class_count+=1;max_retained=max(max_retained,share)
            min_retained=size if min_retained is None else min(min_retained,size)
            retained_dominant+=size*bad_share
    n=len(data);cnt=int(kept.sum());before=distribution(data[:,3]);after=distribution(data[kept,3])
    regions=[]
    for id,label in enumerate(REGIONS):
        mask=data[:,0]==id;total=int(mask.sum());remain=int((mask&kept).sum())
        regions.append({"region":label,"total":total,"retained":remain,"retention":remain/total if total else None})
    rates=[r["retention"] for r in regions if r["retention"] is not None]
    widths={"fine":[1,1,1],"balanced":[1,5,5],"coarse":[2,10,10]}[level]
    # Weighted average normalized generalization width (retained rows); separate from suppression.
    resolution=float(np.mean([(widths[0]-1)/7,(widths[1]-1)/61,(widths[2]-1)/61]))
    return {"level":level,"rule":rule,"k":k,"max_share":max_share,"population":n,"groups":len(groups),
        "low_k_rate":low_k/n,"dominant_rate":dominant/n,"joint_fail_rate":joint_fail/n,
        "retained":cnt,"retention":cnt/n,"retained_classes":class_count,
        "retained_min_class":min_retained,"retained_max_share":max_retained if cnt else None,
        "retained_dominant_rate":retained_dominant/cnt if cnt else None,
        "category_tv":float(np.abs(before-after).sum()/2) if cnt else None,
        "before_distribution":before.tolist(),"after_distribution":after.tolist() if cnt else None,
        "resolution_loss":resolution if cnt else None,"regional_gap":max(rates)-min(rates),"regions":regions,
        "status":"HOLD" if not cnt else "DIAGNOSTIC ONLY"}

def review(seed,scenario,k,max_share):
    data=population(seed,scenario)
    return {"seed":seed,"scenario":scenario,"category_labels":list(CATEGORIES),
          "policies":[analyze(data,level,k,max_share,rule) for level in LEVELS for rule in ("k_only","joint")]}

def benchmark(repeats=16):
    result={}
    for s in SCENARIOS:
        vals=[review(seed,s,5,.8)["policies"] for seed in range(52000,52000+repeats)]
        result[s]={}
        for i,p in enumerate(vals[0]):
            row=[v[i] for v in vals]
            result[s][p["level"]+"_"+p["rule"]]={k:float(np.mean([x[k] for x in row if x[k] is not None])) if any(x[k] is not None for x in row) else None for k in ("retention","retained_dominant_rate","category_tv","regional_gap","low_k_rate","dominant_rate","resolution_loss")}
    return {"repeats":repeats,"seed_start":52000,"population":6000,"k":5,"max_share":.8,"scenarios":result}
if __name__=="__main__":
    Path(__file__).with_name("benchmark.json").write_text(json.dumps(benchmark(),indent=2)+"\n")
