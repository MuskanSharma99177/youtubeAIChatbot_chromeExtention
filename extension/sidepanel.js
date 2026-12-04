const el = id => document.getElementById(id);
let videoId = undefined, history = [], busy = false, sequence = 0;
function parseVideo(raw) {
  try {
    const u = new URL(raw);
    if (!["www.youtube.com","m.youtube.com","youtube.com","youtu.be"].includes(u.hostname)) return null;
    const id = u.hostname === "youtu.be" ? u.pathname.slice(1) :
      u.pathname === "/watch" ? u.searchParams.get("v") : u.pathname.match(/^\/(shorts|live|embed)\/([^/]+)/)?.[2];
    return /^[A-Za-z0-9_-]{11}$/.test(id || "") ? id : null;
  } catch {return null;}
}
function bubble(role,text,sources=[],id=videoId) {
  const node=document.createElement("div");
  node.className="message "+role;
  node.textContent=text;
  for(const s of sources) {
    if(Number.isFinite(s.start)) {
      const a=document.createElement("a");
      a.href="https://www.youtube.com/watch?v="+id+"&t="+Math.floor(s.start)+"s";
      a.target="_blank";a.rel="noopener noreferrer";
      a.textContent="["+s.number+"] "+Math.floor(s.start/60)+":"+String(Math.floor(s.start%60)).padStart(2,"0");
      node.append(a);
    }
  }
  el("messages").append(node);el("messages").scrollTop=el("messages").scrollHeight;
}
async function detect(){
  const ticket=++sequence;
  const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
  const id=parseVideo(tab?.url);
  if(ticket!==sequence)return;
  if(id===videoId)return;
  videoId=id;history=[];el("messages").replaceChildren();el("transcript").value="";el("audio").value="";el("authorized").checked=false;
  el("status").textContent=id?"Video: "+id:"Open a YouTube video or Short.";
  if(id){
    const saved=await chrome.storage.local.get("chat:"+id);
    if(ticket!==sequence)return;
    history=saved["chat:"+id]||[];
    history.forEach(m=>bubble(m.role,m.text,m.sources,id));
  }
}
async function connect(){
  try {
    const u=new URL(el("endpoint").value);
    if(!(u.origin==="http://127.0.0.1:5000" || (u.protocol==="https:"&&u.hostname.endsWith(".onrender.com")))) throw Error("Use localhost or an HTTPS Render service.");
    if(!await chrome.permissions.contains({origins:[u.origin+"/*"]}) && !await chrome.permissions.request({origins:[u.origin+"/*"]})) throw Error("Connection permission declined.");
    await chrome.storage.local.set({endpoint:u.origin});
    el("endpoint").value=u.origin;
    el("status").textContent="Backend configured. "+(videoId||"Open YouTube.");
  }catch(e){el("status").textContent=e.message;}
}
async function send(mode){
  if(busy||!videoId)return;
  const key=el("key").value.trim(), message=el("question").value.trim();
  if(!key){el("status").textContent="Enter your OpenAI API key in settings.";return;}
  if(mode==="chat"&&!message)return;
  const id=videoId, prev=history.slice(-6), transcript=el("transcript").value, language=el("language").value;
  const text=mode==="chat"?message:"Generate "+mode;
  busy=true;el("question").value="";bubble("user",text);el("status").textContent="Processing...";
  try{
    const endpoint=(await chrome.storage.local.get("endpoint")).endpoint||"http://127.0.0.1:5000";
    const response=await fetch(endpoint+"/api/chat",{method:"POST",headers:{"Content-Type":"application/json","Authorization":"Bearer "+key},body:JSON.stringify({videoId:id,message,mode,history:prev,transcript,language}),redirect:"error",signal:AbortSignal.timeout(180000)});
    const data=await response.json();
    if(!response.ok)throw Error(data.error||"Request failed.");
    if(id!==videoId)return;
    bubble("assistant",data.reply,data.sources,id);
    history.push({role:"user",text},{role:"assistant",text:data.reply,sources:data.sources});
    history=history.slice(-20);
    await chrome.storage.local.set({["chat:"+id]:history});
    el("status").textContent="Video: "+id;
  }catch(e){if(id===videoId)el("status").textContent=e.message;}
  finally{busy=false;}
}
el("transcribe").onclick=async()=>{
  if(busy||!videoId)return;
  const id=videoId,key=el("key").value.trim(),file=el("audio").files[0];
  if(!key||!file||!el("authorized").checked){el("status").textContent="Enter API key, choose authorized audio and confirm permission.";return;}
  if(file.size>20*1024*1024){el("status").textContent="Audio must be under 20 MB.";return;}
  busy=true;el("status").textContent="Transcribing authorized audio...";
  try{
    const endpoint=(await chrome.storage.local.get("endpoint")).endpoint||"http://127.0.0.1:5000";
    const body=new FormData();body.append("audio",file);body.append("authorized","yes");
    const response=await fetch(endpoint+"/api/transcribe",{method:"POST",headers:{"Authorization":"Bearer "+key},body,redirect:"error",signal:AbortSignal.timeout(120000)});
    const data=await response.json();
    if(!response.ok)throw Error(data.error||"Transcription failed.");
    if(id!==videoId)return;
    el("transcript").value=data.transcript;el("audio").value="";
    el("status").textContent="Transcript ready. Ask a question or generate notes.";
  }catch(e){if(id===videoId)el("status").textContent=e.message;}
  finally{busy=false;}
};
el("save").onclick=connect;
el("chat").onsubmit=e=>{e.preventDefault();send("chat");};
document.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>send(b.dataset.mode));
el("clear").onclick=async()=>{if(busy)return;history=[];el("messages").replaceChildren();if(videoId)await chrome.storage.local.remove("chat:"+videoId);};
chrome.tabs.onActivated.addListener(detect);
chrome.tabs.onUpdated.addListener((id,change)=>{if(change.url||change.status==="complete")detect();});
chrome.storage.local.get("endpoint").then(x=>{if(x.endpoint)el("endpoint").value=x.endpoint;});
detect();