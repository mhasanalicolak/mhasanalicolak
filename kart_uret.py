"""Profil README kartlarini (SVG) GitHub verisinden uretir.
Kullanim: GITHUB_TOKEN tanimliyken  py kart_uret.py
Sadece Python standart kutuphanesi gerekir."""
import base64, json, math, os, urllib.request
from collections import Counter
from html import escape
from pathlib import Path

# ---- Degistirebilecegin bilgiler ----
# Palet OKLCH ile secildi: lacivert H=263, turkuaz H-60, altin H+180
LACIVERT, TURKUAZ, ALTIN = "#0b1f4b", "#03d7e5", "#e8b549"
KENAR, SONUK = "#344c7b", "#1b315e"
KULLANICI = "muhammedhasancolak-stack"
AD = "Muhammet Hasan Ali Çolak"
ROL = "Yapay Zeka Programcılığı öğrencisi"
OKUL = "Marmara Üniversitesi"
ETIKETLER = ["Python", "C#", "C++", "SQL", "Makine öğrenmesi"]
AG_HAFTA = 14
PROJELER = [
    ("ev-fiyati", "Ev Fiyatı Tahmini", ["Konut fiyatı tahmin eden model,", "API ve canlı web sitesi"], "Python · FastAPI", "R² 0,928", TURKUAZ),
    ("sigorta", "Sigorta Poliçe Yönetimi", ["Prim hesabı, müşteri ve hasar", "kayıtları için masaüstü uygulaması"], "C# · SQL Server", "", ALTIN),
    ("kutuphane", "Kütüphane Otomasyonu", ["Okuma geçmişine göre yapay zeka", "destekli kitap önerisi"], "Python · Flask", "", TURKUAZ),
    ("imdb", "IMDB Duygu Analizi", ["Jetson TX2 üzerinde dropout ile", "aşırı öğrenmeyi azaltma"], "Python · TensorFlow", "", ALTIN),
]
# -------------------------------------

CIKTI = Path(__file__).parent / "kartlar"
FONT = "font-family=\"'Segoe UI',-apple-system,BlinkMacSystemFont,'Noto Sans',Helvetica,Arial,sans-serif\""
BEYAZ, SOLUK = "#ffffff", "#b9c8e6"


def veri_al():
    sorgu = """query($u:String!){user(login:$u){databaseId followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{name primaryLanguage{name}}}
      contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    istek = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": sorgu, "variables": {"u": KULLANICI}}).encode(),
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profil-kartlari"})
    cevap = json.load(urllib.request.urlopen(istek, timeout=30))
    if cevap.get("errors"):
        raise SystemExit(cevap["errors"])
    k = cevap["data"]["user"]
    url = f"https://avatars.githubusercontent.com/u/{k['databaseId']}?v=4&s=200"
    with urllib.request.urlopen(url, timeout=30) as r:
        k["avatar"] = f"data:{r.headers.get_content_type()};base64," + base64.b64encode(r.read()).decode()
    return k


def yazi(x, y, metin, boy=16, renk=BEYAZ, kalin=400, ek=""):
    return f'<text x="{x}" y="{y}" font-size="{boy}" fill="{renk}" font-weight="{kalin}" {ek}>{escape(str(metin))}</text>'


def kart(dosya, g, y, baslik, ic, renk=None):
    """Kuzey isigi zeminli ortak kart cercevesi."""
    lekeler = [(TURKUAZ, .02, 0, .4), ("#4a6bb0", .6, 1.1, .5), (ALTIN, 1, 0, .3)]
    if renk:
        lekeler = [(renk, .95, 0, .6)]
    tanim = "".join(f'<radialGradient id="l{i}" gradientUnits="userSpaceOnUse" cx="{a*g:.0f}" cy="{b*y:.0f}" r="{r*g:.0f}">'
                    f'<stop offset="0" stop-color="{c}" stop-opacity=".28"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                    for i, (c, a, b, r) in enumerate(lekeler))
    zemin = "".join(f'<rect width="{g}" height="{y}" rx="16" fill="url(#l{i})"/>' for i in range(len(lekeler)))
    yan = 5 if renk else 0  # kartlar birbirine yapismasin diye seffaf pay
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{g+2*yan}" height="{y+10}" viewBox="{-yan} 0 {g+2*yan} {y+10}" role="img" {FONT}>'
           f'<title>{escape(baslik)}</title><defs>{tanim}</defs><rect width="{g}" height="{y}" rx="16" fill="{LACIVERT}"/>{zemin}'
           f'<rect x=".75" y=".75" width="{g-1.5}" height="{y-1.5}" rx="15.5" fill="none" stroke="{KENAR}" stroke-width="1.5"/>{ic}</svg>')
    (CIKTI / dosya).write_text(svg, encoding="utf-8", newline="\n")


def giris(k):
    s = (f'<clipPath id="a"><circle cx="82" cy="84" r="52"/></clipPath><image href="{k["avatar"]}" x="30" y="32" width="104" height="104" clip-path="url(#a)"/>'
         f'<circle cx="82" cy="84" r="54" fill="none" stroke="{TURKUAZ}" stroke-width="2.5"/>')
    s += yazi(158, 48, "@" + KULLANICI, 18, TURKUAZ) + yazi(158, 86, AD, 34, BEYAZ, 700, 'textLength="446" lengthAdjust="spacingAndGlyphs"')
    s += yazi(158, 115, ROL, 20, "#e4ecfb") + yazi(158, 141, OKUL, 18, SOLUK)
    x = 28
    for e in ETIKETLER:
        w = 34 + len(e) * 10.4
        s += f'<rect x="{x}" y="160" width="{w:.0f}" height="32" rx="16" fill="{SONUK}" stroke="{KENAR}"/>'
        s += yazi(f"{x + w / 2:.0f}", 182, e, 18, BEYAZ, 600, 'text-anchor="middle"')
        x += w + 10
    kart("giris.svg", 640, 212, f"{AD}, {ROL}", s)


def ag(haftalar):
    """Her sutun bir hafta, her dugum bir gun; dugum buyuklugu o gunku katki."""
    son = [[g["contributionCount"] for g in h["contributionDays"]] for h in haftalar[-AG_HAFTA:]]
    toplam, enk = sum(map(sum, son)), max(max(map(max, son)), 1)
    oran = lambda c: math.sqrt(c / enk)
    renk = lambda c: ALTIN if c >= enk * .55 else TURKUAZ
    adim = 560 / max(len(son) - 1, 1)
    baglar = dugumler = ""
    onceki = []
    for i, hafta in enumerate(son):
        x, simdi = 40 + i * adim, []
        for g, c in enumerate(hafta):
            y = 34 + g * 31
            if c:
                simdi.append((x, y, c))
                dugumler += f'<circle cx="{x:.1f}" cy="{y}" r="{4 + oran(c) * 10:.1f}" fill="{renk(c)}"/>'
            else:
                dugumler += f'<circle cx="{x:.1f}" cy="{y}" r="3" fill="{KENAR}"/>'
        for a in onceki if simdi else []:
            for b in simdi:
                m = min(a[2], b[2])
                baglar += (f'<path d="M{a[0]:.1f} {a[1]}L{b[0]:.1f} {b[1]}" stroke="{renk(m)}" '
                           f'stroke-width="{.8 + oran(m) * 2:.1f}" stroke-opacity="{.3 + oran(m) * .5:.2f}"/>')
        onceki = simdi or onceki
    s = baglar + dugumler + yazi(28, 278, f"{toplam} katkı", 26, BEYAZ, 700) + yazi(28, 303, f"son {len(son)} hafta", 18, SOLUK)
    s += yazi(612, 278, "Altın: en yoğun günler", 18, ALTIN, 400, 'text-anchor="end"')
    s += yazi(612, 303, "Sütun: hafta, nokta: gün", 18, SOLUK, 400, 'text-anchor="end"')
    kart("sinir-agi.svg", 640, 322, f"Sinir ağı: son {len(son)} haftada {toplam} katkı", s)


def sayilar(k, takvim):
    aktif = sum(g["contributionCount"] > 0 for h in takvim["weeks"] for g in h["contributionDays"])
    kutular = [("Yıllık katkı", takvim["totalContributions"], TURKUAZ), ("Aktif gün", aktif, ALTIN),
               ("Açık repo", k["repositories"]["totalCount"], TURKUAZ), ("Takipçi", k["followers"]["totalCount"], ALTIN)]
    s = ""
    for i, (ad, n, renk) in enumerate(kutular):
        x = 22 + i * 151
        s += f'<rect x="{x}" y="22" width="143" height="86" rx="12" fill="{SONUK}" fill-opacity=".7" stroke="{KENAR}"/>'
        s += yazi(x + 14, 50, ad, 19, SOLUK) + yazi(x + 14, 90, n, 32, renk, 700)
    kart("sayilar.svg", 640, 130, ", ".join(f"{a}: {n}" for a, n, _ in kutular), s)


def diller(k):
    say = Counter()
    for r in k["repositories"]["nodes"]:
        if r["primaryLanguage"] and r["name"] != KULLANICI:
            d = r["primaryLanguage"]["name"]
            say["Python + Jupyter" if d in ("Python", "Jupyter Notebook") else d] += 1
    ilk, s = say.most_common(5), yazi(28, 40, "Ana diline göre repo sayısı", 19, SOLUK)
    for i, (d, n) in enumerate(ilk):
        y, c = 72 + i * 32, ALTIN if i == 0 else TURKUAZ
        s += yazi(28, y, d, 19, BEYAZ, 600) + f'<rect x="240" y="{y-11}" width="320" height="10" rx="5" fill="{KENAR}"/>'
        s += f'<rect x="240" y="{y-11}" width="{320*n/ilk[0][1]:.0f}" height="10" rx="5" fill="{c}"/>' + yazi(612, y, n, 19, BEYAZ, 700, 'text-anchor="end"')
    kart("diller.svg", 640, 72 + len(ilk) * 32, "Ana diline göre repo sayısı: " + ", ".join(f"{d} {n}" for d, n in ilk), s)


def projeler():
    for dosya, ad, satirlar, tekno, not_, renk in PROJELER:
        s = f'<rect x="20" y="24" width="5" height="22" rx="2.5" fill="{renk}"/>' + yazi(35, 42, ad, 20, BEYAZ, 700)
        s += "".join(yazi(20, 74 + i * 22, t, 16, "#d2dff6") for i, t in enumerate(satirlar))
        s += yazi(20, 130, tekno, 16, renk, 600) + yazi(320, 130, not_, 16, BEYAZ, 700, 'text-anchor="end"')
        kart(f"proje-{dosya}.svg", 340, 150, f"{ad}: {' '.join(satirlar)}", s, renk)


if __name__ == "__main__":
    CIKTI.mkdir(exist_ok=True)
    k = veri_al()
    takvim = k["contributionsCollection"]["contributionCalendar"]
    giris(k); ag(takvim["weeks"]); sayilar(k, takvim); diller(k); projeler()
    print("Kartlar hazir:", ", ".join(sorted(p.name for p in CIKTI.glob("*.svg"))))
