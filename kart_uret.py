"""Profil README kartlarini (SVG) GitHub verisinden uretir.
Kullanim: GITHUB_TOKEN tanimliyken  py kart_uret.py
Sadece Python standart kutuphanesi gerekir.
--degistiyse eklenirse, son uretimden beri yeni commit ya da repo yoksa hicbir seye dokunmaz."""
import base64, json, os, sys, urllib.request
from collections import Counter
from html import escape
from pathlib import Path

# ---- Degistirebilecegin bilgiler ----
# Palet: petrol laciverti zemin, gok mavisi ve limon yesili
ZEMIN, PANEL, MAVI, LIMON = "#0a1a2f", "#14294a", "#7fb2ff", "#c6f24e"
KULLANICI = os.environ.get("GITHUB_REPOSITORY_OWNER", "mhasanalicolak")  # GitHub Actions sahibini kendisi verir
AD = "Hasan Ali Çolak"
ROL = "Yapay Zeka Operatörlüğü öğrencisi"
LINKEDIN = "mhasanalicolak"
OKUL = "Marmara Üniversitesi"
ETIKETLER = ["Python", "C#", "C++", "SQL", "Makine öğrenmesi"]
HAFTA_SAYISI = 14
PROJELER = [
    ("ev-fiyati", "Ev Fiyatı Tahmini", ["Konut fiyatı tahmin eden model,", "API ve canlı web sitesi"], "Python · FastAPI", "R² 0,928", MAVI),
    ("sigorta", "Sigorta Poliçe Yönetimi", ["Prim hesabı, müşteri ve hasar", "kayıtları için masaüstü uygulaması"], "C# · SQL Server", "", LIMON),
    ("kutuphane", "Kütüphane Otomasyonu", ["Okuma geçmişine göre yapay zeka", "destekli kitap önerisi"], "Python · Flask", "", MAVI),
    ("imdb", "IMDB Duygu Analizi", ["Jetson TX2 üzerinde dropout ile", "aşırı öğrenmeyi azaltma"], "Python · TensorFlow", "", LIMON),
]
# -------------------------------------

CIKTI = Path(__file__).parent / "kartlar"
DURUM = Path(__file__).parent / "durum.json"
FONT = "font-family=\"'Segoe UI',-apple-system,BlinkMacSystemFont,'Noto Sans',Helvetica,Arial,sans-serif\""
BEYAZ, SOLUK = "#ffffff", "#c3cbe2"


def veri_al():
    sorgu = """query($u:String!){user(login:$u){databaseId followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{name pushedAt primaryLanguage{name}}}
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


def kart(dosya, g, y, baslik, ic, zemin=ZEMIN, yan=0):
    """Duz zeminli ortak kart; altta ve yanda seffaf pay birakir."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{g+2*yan}" height="{y+10}" viewBox="{-yan} 0 {g+2*yan} {y+10}" role="img" {FONT}>'
           f'<title>{escape(baslik)}</title><rect width="{g}" height="{y}" rx="24" fill="{zemin}"/>{ic}</svg>')
    (CIKTI / dosya).write_text(svg, encoding="utf-8", newline="\n")


def giris(k):
    s = yazi(28, 50, ROL, 20, LIMON, 600) + yazi(28, 97, AD, 44, BEYAZ, 700)
    s += yazi(28, 128, OKUL, 19, SOLUK)
    s += f'<clipPath id="a"><rect x="504" y="28" width="108" height="108" rx="30"/></clipPath><rect x="500" y="24" width="116" height="116" rx="34" fill="{LIMON}"/>'
    s += f'<image href="{k["avatar"]}" x="504" y="28" width="108" height="108" clip-path="url(#a)"/>'
    x = 28
    for e in ETIKETLER:
        w = 34 + len(e) * 10.4
        s += f'<rect x="{x}" y="158" width="{w:.0f}" height="34" rx="17" fill="{PANEL}"/>'
        s += yazi(f"{x + w / 2:.0f}", 181, e, 18, MAVI, 600, 'text-anchor="middle"')
        x += w + 10
    kart("giris.svg", 640, 218, f"{AD}, {ROL}", s)


def kapsul(haftalar):
    """Her kapsul bir hafta; doluluk o haftanin katkisi, en yogun hafta limon yesili."""
    son = [sum(g["contributionCount"] for g in h["contributionDays"]) for h in haftalar[-HAFTA_SAYISI:]]
    enk, adim, s = max(max(son), 1), 584 / len(son), ""
    for i, n in enumerate(son):
        g = adim * .74
        x, h = 28 + i * adim + (adim - g) / 2, (g + n / enk * (170 - g)) if n else 0
        renk = LIMON if n == enk else MAVI
        s += f'<rect x="{x:.1f}" y="52" width="{g:.1f}" height="170" rx="{g/2:.1f}" fill="{PANEL}"/>'
        if n:
            s += f'<rect x="{x:.1f}" y="{222-h:.1f}" width="{g:.1f}" height="{h:.1f}" rx="{g/2:.1f}" fill="{renk}"/>'
        s += yazi(f"{x + g/2:.1f}", 40, n, 18, renk if n == enk else SOLUK, 600, 'text-anchor="middle"')
    s += yazi(28, 262, f"{sum(son)} katkı", 26, BEYAZ, 700) + yazi(28, 288, f"son {len(son)} hafta", 18, SOLUK)
    s += yazi(612, 262, f"En yoğun hafta: {enk}", 18, LIMON, 600, 'text-anchor="end"')
    s += yazi(612, 288, "Her kapsül bir hafta", 18, SOLUK, 400, 'text-anchor="end"')
    kart("kapsul.svg", 640, 310, f"Haftalık katkılar: son {len(son)} haftada {sum(son)} katkı", s)


def sayilar(k, takvim):
    aktif = sum(g["contributionCount"] > 0 for h in takvim["weeks"] for g in h["contributionDays"])
    kutular = [("Yıllık katkı", takvim["totalContributions"], MAVI), ("Aktif gün", aktif, LIMON),
               ("Açık repo", k["repositories"]["totalCount"], MAVI), ("Takipçi", k["followers"]["totalCount"], LIMON)]
    s = ""
    for i, (ad, n, renk) in enumerate(kutular):
        x = 22 + i * 151
        s += f'<rect x="{x}" y="22" width="143" height="86" rx="22" fill="{PANEL}"/>'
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
        y, c = 72 + i * 32, LIMON if i == 0 else MAVI
        s += yazi(28, y, d, 19, BEYAZ, 600) + f'<rect x="240" y="{y-13}" width="320" height="14" rx="7" fill="{PANEL}"/>'
        s += f'<rect x="240" y="{y-13}" width="{320*n/ilk[0][1]:.0f}" height="14" rx="7" fill="{c}"/>' + yazi(612, y, n, 19, BEYAZ, 700, 'text-anchor="end"')
    kart("diller.svg", 640, 72 + len(ilk) * 32, "Ana diline göre repo sayısı: " + ", ".join(f"{d} {n}" for d, n in ilk), s)


def projeler():
    for dosya, ad, satirlar, tekno, not_, renk in PROJELER:
        s = yazi(22, 42, ad, 20, renk, 700)
        s += "".join(yazi(22, 72 + i * 22, t, 16, "#dbe4f5") for i, t in enumerate(satirlar))
        s += yazi(22, 130, tekno, 16, SOLUK, 600)
        if not_:
            s += f'<rect x="224" y="109" width="98" height="30" rx="15" fill="{renk}"/>' + yazi(273, 130, not_, 16, ZEMIN, 700, 'text-anchor="middle"')
        kart(f"proje-{dosya}.svg", 340, 154, f"{ad}: {' '.join(satirlar)}", s, PANEL, 5)


def iletisim():
    s = f'<rect x="6" y="6" width="118" height="44" rx="22" fill="{LIMON}"/>' + yazi(65, 35, "LinkedIn", 19, ZEMIN, 700, 'text-anchor="middle"')
    s += yazi(142, 35, "in/" + LINKEDIN, 19, MAVI, 600)
    kart("linkedin.svg", 340, 56, f"LinkedIn: {LINKEDIN}", s.replace('rx="24"', 'rx="28"'), PANEL)


if __name__ == "__main__":
    k = veri_al()
    # Profil reposunun kendi commit'leri sayilmaz, yoksa her yenileme yenisini tetikler
    durum = {r["name"]: r["pushedAt"] for r in sorted(k["repositories"]["nodes"], key=lambda r: r["name"]) if r["name"] != KULLANICI}
    if "--degistiyse" in sys.argv and DURUM.exists() and json.loads(DURUM.read_text(encoding="utf-8")) == durum:
        print("Yeni commit ya da repo yok, kartlar ayni kaldi.")
        raise SystemExit
    CIKTI.mkdir(exist_ok=True)
    takvim = k["contributionsCollection"]["contributionCalendar"]
    giris(k); kapsul(takvim["weeks"]); sayilar(k, takvim); diller(k); projeler(); iletisim()
    DURUM.write_text(json.dumps(durum, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("Kartlar hazir:", ", ".join(sorted(p.name for p in CIKTI.glob("*.svg"))))
