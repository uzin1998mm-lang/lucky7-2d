import os, json, time, urllib.parse, urllib.request, threading
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
DATA_FILE = "tg7_2d_v1.json"
TIMES = ("10:00 AM", "2:00 PM", "6:00 PM", "10:00 PM")
MM_TZ = timezone(timedelta(hours=6, minutes=30))

def today_str(): return datetime.now(MM_TZ).strftime("%Y/%m/%d")
def is_tuesday(): return datetime.now(MM_TZ).weekday() == 1

def load_data():
    td = today_str()
    if not os.path.exists(DATA_FILE):
        d = {"date": td, "vals": ["", "", "", ""], "history": []}
        save_data(d); return d
    with open(DATA_FILE, "r") as f: d = json.load(f)
    d.setdefault("history", [])
    if len(d.get("vals", [])) != 4:
        d["vals"] = ["", "", "", ""]
    if d.get("date") != td:
        if any(d.get("vals", [])): d["history"] = ([{"date": d["date"], "vals": d["vals"]}] + d["history"])[:60]
        d["date"], d["vals"] = td, ["", "", "", ""]; save_data(d)
    return d

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

def get_public_state(data):
    if is_tuesday(): return {"date": data["date"], "vals": ["Close Day"]*4, "rolling_idx": -1, "closed": True}
    now = datetime.now(MM_TZ)
    sec = now.hour * 3600 + now.minute * 60 + now.second
    lock_secs = (35990, 50390, 64790, 79190)
    pub_vals, rolling_idx = [], -1
    for i in range(4):
        if sec >= lock_secs[i] and data["vals"][i]: pub_vals.append(data["vals"][i])
        else:
            pub_vals.append("")
            if rolling_idx == -1: rolling_idx = i
    return {"date": data["date"], "vals": pub_vals, "rolling_idx": rolling_idx, "closed": False}

def keep_alive():
    port = os.environ.get("PORT", "10000")
    url = os.environ.get("RENDER_EXTERNAL_URL", f"http://127.0.0.1:{port}")
    while True:
        time.sleep(600)
        try: urllib.request.urlopen(url, timeout=10)
        except Exception: pass

FLAG = """<span style="font-size:24px;filter:drop-shadow(0 0 8px rgba(255,255,255,.5))"></span>"""

CSS = """<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'><style>
*{box-sizing:border-box;-webkit-user-select:none;user-select:none}
input{-webkit-user-select:text;user-select:text;width:100%;padding:10px;border-radius:8px;border:1px solid #34d399;background:#064e3b;color:#ffffff;font-size:15px;margin-top:4px;outline:none}
html,body{position:fixed;inset:0;overflow-y:auto;overscroll-behavior:none;font-family:sans-serif;background:linear-gradient(160deg,#064e3b 0%,#059669 50%,#10b981 100%);color:#ffffff;margin:0;padding:28px 14px 20px;min-height:100vh}
body::before{content:"7";position:fixed;inset:0;display:flex;align-items:center;justify-content:center;font-size:430px;font-weight:900;color:rgba(255,255,255,.12);-webkit-text-stroke:3px rgba(255,255,255,.18);filter:blur(1.5px);pointer-events:none;z-index:0}
.wrap{position:relative;z-index:1;width:100%;max-width:460px;margin:auto}
.top{display:flex;align-items:flex-start;justify-content:space-between;padding:4px 0 6px}
.brand{display:flex;align-items:center;gap:8px;padding-top:2px}
.brand h1{font-size:26px;font-weight:900;letter-spacing:1.5px;color:#ffffff;-webkit-text-stroke:1px #064e3b;paint-order:stroke fill;text-shadow:0 2px 0 #064e3b,0 4px 10px rgba(0,0,0,.35);margin:0}
.top-btns{display:flex;flex-direction:column;gap:6px;align-items:flex-end}
.btn-h{background:rgba(255,255,255,.18);backdrop-filter:blur(6px);border:1.5px solid rgba(255,255,255,.65);color:#ffffff;padding:6px 12px;border-radius:12px;text-decoration:none;font-size:12px;font-weight:900;text-align:center;min-width:86px;cursor:pointer;box-shadow:0 4px 10px rgba(0,0,0,.15)}
.big{text-align:center;font-size:98px;font-weight:900;color:#ffffff;-webkit-text-stroke:2px #064e3b;paint-order:stroke fill;text-shadow:0 3px 0 #065f46,0 6px 0 #064e3b,0 10px 18px rgba(0,0,0,.35);line-height:1.05;margin:8px 0 14px}
.big-cls{font-size:46px;padding:18px 0}
.upd{background:rgba(6,78,59,.65);border:1.5px solid rgba(255,255,255,.5);border-radius:30px;padding:8px 14px;text-align:center;font-size:13px;color:#ffffff;font-weight:bold;margin:0 auto 18px;max-width:350px;display:flex;align-items:center;justify-content:center;gap:7px;box-shadow:0 4px 12px rgba(0,0,0,.2)}
.dot-r{width:9px;height:9px;background:#f43f5e;border-radius:50%;display:inline-block;box-shadow:0 0 8px #f43f5e}
.chk-g{color:#6ee7b7;font-weight:900;font-size:15px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:16px}
.slot{background:rgba(255,255,255,.15);backdrop-filter:blur(8px);border:1.5px solid rgba(255,255,255,.45);border-radius:16px;padding:16px 10px;text-align:center;box-shadow:0 6px 16px rgba(0,0,0,.15)}
.sv{font-size:38px;font-weight:900;color:#ffffff;text-shadow:0 2px 6px rgba(6,78,59,.6);margin-bottom:6px}
.sv-cls{font-size:20px;padding:10px 0}
.st{font-size:13px;font-weight:bold;color:#d1fae5;background:rgba(6,78,59,.55);display:inline-block;padding:4px 12px;border-radius:20px}
.note{text-align:center;font-size:13px;font-weight:bold;color:#ffffff;background:rgba(6,78,59,.6);border:1px solid rgba(255,255,255,.35);padding:10px;border-radius:12px}
.card{background:rgba(6,78,59,.85);border:1.5px solid rgba(255,255,255,.4);border-radius:16px;padding:18px;box-shadow:0 8px 20px rgba(0,0,0,.25)}
.adm-btn{width:100%;background:#10b981;color:#ffffff;border:none;padding:12px;border-radius:10px;font-size:15px;font-weight:900;margin-top:12px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.2)}
.toast{background:#059669;border:1px solid #6ee7b7;color:#ffffff;padding:8px;border-radius:8px;text-align:center;font-weight:bold;margin-bottom:10px}
.h-card{background:rgba(6,78,59,.75);border:1.5px solid rgba(255,255,255,.35);border-radius:14px;padding:12px;margin-bottom:12px}
.h-dt{display:flex;justify-content:space-between;font-weight:bold;font-size:13px;color:#ffffff;margin-bottom:8px;border-bottom:1px solid rgba(255,255,255,.2);padding-bottom:6px}
.h-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.h-cell{background:rgba(255,255,255,.12);border-radius:10px;padding:8px;text-align:center}
.h-t{font-size:11px;color:#d1fae5;margin-bottom:2px}
.h-v{font-size:20px;font-weight:900;color:#ffffff}
</style>"""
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
            data["vals"] = [q.get(f"v{i}", [""])[0].strip() for i in range(4)]
            save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}&ok=1"); return
        if u.path == "/history":
            pub = get_public_state(data)
            rows = ([] if pub.get("closed") else [{"date": pub["date"], "vals": pub["vals"]}]) + data["history"]
            cards = "".join([f"<div class='h-card'><div class='h-dt'><span>📅 {r['date']}</span><span style='font-size:11px;color:#a7f3d0'>TG7</span></div><div class='h-grid'>" + "".join([f"<div class='h-cell'><div class='h-t'>{TIMES[i]}</div><div class='h-v'>{r['vals'][i] or '--'}</div></div>" for i in range(4)]) + "</div></div>" for r in rows])
            self.html(f"<html><head><title>History - TG7</title>{CSS}</head><body class='scroll-ok' oncontextmenu='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>TG7</h1></div><a href='/' class='btn-h'> Back</a></div><div style='margin-top:8px'>{cards or '<div class=card style=text-align:center>မှတ်တမ်းမရှိသေးပါ</div>'}</div></div></body></html>"); return
        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><h2 style='text-align:center;color:#ffffff'>🔒 ADMIN LOGIN</h2><form action='/admin'><input type='password' name='pw' placeholder='Password'><button class='adm-btn'>ဝင်မည်</button></form></div></div></body></html>"); return
            msg = "<div id='tst' class='toast'> SAVED!</div><script>setTimeout(()=>{let t=document.getElementById('tst');if(t)t.style.display='none';history.replaceState(null,'','/admin?pw="+pw+"');},1000);</script>" if q.get("ok") else ""
            cls_note = "<div style='background:#7f1d1d;border:1px solid #ef4444;color:#fecaca;padding:8px;border-radius:8px;text-align:center;margin-bottom:10px;font-size:13px'>🚫 ယနေ့ အင်္ဂါနေ့ (TUESDAY) ပိတ်ရက်ဖြစ်ပါသည်</div>" if is_tuesday() else ""
            inp = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#a7f3d0'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='ကြိုထည့်နိုင်သည်'></div>" for i in range(4)])
            self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><div class='brand' style='justify-content:center;margin-bottom:10px'>{FLAG}<h1>TG7</h1></div>{msg}{cls_note}<p style='text-align:center;color:#ffffff;margin:0 0 10px;font-weight:bold'>📅 {data['date']} (Auto History)</p><form action='/save'><input type='hidden' name='pw' value='{pw}'><div>{inp}</div><button class='adm-btn'>✅ SAVE</button></form><p style='text-align:center;margin-top:14px'><a href='/' style='color:#a7f3d0;text-decoration:none;font-weight:bold'> Public စာမျက်နှာကြည့်ရန်</a></p></div></div></body></html>"); return

        pub = get_public_state(data)
        slots = "".join([f"<div class='slot'><div class='sv' id='s{i}'>—</div><div class='sl'></div><div class='st'>{TIMES[i]}</div></div>" for i in range(4)])
        self.html(f"<html><head><title>TG7</title>{CSS}</head><body oncontextmenu='return false' onselectstart='return false' ondragstart='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>TG7</h1></div><div class='top-btns'><a href='/history' class='btn-h'> History</a><button class='btn-h' id='sbtn' onclick='shareApp()'>📤 Share</button></div></div><div class='big' id='big'>00</div><div class='upd'>🕒 Updated = <span id='clk'></span> <span id='ind' class='dot-r'></span></div><div class='grid'>{slots}</div><div class='note'> အင်္ဂါနေ့ (TUESDAY) တိုင်းပိတ်ပါသည်</div></div><script>document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('copy',e=>e.preventDefault());function shareApp(){{let u=window.location.href;if(navigator.share)navigator.share({{title:'TG7',url:u}}).catch(()=>{{}});else if(navigator.clipboard){{navigator.clipboard.writeText(u);let b=document.getElementById('sbtn');b.innerText='✅ ';setTimeout(()=>b.innerText='📤 Share',1500);}}}}let st={json.dumps(pub)},step=0;function updTime(){{let n=new Date(),mm=new Date(n.getTime()+(n.getTimezoneOffset()*60000)+(3600000*6.5));let y=mm.getFullYear(),m=String(mm.getMonth()+1).padStart(2,'0'),d=String(mm.getDate()).padStart(2,'0'),hr=mm.getHours(),mn=String(mm.getMinutes()).padStart(2,'0'),sc=String(mm.getSeconds()).padStart(2,'0'),ap=hr>=12?'pm':'am',h12=hr%12||12;document.getElementById('clk').innerText=`${{y}}/${{m}}/${{d}} ${{h12}}:${{mn}}:${{sc}} ${{ap}}`;}}function tick(){{updTime();let big=document.getElementById('big'),ind=document.getElementById('ind');if(st.closed){{big.innerText='Close Day';big.className='big big-cls';ind.className='dot-r';ind.innerText='';for(let i=0;i<4;i++){{let el=document.getElementById('s'+i);el.innerText='Close Day';el.className='sv sv-cls';}}setTimeout(tick,2000);return;}}big.className='big';let r=String(Math.floor(Math.random()*100)).padStart(2,'0'),lf=-1;for(let i=0;i<4;i++){{if(st.vals[i])lf=i;let el=document.getElementById('s'+i);el.className='sv';el.innerText=st.vals[i]?st.vals[i]:(i===st.rolling_idx?r:'—');}}let isFixed=(st.rolling_idx===-1&&lf!==-1);let cur=st.rolling_idx!==-1?r:(lf!==-1?st.vals[lf]:'00');big.innerText=cur;if(isFixed){{ind.className='chk-g';ind.innerText='✓';}}else{{ind.className='dot-r';ind.innerText='';}}step^=1;setTimeout(tick,step?2000:3000);}}tick();setInterval(()=>{{fetch('/api').then(r=>r.json()).then(d=>{{st=d;}}).catch(()=>{{}});}},1500);</script></body></html>")

if __name__ == "__main__":
    threading.Thread(target=keep_alive, daemon=True).start()
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
