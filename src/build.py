"""Картинки профиля: python src/build.py. Баннеры (светлый и тёмный) и карточки проектов со скриншотов живых страниц"""
import io, pathlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent; OUT = H.parent / "img"; ADS = H.parents[1]; ROOT = ADS.parent
P = "https://kochurin.github.io/"
LIVE = {"blockcheck": P+"blockcheck/", "strimingi": P+"streaming-rating/", "dozhd": P+"tolko-v-dozhd/",
        "korablik": P+"korablik/", "kruzhka": P+"gde-konchaetsya-kruzhka/", "dvor": P+"dvor-po-pamyati/", "pohudelo": P+"pohudelo/", "kladbishche": P+"kladbishche-runeta/"}
FILES = {"whitelist": ADS/"github-whitelist/social-preview.png", "router": ROOT/"skyrimvpn-router/docs/panel-status.png", "mcp": ADS/"github-telegram-mcp/assets/social-preview.png", "antislop": ADS/"github-antislop/docs/social-preview.png"}
HIDE = """()=>{for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();
if(r.top<5&&r.height>20&&r.height<130&&r.width>300&&/Реклама|РЕКЛАМА/.test(e.innerText||'')){e.remove();return 1}}return 0}"""
BAN = """<!doctype html><meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;900&display=swap" rel=stylesheet>
<style>body{margin:0;width:1600px;height:560px;overflow:hidden;position:relative;font-family:Montserrat;background:%(bg)s;color:%(fg)s}
img{position:absolute;right:110px;top:26px;height:508px;%(img)s}.t{position:absolute;left:100px;top:122px}.k{font-weight:700;font-size:21px;letter-spacing:9px}
h1{margin:16px 0 0;font-weight:900;font-size:88px;line-height:1;letter-spacing:-2px}h1 span{display:block;color:%(gr)s}p{margin:28px 0 0;font-size:25px;color:%(mu)s}</style>
<img src="dragon.png"><div class=t><div class=k>SKYRIMVPN</div><h1>СЕТЬ ЕСТЬ.<span>ИНТЕРНЕТ ТОЖЕ</span></h1><p>VPN и странные полезные штуки для интернета</p></div>"""
TH = {"banner-light": dict(bg="radial-gradient(ellipse 55% 70% at 55% 55%,#fbfbfc,#ececee 55%,#dcdcdf)", fg="#0b0b0c", gr="#9b9b9f", mu="#5d5d63", img=""),
      "banner-dark": dict(bg="radial-gradient(ellipse 55% 75% at 62% 50%,#272b33,#161a21 55%,#0d1117)", fg="#f2f3f5", gr="#8b9099", mu="#a9afb9", img="filter:invert(1);opacity:.92")}
def card(im, name, top=True, pad=False):
    im = ImageOps.pad(im.convert("RGB"), (720, 450), Image.LANCZOS, color=im.convert("RGB").getpixel((3, 3))) if pad else ImageOps.fit(im.convert("RGB"), (720, 450), Image.LANCZOS, centering=(.5, 0 if top else .5))
    m = Image.new("L", (1440, 900), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 1439, 899), 44, fill=255)
    im.putalpha(m.resize((720, 450), Image.LANCZOS)); im.quantize(256, method=Image.Quantize.FASTOCTREE).save(OUT/f"{name}.png", optimize=True)
def shot(kv):
    name, url = kv
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 1120, "height": 700}, locale="ru-RU", timezone_id="Europe/Moscow")
        pg.goto(url, wait_until="load", timeout=30000); pg.wait_for_timeout(3000); n = pg.evaluate(HIDE); pg.wait_for_timeout(600)
        card(Image.open(io.BytesIO(pg.screenshot())), name); b.close(); print(name, n)
if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for n, t in TH.items():
            f = H/"_b.html"; f.write_text(BAN % t, encoding="utf-8"); pg = b.new_page(viewport={"width": 1600, "height": 560}); pg.goto(f.as_uri()); pg.wait_for_timeout(900); pg.screenshot(path=OUT/f"{n}.png"); f.unlink()
        b.close()
    for n, f in FILES.items(): card(Image.open(f), n, pad=n != "router")
    with ThreadPoolExecutor(3) as ex: list(ex.map(shot, LIVE.items()))
