# Controlla in rete, in parallelo, i riferimenti di data/publications.yaml:
#  - ogni DOI deve essere registrato (API pubblica di doi.org);
#  - ogni pagina arXiv deve avere un titolo simile a quello nel file dati.
# Uso, dalla cartella del progetto: python scripts/controlla_riferimenti.py
import difflib
import html
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

blocchi = re.split(r"(?m)^- id: ", Path("data/publications.yaml").read_text(encoding="utf-8"))[1:]


def campo(b, nome):
    m = re.search(rf"(?m)^  {nome}: (.+)$", b)
    return m.group(1).strip().strip('"') if m else None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def scarica(url):
    req = urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def controlla(lavoro):
    tipo, chiave, titolo = lavoro
    try:
        if tipo == "doi":
            ok = json.loads(scarica(f"https://doi.org/api/handles/{chiave}"))["responseCode"] == 1
            return ok, tipo, chiave, "registrato" if ok else "NON registrato"
        pagina = scarica(f"https://arxiv.org/abs/{chiave}")
        t = html.unescape(re.search(r'name="citation_title" content="([^"]*)"', pagina).group(1))
        s = difflib.SequenceMatcher(None, norm(titolo), norm(t)).ratio()
        return s > 0.8, tipo, chiave, f"somiglianza {s:.2f} con: {t}"
    except Exception as e:
        return False, tipo, chiave, f"ERRORE {e}"


doi = [("doi", campo(b, "doi"), campo(b, "title")) for b in blocchi if campo(b, "doi")]
arxiv = [("arxiv", campo(b, "arxiv"), campo(b, "title")) for b in blocchi if campo(b, "arxiv")]
with ThreadPoolExecutor(6) as ex_doi, ThreadPoolExecutor(2) as ex_arxiv:
    esiti = list(ex_doi.map(controlla, doi)) + list(ex_arxiv.map(controlla, arxiv))
for ok, tipo, chiave, nota in esiti:
    if not ok or tipo == "arxiv":
        print("ok " if ok else "NO ", tipo, chiave, "|", nota)
print(f"DOI registrati: {sum(e[0] for e in esiti if e[1] == 'doi')} su {len(doi)}; "
      f"arXiv corrispondenti: {sum(e[0] for e in esiti if e[1] == 'arxiv')} su {len(arxiv)}")
print("senza DOI né arXiv:", ", ".join(b.split()[0] for b in blocchi if not campo(b, "doi") and not campo(b, "arxiv")))
