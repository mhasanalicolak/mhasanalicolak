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


def kart(dosya, g, y, baslik, ic, zemin=ZEMIN, yan=0, kose=24):
    """Duz zeminli ortak kart; altta ve yanda seffaf pay birakir."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{g+2*yan}" height="{y+10}" viewBox="{-yan} 0 {g+2*yan} {y+10}" role="img" {FONT}>'
           f'<title>{escape(baslik)}</title><rect width="{g}" height="{y}" rx="{kose}" fill="{zemin}"/>{ic}</svg>')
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
    kart("giris-mobil.svg", 640, 218, f"{AD}, {ROL}", s)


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
    kart("kapsul-mobil.svg", 640, 310, f"Haftalık katkılar: son {len(son)} haftada {sum(son)} katkı", s)


def sayilar(k, takvim):
    aktif = sum(g["contributionCount"] > 0 for h in takvim["weeks"] for g in h["contributionDays"])
    kutular = [("Yıllık katkı", takvim["totalContributions"], MAVI), ("Aktif gün", aktif, LIMON),
               ("Açık repo", k["repositories"]["totalCount"], MAVI), ("Takipçi", k["followers"]["totalCount"], LIMON)]
    s = ""
    for i, (ad, n, renk) in enumerate(kutular):
        x = 22 + i * 151
        s += f'<rect x="{x}" y="22" width="143" height="86" rx="22" fill="{PANEL}"/>'
        s += yazi(x + 14, 50, ad, 19, SOLUK) + yazi(x + 14, 90, n, 32, renk, 700)
    kart("sayilar-mobil.svg", 640, 130, ", ".join(f"{a}: {n}" for a, n, _ in kutular), s)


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
    kart("diller-mobil.svg", 640, 72 + len(ilk) * 32, "Ana diline göre repo sayısı: " + ", ".join(f"{d} {n}" for d, n in ilk), s)
    s = yazi(28, 34, "Ana diline göre repo sayısı", 14, SOLUK)
    for i, (d, n) in enumerate(ilk):
        y, c = 62 + i * 24, LIMON if i == 0 else MAVI
        s += yazi(28, y, d, 14, BEYAZ) + f'<rect x="170" y="{y-8}" width="620" height="6" rx="3" fill="{PANEL}"/>'
        s += f'<rect x="170" y="{y-8}" width="{620*n/ilk[0][1]:.0f}" height="6" rx="3" fill="{c}"/>' + yazi(832, y, n, 14, BEYAZ, 600, 'text-anchor="end"')
    kart("diller.svg", 860, 58 + len(ilk) * 24, "Ana diline göre repo sayısı: " + ", ".join(f"{d} {n}" for d, n in ilk), s, ZEMIN, 0, 16)


def projeler():
    for dosya, ad, satirlar, tekno, not_, renk in PROJELER:
        s = yazi(20, 32, ad, 16, renk, 600)
        s += "".join(yazi(20, 55 + i * 19, t, 14, "#dbe4f5") for i, t in enumerate(satirlar))
        s += yazi(20, 101, tekno, 13, SOLUK)
        if not_:
            s += yazi(380, 101, not_, 13, renk, 600, 'text-anchor="end"')
        kart(f"proje-{dosya}.svg", 400, 118, f"{ad}: {' '.join(satirlar)}", s, PANEL, 5, 14)


def iletisim():
    s = f'<rect x="4" y="4" width="76" height="28" rx="14" fill="{LIMON}"/>' + yazi(42, 23, "LinkedIn", 13, ZEMIN, 600, 'text-anchor="middle"')
    s += yazi(92, 23, "in/" + LINKEDIN, 14, MAVI)
    kart("linkedin.svg", 222, 36, f"LinkedIn: {LINKEDIN}", s, PANEL, 0, 18)


# ---- Bilgisayar surumleri: 860 genislik, sayfadaki yaziyla ayni boy ----
def giris_genis(k):
    s = yazi(28, 40, ROL, 14, LIMON) + yazi(28, 73, AD, 28, BEYAZ, 600) + yazi(28, 96, OKUL, 14, SOLUK)
    s += f'<clipPath id="a"><rect x="750" y="32" width="80" height="80" rx="20"/></clipPath><rect x="748" y="30" width="84" height="84" rx="22" fill="{LIMON}"/>'
    s += f'<image href="{k["avatar"]}" x="750" y="32" width="80" height="80" clip-path="url(#a)"/>'
    x = 28
    for e in ETIKETLER:
        w = 24 + len(e) * 7.6
        s += f'<rect x="{x:.0f}" y="110" width="{w:.0f}" height="24" rx="12" fill="{PANEL}"/>'
        s += yazi(f"{x + w / 2:.0f}", 127, e, 13, MAVI, 400, 'text-anchor="middle"')
        x += w + 8
    kart("giris.svg", 860, 152, f"{AD}, {ROL}", s, ZEMIN, 0, 16)


def kapsul_genis(haftalar):
    son = [sum(g["contributionCount"] for g in h["contributionDays"]) for h in haftalar[-HAFTA_SAYISI:]]
    enk, bas, adim, g, b = max(max(son), 1), 270, 562 / len(son), 14, 96
    s = yazi(28, 72, sum(son), 34, BEYAZ, 600) + yazi(28, 95, f"katkı, son {len(son)} hafta", 14, SOLUK)
    s += yazi(28, 126, f"En yoğun hafta: {enk}", 14, LIMON)
    for i, n in enumerate(son):
        x, h = bas + i * adim + (adim - g) / 2, (g + n / enk * (b - g)) if n else 0
        renk = LIMON if n == enk else MAVI
        s += f'<rect x="{x:.1f}" y="46" width="{g}" height="{b}" rx="7" fill="{PANEL}"/>'
        if n:
            s += f'<rect x="{x:.1f}" y="{46+b-h:.1f}" width="{g}" height="{h:.1f}" rx="7" fill="{renk}"/>'
        s += yazi(f"{x + g/2:.1f}", 34, n, 13, renk if n == enk else SOLUK, 400, 'text-anchor="middle"')
    kart("kapsul.svg", 860, 164, f"Haftalık katkılar: son {len(son)} haftada {sum(son)} katkı", s, ZEMIN, 0, 16)


def sayilar_genis(k, takvim):
    aktif = sum(g["contributionCount"] > 0 for h in takvim["weeks"] for g in h["contributionDays"])
    kutular = [("Yıllık katkı", takvim["totalContributions"], MAVI), ("Aktif gün", aktif, LIMON),
               ("Açık repo", k["repositories"]["totalCount"], MAVI), ("Takipçi", k["followers"]["totalCount"], LIMON)]
    s = ""
    for i, (ad, n, renk) in enumerate(kutular):
        x = i * 217.5
        s += f'<rect x="{x}" y="0" width="207.5" height="48" rx="14" fill="{PANEL}"/>'
        s += yazi(x + 18, 29, ad, 14, SOLUK) + yazi(x + 189.5, 31, n, 20, renk, 600, 'text-anchor="end"')
    kart("sayilar.svg", 860, 48, ", ".join(f"{a}: {n}" for a, n, _ in kutular), s, "none", 0, 14)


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
    giris_genis(k); kapsul_genis(takvim["weeks"]); sayilar_genis(k, takvim)
    DURUM.write_text(json.dumps(durum, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("Kartlar hazir:", ", ".join(sorted(p.name for p in CIKTI.glob("*.svg"))))
