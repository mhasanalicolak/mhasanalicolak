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
ROL = "Yapay Zeka Operatörlüğü Öğrencisi"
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


def kart(dosya, g, y, baslik, ic, zemin=ZEMIN, kose=24, sol=0, sag=0):
    """Duz zeminli ortak kart; altta (istenirse solda ve sagda da) seffaf pay birakir."""
    en = sol + g + sag
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{en}" height="{y+10}" viewBox="{-sol} 0 {en} {y+10}" role="img" {FONT}>'
           f'<title>{escape(baslik)}</title><rect width="{g}" height="{y}" rx="{kose}" fill="{zemin}"/>{ic}</svg>')
    (CIKTI / dosya).write_text(svg, encoding="utf-8", newline="\n")


def giris(k):
    s = yazi(28, 52, ROL, 24, LIMON) + yazi(28, 105, AD, 48, BEYAZ, 700)
    s += yazi(28, 142, OKUL, 24, SOLUK)
    s += f'<clipPath id="a"><rect x="504" y="32" width="108" height="108" rx="30"/></clipPath><rect x="500" y="28" width="116" height="116" rx="34" fill="{LIMON}"/>'
    s += f'<image href="{k["avatar"]}" x="504" y="32" width="108" height="108" clip-path="url(#a)"/>'
    x = 28
    for e in ETIKETLER:
        w = 28 + len(e) * 13
        s += f'<rect x="{x}" y="168" width="{w}" height="40" rx="20" fill="{PANEL}"/>'
        s += yazi(f"{x + w / 2:.0f}", 196, e, 24, MAVI, 400, 'text-anchor="middle"')
        x += w + 10
    kart("giris-mobil.svg", 640, 236, f"{AD}, {ROL}", s)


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
        s += yazi(f"{x + g/2:.1f}", 40, n, 22 if enk < 100 else 19, renk if n == enk else SOLUK, 400, 'text-anchor="middle"')
    s += yazi(28, 262, f"{sum(son)} katkı", 26, BEYAZ, 700) + yazi(28, 296, f"son {len(son)} hafta", 24, SOLUK)
    s += yazi(612, 262, f"En yoğun hafta: {max(son)}", 24, LIMON, 400, 'text-anchor="end"')
    s += yazi(612, 296, "Her kapsül bir hafta", 24, SOLUK, 400, 'text-anchor="end"')
    kart("kapsul-mobil.svg", 640, 318, f"Haftalık katkılar: son {len(son)} haftada {sum(son)} katkı", s)


def sayilar(k, takvim):
    aktif = sum(g["contributionCount"] > 0 for h in takvim["weeks"] for g in h["contributionDays"])
    kutular = [("Yıllık katkı", takvim["totalContributions"], MAVI), ("Aktif gün", aktif, LIMON),
               ("Açık repo", k["repositories"]["totalCount"], MAVI), ("Takipçi", k["followers"]["totalCount"], LIMON)]
    s = ""
    for i, (ad, n, renk) in enumerate(kutular):
        x, y = i % 2 * 325, i // 2 * 82
        s += f'<rect x="{x}" y="{y}" width="315" height="72" rx="24" fill="{PANEL}"/>'
        s += yazi(x + 24, y + 44, ad, 24, SOLUK) + yazi(x + 291, y + 48, n, 34, renk, 700, 'text-anchor="end"')
    kart("sayilar-mobil.svg", 640, 154, ", ".join(f"{a}: {n}" for a, n, _ in kutular), s, "none")


def dil_say(k):
    say = Counter()
    for r in k["repositories"]["nodes"]:
        if r["primaryLanguage"] and r["name"] != KULLANICI:
            d = r["primaryLanguage"]["name"]
            say["Python + Jupyter" if d in ("Python", "Jupyter Notebook") else d] += 1
    return say.most_common(5)


def diller(ilk):
    s = yazi(28, 48, "Ana diline göre repo sayısı", 24, SOLUK)
    for i, (d, n) in enumerate(ilk):
        y, c = 96 + i * 40, LIMON if i == 0 else MAVI
        s += yazi(28, y, d, 24) + f'<rect x="260" y="{y-15}" width="300" height="14" rx="7" fill="{PANEL}"/>'
        s += f'<rect x="260" y="{y-15}" width="{300*n/ilk[0][1]:.0f}" height="14" rx="7" fill="{c}"/>' + yazi(612, y, n, 24, BEYAZ, 700, 'text-anchor="end"')
    kart("diller-mobil.svg", 640, 84 + len(ilk) * 40, "Ana diline göre repo sayısı: " + ", ".join(f"{d} {n}" for d, n in ilk), s)


def projeler():
    for i, (dosya, ad, satirlar, tekno, not_, renk) in enumerate(PROJELER):
        baslik = f"{ad}: {' '.join(satirlar)}"
        s = yazi(28, 44, ad, 28, renk, 600)
        s += "".join(yazi(28, 82 + j * 30, t, 24, "#dbe4f5") for j, t in enumerate(satirlar))
        s += yazi(28, 152, tekno, 22, SOLUK)
        if not_:
            s += yazi(612, 152, not_, 22, renk, 600, 'text-anchor="end"')
        kart(f"proje-{dosya}-mobil.svg", 640, 176, baslik, s, PANEL)
        # Bilgisayarda soldaki kart sola, sagdaki saga yaslanir; aradaki bosluk bu paydan gelir
        sol = i % 2 * 5
        for ek, g, pay in (("-orta", 560, (0, 0)), ("", 415, (sol, 5 - sol))):
            s = yazi(20, 32, ad, 16, renk, 600)
            s += "".join(yazi(20, 55 + j * 19, t, 14, "#dbe4f5") for j, t in enumerate(satirlar))
            s += yazi(20, 101, tekno, 13, SOLUK)
            if not_:
                s += yazi(g - 20, 101, not_, 13, renk, 600, 'text-anchor="end"')
            kart(f"proje-{dosya}{ek}.svg", g, 118, baslik, s, PANEL, 12, *pay)


def iletisim():
    s = f'<rect x="4" y="4" width="84" height="28" rx="14" fill="{LIMON}"/>' + yazi(46, 23, "LinkedIn", 13, ZEMIN, 600, 'text-anchor="middle"')
    s += yazi(100, 23, "in/" + LINKEDIN, 14, MAVI)
    kart("linkedin.svg", 248, 36, f"LinkedIn: {LINKEDIN}", s, PANEL, 18)


# ---- Bilgisayar (g=860) ve orta (g=560) surumleri: sayfadaki yaziyla ayni boy ----
def giris_genis(k, dosya, g):
    s = yazi(28, 40, ROL, 14, LIMON) + yazi(28, 73, AD, 28, BEYAZ, 600) + yazi(28, 96, OKUL, 14, SOLUK)
    s += f'<clipPath id="a"><rect x="{g-110}" y="40" width="80" height="80" rx="20"/></clipPath><rect x="{g-112}" y="38" width="84" height="84" rx="22" fill="{LIMON}"/>'
    s += f'<image href="{k["avatar"]}" x="{g-110}" y="40" width="80" height="80" clip-path="url(#a)"/>'
    x = 28
    for e in ETIKETLER:
        w = 24 + len(e) * 7.6
        s += f'<rect x="{x:.0f}" y="114" width="{w:.0f}" height="24" rx="12" fill="{PANEL}"/>'
        s += yazi(f"{x + w / 2:.0f}", 131, e, 13, MAVI, 400, 'text-anchor="middle"')
        x += w + 8
    kart(dosya, g, 160, f"{AD}, {ROL}", s, ZEMIN, 12)


def kapsul_genis(haftalar, dosya, g, bas):
    son = [sum(g["contributionCount"] for g in h["contributionDays"]) for h in haftalar[-HAFTA_SAYISI:]]
    enk, en, b = max(max(son), 1), 14, 96
    adim = (g - 28 - en - bas) / (len(son) - 1)  # son kapsul sag kenara 28 kala biter
    s = yazi(28, 72, sum(son), 34, BEYAZ, 600) + yazi(28, 95, f"katkı, son {len(son)} hafta", 14, SOLUK)
    s += yazi(28, 126, f"En yoğun hafta: {max(son)}", 14, LIMON)
    for i, n in enumerate(son):
        x, h = bas + i * adim, (en + n / enk * (b - en)) if n else 0
        renk = LIMON if n == enk else MAVI
        s += f'<rect x="{x:.1f}" y="46" width="{en}" height="{b}" rx="7" fill="{PANEL}"/>'
        if n:
            s += f'<rect x="{x:.1f}" y="{46+b-h:.1f}" width="{en}" height="{h:.1f}" rx="7" fill="{renk}"/>'
        s += yazi(f"{x + en/2:.1f}", 34, n, 13 if enk < 100 else 11, renk if n == enk else SOLUK, 400, 'text-anchor="middle"')
    kart(dosya, g, 164, f"Haftalık katkılar: son {len(son)} haftada {sum(son)} katkı", s, ZEMIN, 12)


def sayilar_genis(k, takvim, dosya, g, sutun):
    aktif = sum(g["contributionCount"] > 0 for h in takvim["weeks"] for g in h["contributionDays"])
    kutular = [("Yıllık katkı", takvim["totalContributions"], MAVI), ("Aktif gün", aktif, LIMON),
               ("Açık repo", k["repositories"]["totalCount"], MAVI), ("Takipçi", k["followers"]["totalCount"], LIMON)]
    s, en = "", (g - 10 * (sutun - 1)) / sutun
    for i, (ad, n, renk) in enumerate(kutular):
        x, y = i % sutun * (en + 10), i // sutun * 58
        s += f'<rect x="{x}" y="{y}" width="{en}" height="48" rx="12" fill="{PANEL}"/>'
        s += yazi(x + 18, y + 29, ad, 14, SOLUK) + yazi(x + en - 18, y + 31, n, 20, renk, 600, 'text-anchor="end"')
    kart(dosya, g, y + 48, ", ".join(f"{a}: {n}" for a, n, _ in kutular), s, "none")


def diller_genis(ilk, dosya, g):
    s = yazi(28, 34, "Ana diline göre repo sayısı", 14, SOLUK)
    for i, (d, n) in enumerate(ilk):
        y, c = 62 + i * 24, LIMON if i == 0 else MAVI
        s += yazi(28, y, d, 14, BEYAZ) + f'<rect x="170" y="{y-8}" width="{g-240}" height="6" rx="3" fill="{PANEL}"/>'
        s += f'<rect x="170" y="{y-8}" width="{(g-240)*n/ilk[0][1]:.0f}" height="6" rx="3" fill="{c}"/>' + yazi(g - 28, y, n, 14, BEYAZ, 600, 'text-anchor="end"')
    kart(dosya, g, 58 + len(ilk) * 24, "Ana diline göre repo sayısı: " + ", ".join(f"{d} {n}" for d, n in ilk), s, ZEMIN, 12)


if __name__ == "__main__":
    k = veri_al()
    # Profil reposunun kendi commit'leri sayilmaz, yoksa her yenileme yenisini tetikler
    durum = {r["name"]: r["pushedAt"] for r in sorted(k["repositories"]["nodes"], key=lambda r: r["name"]) if r["name"] != KULLANICI}
    if "--degistiyse" in sys.argv and DURUM.exists() and json.loads(DURUM.read_text(encoding="utf-8")) == durum:
        print("Yeni commit ya da repo yok, kartlar ayni kaldi.")
        raise SystemExit
    CIKTI.mkdir(exist_ok=True)
    takvim = k["contributionsCollection"]["contributionCalendar"]
    haftalar, ilk = takvim["weeks"], dil_say(k)
    giris(k); kapsul(haftalar); sayilar(k, takvim); diller(ilk); projeler(); iletisim()
    for ek, g, bas, sutun in (("", 860, 220, 4), ("-orta", 560, 190, 2)):
        giris_genis(k, f"giris{ek}.svg", g)
        kapsul_genis(haftalar, f"kapsul{ek}.svg", g, bas)
        sayilar_genis(k, takvim, f"sayilar{ek}.svg", g, sutun)
        diller_genis(ilk, f"diller{ek}.svg", g)
    DURUM.write_text(json.dumps(durum, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("Kartlar hazir:", ", ".join(sorted(p.name for p in CIKTI.glob("*.svg"))))
