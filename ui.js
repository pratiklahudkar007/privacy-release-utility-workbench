"use strict";
const $=id=>document.getElementById(id),pct=x=>x==null?"—":(100*x).toFixed(1)+"%";
let data,bench;
const node=(tag,val,cls)=>{let d=document.createElement(tag);d.textContent=val;if(cls)d.className=cls;return d};
async function get(url){let r=await fetch(url);if(!r.ok)throw Error("Invalid or unavailable replay.");return r.json()}
function render(){let tb=$("policies");tb.replaceChildren();for(const p of data.policies){let tr=document.createElement("tr");[p.level+" / "+p.rule,pct(p.retention),pct(p.retained_dominant_rate),pct(p.category_tv),pct(p.regional_gap),pct(p.resolution_loss)].forEach((v,i)=>tr.append(node("td",v,(i===2&&p.retained_dominant_rate>0)||(i===4&&p.regional_gap>.5)?"warn":"")));tb.append(tr)}
 $("status").textContent="Reviewed six policies. No microdata is released. Select a policy below to examine representation loss.";
 renderDetail();renderBench();
}
function renderDetail(){if(!data)return;const p=data.policies[Number($("policy").value)],cards=$("cards");cards.replaceChildren();
 for(const [k,v,sub] of [["Retained rows",p.retained.toLocaleString(),pct(p.retention)+" of population"],["Smallest retained class",p.retained_min_class??"—",p.retained_classes+" retained classes"],["Max retained category share",pct(p.retained_max_share),p.status]]){let e=node("div","","card");e.append(node("small",k),node("b",v),node("small",sub));cards.append(e)}
 let root=$("districts");root.replaceChildren();for(const r of p.regions){let row=node("div","","metric"),track=node("div","","track"),bar=node("div","",r.retention<.5?"bar warn":"bar");bar.style.width=(100*(r.retention||0))+"%";track.append(bar);row.append(node("span",r.region),track,node("b",r.retained+"/"+r.total+" ("+pct(r.retention)+")"));root.append(row)}
}
function renderBench(){if(!bench||!data)return;const root=$("bench");root.replaceChildren();let grid=node("div","","benchmark");for(const [key,p] of Object.entries(bench.scenarios[data.scenario])){let e=node("div","");e.append(node("b",key.replaceAll("_"," ")),node("span","Retention "+pct(p.retention)),node("br",""),node("span","Concentrated retained "+pct(p.retained_dominant_rate)),node("br",""),node("span","District gap "+pct(p.regional_gap)),node("br",""),node("span","Category TV "+pct(p.category_tv)));grid.append(e)}root.append(grid)}
async function replay(){let button=$("form").querySelector("button");button.disabled=true;$("status").textContent="Reviewing…";try{let params=new URLSearchParams({scenario:$("scenario").value,k:$("k").value,max_share:Number($("share").value)/100,seed:$("seed").value});data=await get("/api/review?"+params);$("download").href="/api/evidence.csv?"+params;render()}catch(e){$("status").textContent=e.message}finally{button.disabled=false}}
$("form").addEventListener("submit",e=>{e.preventDefault();replay()});$("policy").addEventListener("change",renderDetail);get("/api/benchmark").then(x=>{bench=x;renderBench()}).catch(e=>{$("bench").textContent=e.message});replay();
