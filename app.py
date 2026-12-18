import os, json, time, urllib.parse
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
DATA_FILE = "lucky7_2d_v2.json"
TIMES = ("11:30 AM", "1:30 PM", "3:30 PM", "5:30 PM", "7:30 PM", "9:30 PM")
MM_TZ = timezone(timedelta(hours=6, minutes=30))

def today_str(): return datetime.now(MM_TZ).strftime("%Y/%m/%d")
def is_tuesday(): return datetime.now(MM_TZ).weekday() == 1

def load_data():
    td = today_str()
    if not os.path.exists(DATA_FILE):
        d = {"date": td, "vals": ["", "", "", "", "", ""], "set_v": "12,380.30", "val_v": "272,370.67", "history": []}
        save_data(d); return d
    with open(DATA_FILE, "r") as f: d = json.load(f)
    d.setdefault("history", []); d.setdefault("set_v", "12,380.30"); d.setdefault("val_v", "272,370.67")
    if d.get("date") != td:
        if any(d.get("vals", [])): d["history"] = ([{"date": d["date"], "vals": d["vals"]}] + d["history"])[:60]
        d["date"], d["vals"] = td, ["", "", "", "", "", ""]; save_data(d)
    return d

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

def get_public_state(data):
    if is_tuesday(): return {"date": data["date"], "vals": ["Close Day"]*6, "rolling_idx": -1, "set_v": "Close Day", "val_v": "Close Day", "closed": True}
    now = datetime.now(MM_TZ); sec = now.hour * 3600 + now.minute * 60 + now.second
    lock_secs = (41390, 48590, 55790, 62990, 70190, 77390)
    pub_vals, rolling_idx = [], -1
    for i in range(6):
        if sec >= lock_secs[i] and data["vals"][i]: pub_vals.append(data["vals"][i])
        else:
            pub_vals.append("")
            if rolling_idx == -1 and (i == 0 or sec >= (lock_secs[i-1] + 1810)): rolling_idx = i
    return {"date": data["date"], "vals": pub_vals, "rolling_idx": rolling_idx, "set_v": data["set_v"], "val_v": data["val_v"], "closed": False}

FLAG = """<span style="font-size:24px;filter:drop-shadow(0 0 8px rgba(52,211,153,.5))">💠</span>"""

CSS = """<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'><style>*{box-sizing:border-box;-webkit-user-select:none;user-select:none}input{-webkit-user-select:text;user-select:text}html,body{position:fixed;inset:0;overflow-y:auto;overscroll-behavior:none;font-family:sans-serif;background:radial-gradient(circle at top,#064e3b 0%,#022c22 40%,#040d0a 100%);color:#ecfdf5;margin:0;padding:32px 14px 20px;min-height:100vh}.wrap{width:100%;max-width:460px;margin:auto}.top{display:flex;align-items:flex-start;justify-content:space-between;padding:4px 0 6px}.brand{display:flex;align-items:center;gap:8px;padding-top:2px}.brand h1{font-size:21px;font-weight:900;background:linear-gradient(135deg,#ffffff,#a7f3d0,#fbbf24);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0}.top-btns{display:flex;flex-direction:column;gap:6px;align-items:flex-end}.btn-h{background:rgba(6,78,59,.65);border:1px solid rgba(52,211,153,.45);color:#d1fae5;padding:6px 12px;border-radius:12px;text-decoration:none;font-size:12px;font-weight:bold;text-align:center;min-width:86px;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.35)}.big{text-align:center;font-size:88px;font-weight:900;background:linear-gradient(180deg,#ffffff 15%,#fde68a 60%,#f59e0b 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.05;margin:4px 0 12px;filter:drop-shadow(0 6px 18px rgba(16,185,129,.25))}.big-cls{font-size:46px;padding:18px 0}.upd{background:rgba(2,44,34,.85);border:1px solid rgba(52,211,153,.35);border-radius:30px;padding:7px 14px;text-align:center;font-size:13px;color:#a7f3d0;margin:0 auto 14px;max-width:350px;display:flex;align-items:center;justify-content:center;gap:7px}.dot-r{width:9px;height:9px;background:#fb7185;border-radius:50%;display:inline-block;box-shadow:0 0 10px #fb7185}.chk-g{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;background:#10b981;color:#fff;border-radius:50%;font-size:12px;font-weight:900}.sv-box{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-bottom:14px}.sv-card{background:linear-gradient(145deg,rgba(6,78,59,.55),rgba(2,44,34,.88));border:1px solid rgba(52,211,153,.35);border-radius:16px;padding:10px;text-align:center;box-shadow:0 6px 18px rgba(0,0,0,.35)}.sv-lbl{font-size:12px;color:#6ee7b7;margin-bottom:4px}.sv-num{font-size:18px;font-weight:900;color:#fff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.slot{background:linear-gradient(145deg,rgba(6,78,59,.55),rgba(4,13,10,.92));border:1px solid rgba(52,211,153,.4);border-radius:18px;padding:14px 10px;text-align:center;box-shadow:0 8px 20px rgba(0,0,0,.45)}.sv{font-size:40px;font-weight:900;background:linear-gradient(180deg,#ffffff,#fde68a);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.1;min-height:46px;display:flex;align-items:center;justify-content:center}.sv-cls{font-size:22px}.sl{height:1px;background:linear-gradient(to right,transparent,rgba(52,211,153,.4),transparent);margin:7px 14px}.st{font-size:14px;color:#a7f3d0;font-weight:bold}.note{margin-top:16px;text-align:center;border:1px solid rgba(52,211,153,.3);border-radius:14px;padding:10px;font-size:13px;color:#fde68a;font-weight:bold;background:rgba(2,44,34,.8)}.card{background:rgba(2,44,34,.92);border:1px solid rgba(52,211,153,.4);border-radius:18px;padding:16px;margin-top:10px}.h-card{background:linear-gradient(145deg,rgba(6,78,59,.75),rgba(4,13,10,.95));border:1px solid rgba(52,211,153,.4);border-radius:16px;padding:12px;margin-bottom:12px}.h-dt{color:#fde68a;font-weight:900;font-size:14px;margin-bottom:8px;display:flex;justify-content:space-between}.h-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.h-cell{background:rgba(4,13,10,.85);border:1px solid rgba(52,211,153,.25);border-radius:10px;padding:6px 4px;text-align:center}.h-t{font-size:10px;color:#6ee7b7}.h-v{font-size:18px;font-weight:900;color:#fff;margin-top:2px}.toast{background:#065f46;border:1px solid #34d399;color:#d1fae5;padding:10px;border-radius:12px;text-align:center;font-weight:bold;margin-bottom:12px;font-size:14px}input,button.adm-btn{width:100%;padding:12px;margin:6px 0;border-radius:12px;border:1px solid rgba(52,211,153,.4);font-size:16px;background:#040d0a;color:#fff}button.adm-btn{background:linear-gradient(135deg,#34d399,#10b981);color:#022c22;font-weight:900;border:none;cursor:pointer}</style><script>document.addEventListener('touchmove',function(e){if(e.target.tagName!=='INPUT'&&!e.target.closest('.scroll-ok'))e.preventDefault();},{passive:false});</script>"""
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
            data["set_v"] = q.get("set_v", [""])[0].strip() or data["set_v"]
            data["val_v"] = q.get("val_v", [""])[0].strip() or data["val_v"]
            data["vals"] = [q.get(f"v{i}", [""])[0].strip() for i in range(6)]
            save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}&ok=1"); return
        if u.path == "/history":
            pub = get_public_state(data)
            rows = ([] if pub.get("closed") else [{"date": pub["date"], "vals": pub["vals"]}]) + data["history"]
            cards = "".join([f"<div class='h-card'><div class='h-dt'><span>📅 {r['date']}</span><span style='font-size:11px;color:#6ee7b7'>LUCKY 7- 2D</span></div><div class='h-grid'>" + "".join([f"<div class='h-cell'><div class='h-t'>{TIMES[i]}</div><div class='h-v'>{r['vals'][i] or '--'}</div></div>" for i in range(6)]) + "</div></div>" for r in rows])
            self.html(f"<html><head><title>History - LUCKY 7- 2D</title>{CSS}</head><body class='scroll-ok' oncontextmenu='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>LUCKY 7- 2D</h1></div><a href='/' class='btn-h'>⬅️ Back</a></div><div style='margin-top:8px'>{cards or '<div class=card style=text-align:center>မှတ်တမ်းမရှိသေးပါ</div>'}</div></div></body></html>"); return
        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><h2 style='text-align:center;color:#fde68a'>🔒 ADMIN LOGIN</h2><form action='/admin'><input type='password' name='pw' placeholder='Password'><button class='adm-btn'>ဝင်မည်</button></form></div></div></body></html>"); return
            msg = "<div id='tst' class='toast'> သိမ်းဆည်းပြီးပါပြီ!</div><script>setTimeout(()=>{let t=document.getElementById('tst');if(t)t.style.display='none';history.replaceState(null,'','/admin?pw="+pw+"');},1000);</script>" if q.get("ok") else ""
            cls_note = "<div style='background:#7f1d1d;border:1px solid #ef4444;color:#fecaca;padding:8px;border-radius:8px;text-align:center;margin-bottom:10px;font-size:13px'>🚫 Every Thursday Close</div>" if is_tuesday() else ""
            inp = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#6ee7b7'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='ကြိုထည့်နိုင်သည်'></div>" for i in range(6)])
            self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><div class='brand' style='justify-content:center;margin-bottom:10px'>{FLAG}<h1>LUCKY 7- 2D</h1></div>{msg}{cls_note}<p style='text-align:center;color:#fde68a;margin:0 0 10px;font-weight:bold'>📅 {data['date']} (Auto History)</p><form action='/save'><input type='hidden' name='pw' value='{pw}'><div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#6ee7b7'>SET</label><input name='set_v' value='{data['set_v']}'></div><div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#6ee7b7'>Value</label><input name='val_v' value='{data['val_v']}'></div><div>{inp}</div><button class='adm-btn'>✅ ကြိုတင်သိမ်းဆည်းမည်</button></form><p style='text-align:center;margin-top:14px'><a href='/' style='color:#fde68a;text-decoration:none;font-weight:bold'>👁️ Public စာမျက်နှာကြည့်ရန်</a></p></div></div></body></html>"); return

        pub = get_public_state(data)
        slots = "".join([f"<div class='slot'><div class='sv' id='s{i}'>—</div><div class='sl'></div><div class='st'>{TIMES[i]}</div></div>" for i in range(6)])
        self.html(f"<html><head><title>LUCKY 7- 2D</title>{CSS}</head><body oncontextmenu='return false' onselectstart='return false' ondragstart='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>LUCKY 7- 2D</h1></div><div class='top-btns'><a href='/history' class='btn-h'>📅 History</a><button class='btn-h' id='sbtn' onclick='shareApp()'>📤 မျှဝေရန်</button></div></div><div class='big' id='big'>00</div><div class='upd'>🕒 Updated = <span id='clk'></span> <span id='ind' class='dot-r'></span></div><div class='sv-box'><div class='sv-card'><div class='sv-lbl'>SET</div><div class='sv-num' id='setv'>{pub['set_v']}</div></div><div class='sv-card'><div class='sv-lbl'>Value</div><div class='sv-num' id='valv'>{pub['val_v']}</div></div></div><div class='grid'>{slots}</div><div class='note'>📅 အင်္ဂါနေ့တိုင်းပိတ်ပါသည်</div></div><script>document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('copy',e=>e.preventDefault());function shareApp(){{let u=window.location.href;if(navigator.share)navigator.share({{title:'LUCKY 7- 2D',url:u}}).catch(()=>{{}});else if(navigator.clipboard){{navigator.clipboard.writeText(u);let b=document.getElementById('sbtn');b.innerText='✅ Copied';setTimeout(()=>b.innerText='📤 မျှဝေရန်',1500);}}}}let st={json.dumps(pub)},step=0;function updTime(){{let n=new Date(),mm=new Date(n.getTime()+(n.getTimezoneOffset()*60000)+(3600000*6.5));let y=mm.getFullYear(),m=String(mm.getMonth()+1).padStart(2,'0'),d=String(mm.getDate()).padStart(2,'0'),hr=mm.getHours(),mn=String(mm.getMinutes()).padStart(2,'0'),sc=String(mm.getSeconds()).padStart(2,'0'),ap=hr>=12?'pm':'am',h12=hr%12||12;document.getElementById('clk').innerText=`${{y}}/${{m}}/${{d}} ${{h12}}:${{mn}}:${{sc}} ${{ap}}`;}}function tick(){{updTime();let big=document.getElementById('big'),ind=document.getElementById('ind');if(st.closed){{big.innerText='Close Day';big.className='big big-cls';ind.className='dot-r';ind.innerText='';document.getElementById('setv').innerText='Close Day';document.getElementById('valv').innerText='Close Day';for(let i=0;i<6;i++){{let el=document.getElementById('s'+i);el.innerText='Close Day';el.className='sv sv-cls';}}setTimeout(tick,2000);return;}}big.className='big';let r=String(Math.floor(Math.random()*100)).padStart(2,'0'),lf=-1;for(let i=0;i<6;i++){{if(st.vals[i])lf=i;let el=document.getElementById('s'+i);el.className='sv';el.innerText=st.vals[i]?st.vals[i]:(i===st.rolling_idx?r:'—');}}let isFixed=(st.rolling_idx===-1&&lf!==-1);let cur=st.rolling_idx!==-1?r:(lf!==-1?st.vals[lf]:'00');big.innerText=cur;if(isFixed){{ind.className='chk-g';ind.innerText='✓';document.getElementById('setv').innerText=st.set_v;document.getElementById('valv').innerText=st.val_v;}}else{{ind.className='dot-r';ind.innerText='';document.getElementById('setv').innerText=st.set_v.slice(0,-1)+cur[0];document.getElementById('valv').innerText=st.val_v.slice(0,-1)+cur[1];}}step^=1;setTimeout(tick,step?2000:3000);}}tick();setInterval(()=>{{fetch('/api').then(r=>r.json()).then(d=>{{st=d;}}).catch(()=>{{}});}},1500);</script></body></html>")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
