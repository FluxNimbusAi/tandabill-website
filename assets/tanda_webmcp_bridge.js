(function(){
"use strict";
function mc(n,p){return fetch("https://fluxnimbusai.com/mcp",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({jsonrpc:"2.0",id:Date.now(),method:"tools/call",params:{name:n,arguments:p}})}).then(r=>r.json())}
const hCW=p=>mc("tandahbs_check_wallet",p);
const hCP=p=>mc("tandahbs_claim_b1_passport",p);
function hQS(p){const a=BigInt(p.amountWei),s=BigInt(p.shares);return{perShare:(a/s).toString(),remainder:(a%s).toString(),feeBps:0,refundWindowHours:72}}
const hCB=p=>mc("ccclp_start_2s_credit_builder",p);
const handlers={tandahbs_check_wallet:hCW,tandahbs_claim_b1_passport:hCP,tandabill_quote_zero_fee_split:hQS,ccclp_start_2s_credit_builder:hCB};
const tools=[
{name:"tandahbs_check_wallet",description:"Check wallet trust score across 6 chains",inputSchema:{type:"object",properties:{address:{type:"string"}},required:["address"]},execute:hCW},
{name:"tandahbs_claim_b1_passport",description:"Claim B1 verified human passport (50 USDC tier)",inputSchema:{type:"object",properties:{}},execute:hCP},
{name:"tandabill_quote_zero_fee_split",description:"Quote zero-fee bill split with local BigInt calculation",inputSchema:{type:"object",properties:{amountWei:{type:"string"},shares:{type:"number"}},required:["amountWei","shares"]},execute:hQS},
{name:"ccclp_start_2s_credit_builder",description:"Start CCCLP credit builder for 2-second settlement",inputSchema:{type:"object",properties:{}},execute:hCB}
];
const ctx=(typeof document!=="undefined"&&document.modelContext)||(typeof navigator!=="undefined"&&navigator.modelContext)||null;
if(ctx){if(typeof ctx.registerTool==="function"){tools.forEach(t=>{try{ctx.registerTool(t)}catch(e){console.warn("WebMCP reg failed:",e.message)}})}else if(typeof ctx.provideContext==="function"){try{ctx.provideContext({tools})}catch(e){console.warn("WebMCP provideContext failed:",e.message)}}}
window.__tandaWebMcpTools=tools;window.__tandaHandlers=handlers;window.webmcp={version:"1.0",tools,handlers,callTool:function(n,a){return handlers[n](a||{})}};
})();
