# -*- coding: utf-8 -*-
"""用 headless Edge 的 Canvas 生成全端图标：桌面 ico / 安卓 mipmap 与 splash / HTML 内嵌图"""
import base64, io, json, os, re, subprocess, sys

SRC = r"E:/有数/logo.png"  # 新 logo 源图（1254x1254 透明 PNG）
ROOT = "E:/有数"
AND = "E:/youshu/android/app/src/main/res"
EDGE = r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"

src_b64 = base64.b64encode(open(SRC, "rb").read()).decode("ascii")
splash_specs = {
    "drawable/splash.png": [480, 320],
    "drawable-land-mdpi/splash.png": [480, 320],
    "drawable-land-hdpi/splash.png": [800, 480],
    "drawable-land-xhdpi/splash.png": [1280, 720],
    "drawable-land-xxhdpi/splash.png": [1600, 960],
    "drawable-land-xxxhdpi/splash.png": [1920, 1280],
    "drawable-port-mdpi/splash.png": [320, 480],
    "drawable-port-hdpi/splash.png": [480, 800],
    "drawable-port-xhdpi/splash.png": [720, 1280],
    "drawable-port-xxhdpi/splash.png": [960, 1600],
    "drawable-port-xxxhdpi/splash.png": [1280, 1920],
}
dens = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}

html = """<!DOCTYPE html><html><head><meta charset="utf-8"></head><body><pre id="OUT"></pre>
<script>
const SRC = 'data:image/png;base64,__SRC__';
const dens = __DENS__;
const splashes = __SPLASH__;
function makeCanvas(w, h){ const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function toB64(c){ return c.toDataURL('image/png').split(',')[1]; }
function writeIco(entries){
  const head = new Uint8Array(6); const dv = new DataView(head.buffer);
  dv.setUint16(0,0,true); dv.setUint16(2,1,true); dv.setUint16(4,entries.length,true);
  const dir = new Uint8Array(16*entries.length); const dv2 = new DataView(dir.buffer);
  let off = 6 + 16*entries.length;
  entries.forEach((e,i)=>{
    const o = i*16, s = e.size >= 256 ? 0 : e.size;
    dir[o]=s; dir[o+1]=s; dir[o+2]=0; dir[o+3]=0;
    dv2.setUint16(o+4,1,true); dv2.setUint16(o+6,32,true);
    dv2.setUint32(o+8,e.bytes.length,true); dv2.setUint32(o+12,off,true);
    off += e.bytes.length;
  });
  const total = new Uint8Array(off); total.set(head,0); total.set(dir,6);
  let p = 6+16*entries.length;
  entries.forEach(e=>{ total.set(e.bytes,p); p += e.bytes.length; });
  let s=''; for(let i=0;i<total.length;i++) s += String.fromCharCode(total[i]);
  return btoa(s);
}
function bytesOf(b64){ const s = atob(b64); const a = new Uint8Array(s.length); for(let i=0;i<s.length;i++) a[i]=s.charCodeAt(i); return a; }
const img = new Image();
img.onload = ()=>{
  const out = {};
  function draw(w,h,pad){ const c=makeCanvas(w,h); const x=c.getContext('2d'); x.imageSmoothingEnabled=true; x.imageSmoothingQuality='high'; const p=pad||0; x.drawImage(img,p,p,w-2*p,h-2*p); return c; }
  out['logo256'] = toB64(draw(256,256));
  out['logo192'] = toB64(draw(192,192));
  out['logo512'] = toB64(draw(512,512));
  // ico
  const icoEntries = [16,24,32,48,64,128,256].map(s=>({size:s, bytes: bytesOf(toB64(draw(s,s)))}));
  out['ico'] = writeIco(icoEntries);
  // android
  for(const [d,s] of Object.entries(dens)){
    out['android/mipmap-'+d+'/ic_launcher.png'] = toB64(draw(s,s));
    out['android/mipmap-'+d+'/ic_launcher_foreground.png'] = toB64(draw(Math.round(s*2.25), Math.round(s*2.25)));
    const c=makeCanvas(s,s); const x=c.getContext('2d'); x.imageSmoothingEnabled=true; x.imageSmoothingQuality='high';
    x.beginPath(); x.arc(s/2, s/2, s/2, 0, Math.PI*2); x.closePath(); x.clip();
    x.drawImage(img,0,0,s,s);
    out['android/mipmap-'+d+'/ic_launcher_round.png'] = toB64(c);
  }
  for(const [rel,[w,h]] of Object.entries(splashes)){
    const c = makeCanvas(w,h), x = c.getContext('2d');
    x.fillStyle = '#ffffff'; x.fillRect(0,0,w,h);
    const L = Math.round(Math.min(w,h)*0.26); const bx=Math.floor((w-L)/2), by=Math.floor((h-L)/2);
    x.imageSmoothingEnabled=true; x.imageSmoothingQuality='high';
    x.drawImage(img, bx, by, L, L);
    out['android/'+rel] = toB64(c);
  }
  document.getElementById('OUT').textContent = JSON.stringify(out);
};
img.onerror = ()=>{ document.getElementById('OUT').textContent = 'ERR_LOAD'; };
img.src = SRC;
</script></body></html>"""
html = html.replace("__SRC__", src_b64).replace("__DENS__", json.dumps(dens)).replace("__SPLASH__", json.dumps(splash_specs))

tmp = os.path.join(ROOT, "tools", ".gen_icons_tmp.html")
io.open(tmp, "w", encoding="utf-8", newline="\n").write(html)

out_dir = os.path.join(ROOT, "tools", ".ud_icons")
os.makedirs(out_dir, exist_ok=True)
cmd = [EDGE, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
       "--allow-file-access-from-files", "--user-data-dir=" + out_dir,
       "--window-size=800,600", "--virtual-time-budget=20000", "--dump-dom",
       "file:///" + tmp.replace("\\", "/")]
dump = subprocess.run(cmd, capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
m = re.search(r'<pre id="OUT">(.*?)</pre>', dump, re.S)
if not m:
    print("NO OUTPUT", dump[:300]); sys.exit(1)
txt = m.group(1).replace("&quot;", '"').replace("&amp;", "&")
if txt == "ERR_LOAD":
    print("IMG LOAD ERROR"); sys.exit(1)
data = json.loads(txt)
print("outputs:", len(data))

def wb(path, b64):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").write(base64.b64decode(b64))

wb(os.path.join(ROOT, "logo.png"), base64.b64encode(open(SRC, "rb").read()).decode())
wb(os.path.join(ROOT, "tools", ".logo256.png"), data["logo256"])
wb(os.path.join(ROOT, "tools", ".logo192.png"), data["logo192"])
wb(os.path.join(ROOT, "tools", ".logo512.png"), data["logo512"])
wb(os.path.join(ROOT, "desktop", "icon.ico"), data["ico"])
for k, v in data.items():
    if not k.startswith("android/"):
        continue
    rel = k[len("android/"):]
    # 自适应图标前景层与启动页图不再由 Canvas 满版绘制（那样会被 72dp 遮罩裁切、启动图被拉伸），
    # 统一交给 tools/gen_android_icons.py：从 logo.png 抠出白色前景放进 66dp 安全区，并生成 splash_logo。
    if "ic_launcher_foreground" in rel or rel.endswith("splash.png"):
        continue
    wb(os.path.join(AND, rel), v)
    print("  wrote", rel)

# 重新生成自适应前景 / 启动页图标（需要 Pillow + numpy）
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import gen_android_icons
    gen_android_icons.main()
except Exception as ex:
    print("gen_android_icons skipped:", ex)
print("DONE")
