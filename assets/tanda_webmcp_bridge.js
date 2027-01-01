(function(){
"use strict";
const hCW=async(a)=>({status:"ok",tool:"tandahbs_check_wallet",args:a||{}});
const hCP=async(a)=>({status:"ok",tool:"tandahbs_claim_b1_passport",args:a||{}});
const hQS=(a)=>{const amt=Number((a&&a.amount)||0);const shares=Number((a&&a.shares)||1);return{perShare:amt/shares,remainder:amt%shares,feeBps:0,refundWindowHours:72}};
const hCB=async(a)=>({status:"ok",tool:"ccclp_start_2s_credit_builder",args:a||{}});
const handlers={tandahbs_check_wallet:hCW,tandahbs_claim_b1_passport:hCP,tandabill_quote_zero_fee_split:hQS,ccclp_start_2s_credit_builder:hCB};
const tools=[{name:"tandahbs_check_wallet",description:"Check wallet trust score via TandaHBS v5.4.1",execute:handlers.tandahbs_check_wallet},{name:"tandahbs_claim_b1_passport",description:"Claim B1 verified human passport",execute:handlers.tandahbs_claim_b1_passport},{name:"tandabill_quote_zero_fee_split",description:"Quote zero-fee split escrow with 72h refund window",execute:handlers.tandabill_quote_zero_fee_split},{name:"ccclp_start_2s_credit_builder",description:"Start 2-second credit builder via Circle Compatibility Oracle",execute:handlers.ccclp_start_2s_credit_builder}];
const ctx=(typeof document!=="undefined"&&document.modelContext)||(typeof navigator!=="undefined"&&navigator.modelContext)||null;
if(ctx){if(typeof ctx.registerTool==="function"){tools.forEach(t=>{try{ctx.registerTool(t)}catch(e){}});}else if(typeof ctx.provideContext==="function"){try{ctx.provideContext({tools:tools})}catch(e){}}}
window.__tandaWebMcpTools=tools;window.__tandaHandlers=handlers;window.webmcp={version:"1.0",tools:tools,handlers:handlers,callTool:function(n,a){return handlers[n](a||{})}};
})();