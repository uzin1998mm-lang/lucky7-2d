import os, json, time, urllib.parse
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
DATA_FILE = "lucky7_2d_v3.json"
TIMES = ("11:00 AM", "1:00 PM", "3:00 PM", "5:00 PM", "7:00 PM", "9:00 PM")
MM_TZ = timezone(timedelta(hours=6, minutes=30))

def today_str(): return datetime.now(MM_TZ).strftime("%Y/%m/%d")
def is_thursday(): return datetime.now(MM_TZ).weekday() == 3

def load_data():
    td = today_str()
    if not os.path.exists(DATA_FILE):
        d = {"date": td, "vals": ["", "", "", "", "", ""], "history": []}
        save_data(d); return d
    with open(DATA_FILE, "r") as f: d = json.load(f)
    d.setdefault("history", [])
    if d.get("date") != td and datetime.now(MM_TZ).hour >= 8:
        if any(d.get("vals", [])): d["history"] = ([{"date": d["date"], "vals": d["vals"]}] + d["history"])[:60]
        d["date"], d["vals"] = td, ["", "", "", "", "", ""]; save_data(d)
    return d

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

def get_public_state(data):
    if is_thursday(): return {"date": data["date"], "vals": ["Close Day"]*6, "rolling_idx": -1, "closed": True}
    now = datetime.now(MM_TZ)
    sec = now.hour * 3600 + now.minute * 60 + now.second
    if sec >= 81000 or sec < 28800:
        return {"date": data["date"], "vals": ["00"]*6, "rolling_idx": -1, "closed": False}
    lock_secs = (39590, 46790, 53990, 61190, 68390, 75590)
    pub_vals, rolling_idx = [], -1
    for i in range(6):
        if sec >= lock_secs[i] and data["vals"][i]: pub_vals.append(data["vals"][i])
        else:
            pub_vals.append("")
            if rolling_idx == -1 and (i == 0 or sec >= (lock_secs[i-1] + 1810)): rolling_idx = i
    return {"date": data["date"], "vals": pub_vals, "rolling_idx": rolling_idx, "closed": False}


FLAG = """<span style="font-size:24px;filter:drop-shadow(0 0 8px rgba(52,211,153,.5))"></span>"""

CSS = """<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'><style>*{box-sizing:border-box;-webkit-user-select:none;user-select:none}input{-webkit-user-select:text;user-select:text}html,body{position:fixed;inset:0;overflow-y:auto;overscroll-behavior:none;font-family:sans-serif;background:linear-gradient(160deg,#f0fdfa 0%,#bae6fd 45%,#7dd3fc 100%);color:#0f172a;margin:0;padding:32px 14px 20px;min-height:100vh}body::before{content:"7";position:fixed;inset:0;display:flex;align-items:center;justify-content:center;font-size:430px;font-weight:900;color:rgba(255,255,255,.68);-webkit-text-stroke:3px rgba(14,116,144,.32);filter:blur(1.5px);pointer-events:none;z-index:0}.wrap{position:relative;z-index:1;width:100%;max-width:460px;margin:auto}.top{display:flex;align-items:flex-start;justify-content:space-between;padding:4px 0 6px}.brand{display:flex;align-items:center;gap:8px;padding-top:2px}.brand h1{font-size:24px;font-weight:900;letter-spacing:1px;color:#fef08a;-webkit-text-stroke:1.4px #0e7490;paint-order:stroke fill;text-shadow:0 2px 0 #164e63,0 4px 10px rgba(14,116,144,.35);margin:0}.top-btns{display:flex;flex-direction:column;gap:6px;align-items:flex-end}.btn-h{background:rgba(255,255,255,.9);border:1.5px solid #06b6d4;color:#0e7490;padding:6px 12px;border-radius:12px;text-decoration:none;font-size:12px;font-weight:900;text-align:center;min-width:86px;cursor:pointer;box-shadow:0 4px 10px rgba(14,116,144,.15)}.big{text-align:center;font-size:98px;font-weight:900;color:#facc15;-webkit-text-stroke:2px #854d0e;paint-order:stroke fill;text-shadow:0 2px 0 #ca8a04,0 4px 0 #a16207,0 6px 0 #713f12,0 10px 18px rgba(113,63,18,.45);line-height:1.05;margin:6px 0 12px}.big-cls{font-size:46px;padding:18px 0}.upd{background:rgba(255,255,255,.9);border:1.5px solid #22d3ee;border-radius:30px;padding:8px 14px;text-align:center;font-size:13px;color:#0e7490;font-weight:bold;margin:0 auto 18px;max-width:350px;display:flex;align-items:center;justify-content:center;gap:7px;box-shadow:0 4px 12px rgba(14,116,144,.15)}.dot-r{width:9px;height:9px;background:#f43f5e;border-radius:50%;display:inline-block;box-shadow:0 0 8px #f43f5e}.chk-g{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;background:#10b981;color:#fff;border-radius:50%;font-size:12px;font-weight:900}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.slot{background:rgba(255,255,255,.78);backdrop-filter:blur(3px);border:1.5px solid #22d3ee;border-radius:18px;padding:16px 10px;text-align:center;box-shadow:0 8px 18px rgba(14,116,144,.16)}.sv{font-size:44px;font-weight:900;color:#facc15;-webkit-text-stroke:1.2px #854d0e;paint-order:stroke fill;text-shadow:0 1.5px 0 #ca8a04,0 3px 0 #854d0e,0 5px 10px rgba(113,63,18,.3);line-height:1.1;min-height:48px;display:flex;align-items:center;justify-content:center}.sv-cls{font-size:22px}.sl{height:1px;background:linear-gradient(to right,transparent,rgba(6,182,212,.45),transparent);margin:8px 14px}.st{font-size:15px;color:#0891b2;font-weight:900}.note{margin-top:16px;text-align:center;border:1.5px solid #22d3ee;border-radius:14px;padding:10px;font-size:13px;color:#0e7490;font-weight:900;background:rgba(255,255,255,.9);box-shadow:0 4px 12px rgba(14,116,144,.15)}.card{background:rgba(255,255,255,.95);border:1.5px solid #22d3ee;border-radius:18px;padding:16px;margin-top:10px;color:#0f172a}.h-card{background:rgba(255,255,255,.94);border:1.5px solid #22d3ee;border-radius:16px;padding:12px;margin-bottom:12px}.h-dt{color:#0e7490;font-weight:900;font-size:14px;margin-bottom:8px;display:flex;justify-content:space-between}.h-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.h-cell{background:#ecfeff;border:1px solid #67e8f9;border-radius:10px;padding:6px 4px;text-align:center}.h-t{font-size:10px;color:#0891b2;font-weight:bold}.h-v{font-size:18px;font-weight:900;color:#ca8a04;margin-top:2px}.toast{background:#d1fae5;border:1.5px solid #10b981;color:#065f46;padding:10px;border-radius:12px;text-align:center;font-weight:bold;margin-bottom:12px;font-size:14px}input,button.adm-btn{width:100%;padding:12px;margin:6px 0;border-radius:12px;border:1.5px solid #22d3ee;font-size:16px;background:#f0fdfa;color:#0f172a}button.adm-btn{background:linear-gradient(135deg,#06b6d4,#0891b2);color:#fff;font-weight:900;border:none;cursor:pointer}</style><script>document.addEventListener('touchmove',function(e){if(e.target.tagName!=='INPUT'&&!e.target.closest('.scroll-ok'))e.preventDefault();},{passive:false});</script>"""

class WebHandler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def html(self, h): self.send_response(200); self.send_header("Content-type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(h.encode())
    def redir(self, u): self.send_response(302); self.send_header("Location", u); self.end_headers()

    def do_GET(self):
        u, data = urllib.parse.urlparse(self.path), load_data()
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/api":
            self.send_response(200); self.send_header("Content-type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(get_public_state(data)).encode()); return
        if u.path == "/save" and q.get("pw", [""])[0] == ADMIN_PASS:
            data["vals"] = [q.get(f"v{i}", [""])[0].strip() for i in range(6)]
            save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}&ok=1"); return
        if u.path == "/history":
            pub = get_public_state(data)
            rows = ([] if pub.get("closed") else [{"date": pub["date"], "vals": pub["vals"]}]) + data["history"]
            cards = "".join([f"<div class='h-card'><div class='h-dt'><span>📅 {r['date']}</span><span style='font-size:11px;color:#6ee7b7'>LUCKY 7- 2D</span></div><div class='h-grid'>" + "".join([f"<div class='h-cell'><div class='h-t'>{TIMES[i]}</div><div class='h-v'>{r['vals'][i] or '--'}</div></div>" for i in range(6)]) + "</div></div>" for r in rows])
            self.html(f"<html><head><title>History - LUCKY 7- 2D</title>{CSS}</head><body class='scroll-ok' oncontextmenu='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>LUCKY 7- 2D</h1></div><a href='/' class='btn-h'> Back</a></div><div style='margin-top:8px'>{cards or '<div class=card style=text-align:center>မှတ်တမ်းမရှိသေးပါ</div>'}</div></div></body></html>"); return
        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><h2 style='text-align:center;color:#fde68a'>🔒 ADMIN LOGIN</h2><form action='/admin'><input type='password' name='pw' placeholder='Password'><button class='adm-btn'>ဝင်မည်</button></form></div></div></body></html>"); return
            msg = "<div id='tst' class='toast'> SAVED!</div><script>setTimeout(()=>{let t=document.getElementById('tst');if(t)t.style.display='none';history.replaceState(null,'','/admin?pw="+pw+"');},1000);</script>" if q.get("ok") else ""
            cls_note = "<div style='background:#7f1d1d;border:1px solid #ef4444;color:#fecaca;padding:8px;border-radius:8px;text-align:center;margin-bottom:10px;font-size:13px'>🚫 ယနေ့ ကြာသပတေးနေ့ ပိတ်ရက်ဖြစ်ပါသည်</div>" if is_thursday() else ""
            inp = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#6ee7b7'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='ကြိုထည့်နိုင်သည်'></div>" for i in range(6)])
            self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><div class='brand' style='justify-content:center;margin-bottom:10px'>{FLAG}<h1>LUCKY 7- 2D</h1></div>{msg}{cls_note}<p style='text-align:center;color:#fde68a;margin:0 0 10px;font-weight:bold'>📅 {data['date']} (Auto History)</p><form action='/save'><input type='hidden' name='pw' value='{pw}'><div>{inp}</div><button class='adm-btn'>✅ SAVE</button></form><p style='text-align:center;margin-top:14px'><a href='/' style='color:#fde68a;text-decoration:none;font-weight:bold'> Public စာမျက်နှာကြည့်ရန်</a></p></div></div></body></html>"); return

        pub = get_public_state(data)
        slots = "".join([f"<div class='slot'><div class='sv' id='s{i}'>—</div><div class='sl'></div><div class='st'>{TIMES[i]}</div></div>" for i in range(6)])
        self.html(f"<html><head><title>LUCKY 7- 2D</title>{CSS}</head><body oncontextmenu='return false' onselectstart='return false' ondragstart='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>LUCKY 7- 2D</h1></div><div class='top-btns'><a href='/history' class='btn-h'> History</a><button class='btn-h' id='sbtn' onclick='shareApp()'>📤 Share</button></div></div><div class='big' id='big'>00</div><div class='upd'>🕒 Updated = <span id='clk'></span> <span id='ind' class='dot-r'></span></div><div class='grid'>{slots}</div><div class='note'> ကြာသပတေးနေ့တိုင်းပိတ်ပါသည်</div></div><script>document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('copy',e=>e.preventDefault());function shareApp(){{let u=window.location.href;if(navigator.share)navigator.share({{title:'LUCKY 7- 2D',url:u}}).catch(()=>{{}});else if(navigator.clipboard){{navigator.clipboard.writeText(u);let b=document.getElementById('sbtn');b.innerText='✅ ';setTimeout(()=>b.innerText='📤 Share',1500);}}}}let st={json.dumps(pub)},step=0;function updTime(){{let n=new Date(),mm=new Date(n.getTime()+(n.getTimezoneOffset()*60000)+(3600000*6.5));let y=mm.getFullYear(),m=String(mm.getMonth()+1).padStart(2,'0'),d=String(mm.getDate()).padStart(2,'0'),hr=mm.getHours(),mn=String(mm.getMinutes()).padStart(2,'0'),sc=String(mm.getSeconds()).padStart(2,'0'),ap=hr>=12?'pm':'am',h12=hr%12||12;document.getElementById('clk').innerText=`${{y}}/${{m}}/${{d}} ${{h12}}:${{mn}}:${{sc}} ${{ap}}`;}}function tick(){{updTime();let big=document.getElementById('big'),ind=document.getElementById('ind');if(st.closed){{big.innerText='Close Day';big.className='big big-cls';ind.className='dot-r';ind.innerText='';for(let i=0;i<6;i++){{let el=document.getElementById('s'+i);el.innerText='Close Day';el.className='sv sv-cls';}}setTimeout(tick,2000);return;}}big.className='big';let r=String(Math.floor(Math.random()*100)).padStart(2,'0'),lf=-1;for(let i=0;i<6;i++){{if(st.vals[i])lf=i;let el=document.getElementById('s'+i);el.className='sv';el.innerText=st.vals[i]?st.vals[i]:(i===st.rolling_idx?r:'—');}}let isFixed=(st.rolling_idx===-1&&lf!==-1);let cur=st.rolling_idx!==-1?r:(lf!==-1?st.vals[lf]:'00');big.innerText=cur;if(isFixed){{ind.className='chk-g';ind.innerText='✓';}}else{{ind.className='dot-r';ind.innerText='';}}step^=1;setTimeout(tick,step?2000:3000);}}tick();setInterval(()=>{{fetch('/api').then(r=>r.json()).then(d=>{{st=d;}}).catch(()=>{{}});}},1500);</script></body></html>")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
