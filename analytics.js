"use strict";
const ResearchAnalytics=(()=>{
 const sum=a=>a.reduce((x,y)=>x+y,0);
 const mean=a=>sum(a)/a.length;
 const covariance=(a,b)=>{let x=mean(a),y=mean(b);return sum(a.map((v,i)=>(v-x)*(b[i]-y)))/(a.length-1)};
 const sd=a=>Math.sqrt(Math.max(0,covariance(a,a)));
 const validWeights=(a)=>a.length>0&&a.every(x=>Number.isFinite(x)&&x>=0&&x<=100)&&Math.abs(sum(a)-100)<.005;
 function scenario(asset,shocks){
  switch(asset.group){
   case "US equity":return shocks.us;
   case "International equity":return shocks.intl;
   case "Fixed income":{
    const spread=["LQD","HYG"].includes(asset.ticker)?shocks.credit:0;
    return -asset.duration*(shocks.rate+spread)/100;
   }
   case "Crypto ETP":case "Spot crypto":return shocks.crypto;
   case "Gold trust":return shocks.gold;
   default:throw Error("Unclassified asset");
  }
 }
 function allocation(rows,assets,capital,costBps,shocks,limits){
  if(!Number.isFinite(capital)||capital<=0||!Number.isFinite(costBps)||costBps<0||!validWeights(rows.map(r=>r.current))||!validWeights(rows.map(r=>r.target)))throw Error("Enter positive portfolio value and valid current / target allocations, each totaling 100%.");
  const exposures={},currentExposures={},detail=[];let fee=0,feeCoverage=0,sec=0,secCoverage=0,duration=0,shock=0,gross=0,crypto=0,direct=0;
  rows.forEach(r=>{
   const a=assets.find(f=>f.ticker===r.ticker);if(!a)throw Error("Unknown ticker");
   let w=r.target/100,c=r.current/100,delta=r.target-r.current,trade=capital*delta/100,ret=scenario(a,shocks),contribution=w*ret;
   exposures[a.group]=(exposures[a.group]||0)+r.target;currentExposures[a.group]=(currentExposures[a.group]||0)+r.current;
   if(a.fee!=null){fee+=w*a.fee;feeCoverage+=r.target}
   if(a.yield!=null){sec+=w*a.yield;secCoverage+=r.target}
   if(a.duration!=null)duration+=w*a.duration;
   if(a.group==="Spot crypto"||a.group==="Crypto ETP")crypto+=r.target;
   if(a.group==="Spot crypto")direct+=r.target;
   shock+=contribution;gross+=Math.abs(trade);
   detail.push({...r,group:a.group,delta,trade,ret,contribution,pnl:capital*contribution/100});
  });
  const max=Math.max(...rows.map(r=>r.target)),liquid=rows.find(r=>r.ticker==="SGOV")?.target||0;
  let checks=[
   {name:"Combined digital asset exposure",actual:crypto,threshold:limits.crypto,pass:crypto<=limits.crypto,op:"≤"},
   {name:"Largest instrument weight",actual:max,threshold:limits.single,pass:max<=limits.single,op:"≤"},
   {name:"Treasury-bill sleeve (SGOV)",actual:liquid,threshold:limits.liquid,pass:liquid>=limits.liquid,op:"≥"},
   {name:"Direct digital asset eligibility",actual:direct,threshold:null,pass:limits.direct||direct===0,op:""}
  ];
  return {detail,exposures,currentExposures,fee,feeCoverage,sec,secCoverage,duration,crypto,direct,max,shock,gross,turnover:gross/(2*capital)*100,cost:gross*costBps/10000,checks};
 }
 function align(series,weekly=false){
  if(series.length<2)throw Error("Select at least two series.");
  let dates=[...series[0].keys()].filter(d=>series.every(s=>s.has(d)&&Number.isFinite(s.get(d))&&s.get(d)>0)).sort();
  if(weekly){let weeks=new Map();for(const d of dates){let x=new Date(d+"T12:00:00Z");x.setUTCDate(x.getUTCDate()+(7-x.getUTCDay())%7);weeks.set(x.toISOString().slice(0,10),d)}dates=[...weeks.values()]}
  if(dates.length<3)throw Error("Fewer than three common observations.");
  const close=series.map(s=>dates.map(d=>s.get(d)));
  const ret=close.map(v=>v.slice(1).map((p,i)=>p/v[i]-1));
  return {dates,close,ret};
 }
 function stats(returns,periods=252,rf=0){
  const m=mean(returns),s=sd(returns),periodRF=(1+rf/100)**(1/periods)-1;
  let value=1,peak=1,dd=0,curve=[100];
  returns.forEach(r=>{value*=1+r;peak=Math.max(peak,value);dd=Math.min(dd,value/peak-1);curve.push(value*100)});
  const sorted=[...returns].sort((a,b)=>a-b),nTail=Math.max(1,Math.ceil(sorted.length*.05));
  return {total:(value-1)*100,vol:s*Math.sqrt(periods)*100,sharpe:s? (m-periodRF)/s*Math.sqrt(periods):null,drawdown:dd*100,
   var95:returns.length>=40?Math.max(0,-sorted[nTail-1]*100):null,es95:returns.length>=40?Math.max(0,-mean(sorted.slice(0,nTail))*100):null,tailCount:nTail,curve};
 }
 function historical(series,weights,periods=252,rf=0,weekly=false){
  if(!validWeights(weights)||series.length!==weights.length)throw Error("Weights must align with series and total 100%.");
  const aligned=align(series,weekly),w=weights.map(x=>x/100),ret=aligned.ret[0].map((_,i)=>sum(aligned.ret.map((r,j)=>r[i]*w[j])));
  const st=stats(ret,periods,rf),variance=covariance(ret,ret),contrib=aligned.ret.map((r,i)=>variance>0?100*w[i]*covariance(r,ret)/variance:null);
  const corr=aligned.ret.map(a=>aligned.ret.map(b=>sd(a)&&sd(b)?covariance(a,b)/(sd(a)*sd(b)):null));
  return {...aligned,...st,contrib,corr,periods,retPortfolio:ret};
 }
 function relative(series,periods,rf,weekly){
  const aligned=align(series,weekly),[a,b]=aligned.ret,as=stats(a,periods,rf),bs=stats(b,periods,rf),active=a.map((x,i)=>x-b[i]),te=sd(active)*Math.sqrt(periods)*100,variance=covariance(b,b);
  return {...aligned,as,bs,tracking:te,beta:variance?covariance(a,b)/variance:null,correlation:sd(a)&&sd(b)?covariance(a,b)/sd(a)/sd(b):null,information:te?mean(active)*periods*100/te:null};
 }
 return {sum,validWeights,scenario,allocation,align,stats,historical,relative};
})();
if(typeof module!=="undefined")module.exports=ResearchAnalytics;
