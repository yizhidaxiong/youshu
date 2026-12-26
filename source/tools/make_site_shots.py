import io, json, os, subprocess, urllib.parse

ROOT = 'E:/有数'
OUT = ROOT + '/website/assets/screenshots'
os.makedirs(OUT, exist_ok=True)
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

def svg_img(bg1, bg2, emoji, label):
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs><rect width="600" height="600" fill="url(#g)"/><circle cx="300" cy="270" r="150" fill="rgba(255,255,255,.82)"/><text x="300" y="335" font-size="168" text-anchor="middle">%s</text><rect x="150" y="470" width="300" height="48" rx="24" fill="rgba(255,255,255,.78)"/><text x="300" y="502" font-size="24" font-family="Microsoft YaHei,sans-serif" font-weight="700" text-anchor="middle" fill="#334155">%s</text></svg>''' % (bg1, bg2, emoji, label)
    return 'data:image/svg+xml;charset=utf-8,' + urllib.parse.quote(svg)

photos = {
    'p1': svg_img('#dbeafe', '#93c5fd', '📱', 'iPhone 16 Pro'),
    'p2': svg_img('#fef3c7', '#fcd34d', '🍶', '飞天茅台'),
    'p3': svg_img('#dcfce7', '#86efac', '🎧', 'AirPods Pro'),
    'p4': svg_img('#ede9fe', '#c4b5fd', '👟', 'AJ1 球鞋'),
    'p5': svg_img('#ffedd5', '#fdba74', '📱', '小米 15'),
}

purchases = [
    {'id':'p1','name':'iPhone 16 Pro','category':'手机','spec':'256G 白色','quantity':6,'unitCost':7200,'totalCost':43200,'platform':'京东','logisticsStatus':'已签收','arrivalStatus':'已入库','orderDate':'2026-06-08','receiveDate':'2026-06-10','packages':[{'courier':'顺丰速运','courierCode':'SF','track':'SF1483920175632'}],'note':'用了平台券','img':photos['p1'],'listPrice':8199},
    {'id':'p2','name':'飞天茅台 53度','category':'酒水','spec':'500ml 单瓶','quantity':12,'unitCost':2200,'totalCost':26400,'platform':'京东','logisticsStatus':'已签收','arrivalStatus':'已入库','orderDate':'2026-07-12','receiveDate':'2026-07-14','packages':[{'courier':'京东物流','courierCode':'JD','track':'JDV88273619405'}],'note':'','img':photos['p2'],'listPrice':2680},
    {'id':'p3','name':'AirPods Pro 2','category':'数码','spec':'USB-C 国行','quantity':8,'unitCost':1350,'totalCost':10800,'platform':'拼多多','logisticsStatus':'已签收','arrivalStatus':'已入库','orderDate':'2026-08-03','receiveDate':'2026-08-05','packages':[{'courier':'中通快递','courierCode':'ZTO','track':'7531928475632'}],'note':'百亿补贴','img':photos['p3'],'listPrice':1599},
    {'id':'p4','name':'AJ1 高帮 球鞋','category':'球鞋','spec':'42 码 黑白','quantity':4,'unitCost':850,'totalCost':3400,'platform':'得物','logisticsStatus':'已签收','arrivalStatus':'已入库','orderDate':'2026-09-18','receiveDate':'2026-09-20','packages':[{'courier':'顺丰速运','courierCode':'SF','track':'SF1483920179991'}],'note':'','img':photos['p4'],'listPrice':1199},
    {'id':'p5','name':'小米 15','category':'手机','spec':'512G 黑色','quantity':5,'unitCost':4100,'totalCost':20500,'platform':'抖音','logisticsStatus':'待发货','arrivalStatus':'已入库','orderDate':'2026-11-22','receiveDate':'2026-11-25','packages':[{'courier':'圆通速递','courierCode':'YTO','track':'YT9938475610293'}],'note':'','img':photos['p5'],'listPrice':4599},
]
sales = [
    {'id':'s1','purchaseId':'p1','quantity':1,'unitPrice':7800,'channel':'闲鱼','saleDate':'2026-06-20','paymentStatus':'已回款','paymentDate':'2026-06-20','buyer':'陈先生','packages':[],'note':''},
    {'id':'s2','purchaseId':'p2','quantity':2,'unitPrice':2520,'channel':'微信档口','saleDate':'2026-07-25','paymentStatus':'已回款','paymentDate':'2026-07-25','buyer':'王老板','packages':[],'note':''},
    {'id':'s3','purchaseId':'p3','quantity':2,'unitPrice':1580,'channel':'闲鱼','saleDate':'2026-08-15','paymentStatus':'已回款','paymentDate':'2026-08-15','buyer':'小林','packages':[],'note':''},
    {'id':'s4','purchaseId':'p1','quantity':2,'unitPrice':8200,'channel':'微信群','saleDate':'2026-09-06','paymentStatus':'已回款','paymentDate':'2026-09-06','buyer':'阿杰','packages':[],'note':''},
    {'id':'s5','purchaseId':'p4','quantity':1,'unitPrice':1080,'channel':'得物','saleDate':'2026-09-28','paymentStatus':'已回款','paymentDate':'2026-09-30','buyer':'平台买家','packages':[],'note':''},
    {'id':'s6','purchaseId':'p1','quantity':1,'unitPrice':7999,'channel':'闲鱼','saleDate':'2026-10-12','paymentStatus':'已回款','paymentDate':'2026-10-12','buyer':'李女士','packages':[],'note':''},
    {'id':'s7','purchaseId':'p2','quantity':3,'unitPrice':2660,'channel':'同行批发','saleDate':'2026-10-26','paymentStatus':'已回款','paymentDate':'2026-10-26','buyer':'张哥','packages':[],'note':''},
    {'id':'s8','purchaseId':'p3','quantity':2,'unitPrice':1680,'channel':'转转','saleDate':'2026-11-07','paymentStatus':'已回款','paymentDate':'2026-11-07','buyer':'周同学','packages':[],'note':''},
    {'id':'s9','purchaseId':'p2','quantity':2,'unitPrice':2680,'channel':'微信群','saleDate':'2026-11-19','paymentStatus':'已回款','paymentDate':'2026-11-19','buyer':'老刘','packages':[],'note':''},
    {'id':'s10','purchaseId':'p1','quantity':1,'unitPrice':8250,'channel':'闲鱼','saleDate':'2026-12-05','paymentStatus':'未回款','paymentDate':'','buyer':'赵先生','packages':[],'note':''},
    {'id':'s11','purchaseId':'p3','quantity':2,'unitPrice':1699,'channel':'朋友圈','saleDate':'2026-12-16','paymentStatus':'已回款','paymentDate':'2026-12-16','buyer':'孙女士','packages':[],'note':''},
    {'id':'s12','purchaseId':'p5','quantity':2,'unitPrice':4699,'channel':'闲鱼','saleDate':'2026-12-20','paymentStatus':'未回款','paymentDate':'','buyer':'吴先生','packages':[],'note':''},
]
data = {
    'skus': [], 'purchases': purchases, 'sales': sales,
    'priceRefs': [
        {'id':'q1','name':'iPhone 16 Pro 256G','price':8199,'change':0.012,'note':'档口回收参考'},
        {'id':'q2','name':'飞天茅台 53度','price':2680,'change':-0.004,'note':'今日行情'},
        {'id':'q3','name':'AirPods Pro 2','price':1599,'change':0.025,'note':'国行未拆'},
    ],
    'categories': ['手机','数码','酒水','球鞋','门票','美妆','其他'],
    'platforms': ['京东','淘宝','拼多多','抖音','得物','线下','其他'],
    'channels': ['闲鱼','得物','转转','微信档口','微信群','朋友圈','QQ群','淘宝','拼多多','抖音','小红书','线下回收商','同行批发','其他'],
    'couriers': ['顺丰速运','中通快递','圆通速递','韵达快递','京东物流','中国邮政'],
    'settings': {'theme':'light','autoSaveMinutes':1,'stockView':'card','docs':[],
        'sheets':[{'id':'sh1','title':'华强北档口今日报价表','url':'https://docs.qq.com/sheet/DTWtXc2FtcGxl','created':1798000000000}]}
}

seed = '''<script>
(function(){
  try{
    localStorage.clear();
    localStorage.setItem('ys_agreement_read_v3','1');
    localStorage.setItem('ys_onboard_v1','1');
    localStorage.setItem('youshu_luhuo_v1', JSON.stringify(%s));
  }catch(e){}
})();
</script>''' % json.dumps(data, ensure_ascii=False)

src = io.open(ROOT + '/有数-撸货记账.html', encoding='utf-8').read()

def make_page(page, file_name, scroll_y):
    inject = '''<script>
setTimeout(function(){
  try{
    currentPage='%s'; render(); window.scrollTo(0,%d);
    document.querySelectorAll('#quote-text').forEach(function(e){});
  }catch(e){}
}, 2300);
</script>''' % (page, scroll_y)
    html = src.replace('</head>', seed + '\n</head>', 1).replace('</body>', inject + '\n</body>', 1)
    p = ROOT + '/tools/.' + file_name + '.html'
    io.open(p, 'w', encoding='utf-8').write(html)
    return p

for page, name, size, out in [
    ('dashboard', 'shot_dash', '1440,1000', 'app-dashboard.png'),
    ('stock', 'shot_stock', '1440,1000', 'app-stock.png'),
    ('market', 'shot_market', '1440,1000', 'app-market.png'),
    ('data', 'shot_data', '1440,1000', 'app-settings.png'),
]:
    p = make_page(page, name, 0)
    ud = ROOT + '/tools/.ud_site_shot'
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
                    '--user-data-dir=' + ud, '--window-size=' + size, '--virtual-time-budget=5000',
                    '--screenshot=' + OUT + '/' + out, 'file:///' + p.replace('\\', '/')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(out, os.path.exists(OUT + '/' + out), os.path.getsize(OUT + '/' + out) if os.path.exists(OUT + '/' + out) else 0)

p = make_page('stock', 'shot_mobile', 0)
wrap = '''<!doctype html><html><body style="margin:0;background:#eef2f7;display:flex;justify-content:center;padding:24px 0"><iframe src="file:///%s" style="width:390px;height:820px;border:0;border-radius:28px;background:#fff;box-shadow:0 18px 50px rgba(15,23,42,.18)"></iframe></body></html>''' % p.replace('\\', '/')
wp = ROOT + '/tools/.shot_mobile_wrap.html'
io.open(wp, 'w', encoding='utf-8').write(wrap)
subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
                '--user-data-dir=' + ROOT + '/tools/.ud_site_shot', '--window-size=470,868', '--virtual-time-budget=5000',
                '--screenshot=' + OUT + '/app-mobile.png', 'file:///' + wp.replace('\\', '/')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('app-mobile.png', os.path.getsize(OUT + '/app-mobile.png') if os.path.exists(OUT + '/app-mobile.png') else 0)
