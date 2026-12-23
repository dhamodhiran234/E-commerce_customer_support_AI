const log=document.getElementById("log"), f=document.getElementById("f"), q=document.getElementById("q");
let sid=null;
const add=(t,c="")=>{const d=document.createElement("div");d.className="m "+c;d.textContent=t;log.append(d);log.scrollTop=log.scrollHeight;return d};
f.onsubmit=async e=>{
  e.preventDefault();
  const message=q.value.trim(), btn=f.querySelector("button");
  if(!message||btn.disabled)return;
  add(message,"me");q.value="";btn.disabled=true;
  const wait=add("Checking…");
  try{
    const r=await fetch("/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message,session_id:sid})});
    const d=await r.json();
    sid=d.session_id||sid;
    wait.textContent=d.reply||(typeof d.detail==="string"?d.detail:"Please enter 1 to 1000 characters.");
  }catch{wait.textContent="Could not reach the server. Please try again."}
  btn.disabled=false;log.scrollTop=log.scrollHeight;
};
