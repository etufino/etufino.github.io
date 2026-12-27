# Controlla il sito generato: link interni, ancore, voci "da confermare", conteggi, id duplicati.
# Uso, dalla cartella del progetto:
#   hugo --destination _tmp/public_prod --cleanDestinationDir
#   python scripts/controlla_sito.py _tmp/public_prod
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://etufino.github.io"
radice = Path(sys.argv[1])
dati = Path("data/publications.yaml").read_text(encoding="utf-8")


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.link, self.id, self.h1, self.voci = [], [], 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.id.append(a["id"])
        if tag in ("a", "link") and a.get("href"):
            self.link.append(a["href"])
        if tag == "img":
            self.link.append(a["src"])
        self.h1 += tag == "h1"
        self.voci += tag == "li" and "data-topic" in a


pagine = {}
for f in radice.rglob("*.html"):
    p = Pagina()
    p.testo = f.read_text(encoding="utf-8")
    p.feed(p.testo)
    pagine[f.relative_to(radice).as_posix()] = p

errori, esterni = [], set()
for nome, p in sorted(pagine.items()):
    if nome != "404.html" and p.h1 != 1:
        errori.append(f"{nome}: {p.h1} elementi h1")
    evidenziate = p.testo.count("aria-current=")
    if evidenziate != (0 if nome in ("index.html", "404.html") else 1):
        errori.append(f"{nome}: {evidenziate} voci di menu evidenziate")
    if len(p.id) != len(set(p.id)):
        errori.append(f"{nome}: id duplicati")
    if "da confermare" in p.testo or "draft-bar" in p.testo:
        errori.append(f"{nome}: contiene contenuti di anteprima")
    if re.search(r"\w@unimore", p.testo) or "mailto:" in p.testo:
        errori.append(f"{nome}: indirizzo email in chiaro")
    if "ZgotmplZ" in p.testo or "raw HTML omitted" in p.testo:
        errori.append(f"{nome}: contenuto bloccato da Hugo")
    if "{{<" in p.testo or "{{&lt;" in p.testo:
        errori.append(f"{nome}: shortcode non interpretato")
    for l in p.link:
        l = l.removeprefix(BASE)
        if l.startswith("#"):
            if l[1:] not in p.id:
                errori.append(f"{nome}: ancora mancante {l}")
        elif l.startswith("/"):
            t = radice / l.lstrip("/").split("#")[0]
            if not (t.is_file() or (t / "index.html").is_file()):
                errori.append(f"{nome}: link interno rotto {l}")
            elif l.startswith("/publications/#") and f'data-filter="{l.split("#")[1]}"' not in pagine["publications/index.html"].testo:
                errori.append(f"{nome}: argomento inesistente {l}")
        elif l.startswith("http"):
            esterni.add(l)
        elif not l.startswith("mailto:"):
            errori.append(f"{nome}: link sospetto {l}")

blocchi = re.split(r"(?m)^- id: ", dati)[1:]
ids = [b.split("\n")[0].strip() for b in blocchi]
da_confermare = sum("\n  confirm: true" in b for b in blocchi)
if len(ids) != len(set(ids)):
    errori.append("publications.yaml: id duplicati")
attese = len(ids) - da_confermare
viste = pagine["publications/index.html"].voci

print(f"pagine HTML: {len(pagine)}")
print(f"voci nel file dati: {len(ids)}, da confermare: {da_confermare}, attese online: {attese}, presenti: {viste}")
if attese != viste:
    errori.append("numero di pubblicazioni diverso dall'atteso")
talk = re.split(r"(?m)^- year: ", Path("data/talks.yaml").read_text(encoding="utf-8"))[1:]
talk_attesi = sum("\n  confirm: true" not in b for b in talk)
talk_visti = pagine["talks/index.html"].testo.count("data-talk")
print(f"talk nel file dati: {len(talk)}, attesi online: {talk_attesi}, presenti: {talk_visti}")
if talk_attesi != talk_visti:
    errori.append("numero di talk diverso dall'atteso")
prossimi = 0
for f in Path("content/news").glob("*.md"):
    fine = re.search(r"(?m)^until: (\d{4}-\d\d-\d\d)$", f.read_text(encoding="utf-8"))
    prossimi += bool(fine) and date.fromisoformat(fine[1]) >= date.today()
mostrati = [pagine[n].testo.count("<li data-until=") for n in ("index.html", "news/index.html")]
print(f"eventi futuri: {prossimi}, mostrati in home e News: {mostrati}")
if mostrati != [min(prossimi, 3)] * 2:
    errori.append("riquadro Coming up diverso dall'atteso")
print(f"link esterni distinti: {len(esterni)} (non aperti da questo script)")
print("\n".join(["ERRORI:"] + errori) if errori else "nessun errore")
sys.exit(bool(errori))
