# Sito personale di Eugenio Tufino

Sito statico in Hugo (provato con la versione 0.142.0), senza temi esterni. Testi in inglese, pagina "Per insegnanti" in italiano.
Modello di partenza: la struttura di https://dannycaballero.info/ (grafica e testi sono originali).

## Vedere l'anteprima

Dalla cartella del progetto: `hugo server --renderToMemory`, poi aprire http://localhost:1313

Senza `--renderToMemory` l'anteprima scrive anche in `public/`, comprese le voci da confermare: quella cartella non va mai pubblicata.

## Aggiornare

| Che cosa | Dove |
|---|---|
| Pubblicazioni (tutte le pagine leggono da qui) | `data/publications.yaml` |
| Talk | `data/talks.yaml` |
| Testi delle pagine | `content/*.md` |
| Notizie | un file per notizia in `content/news/` |
| Riquadro "Coming up" (home e News) | nella notizia, aggiungere `when:` (testo) e `until:` (ultimo giorno, AAAA-MM-GG) |
| Email, Scholar, foto, menu | `hugo.yaml` |
| Articoli in evidenza nella home | `selected` in `content/_index.md` |
| Indice delle sezioni in una pagina lunga | `toc: true` nel blocco iniziale della pagina (in italiano anche `tocTitle: In questa pagina`) |

In una notizia `date` è il giorno in cui la si scrive, non quello dell'evento: Hugo non pubblica pagine con data futura.
Passato il giorno `until`, la notizia esce da "Coming up" e compare fra le altre.

Le voci con `confirm: true` si vedono solo nell'anteprima. Quando una voce è confermata, togliere quella riga.

## Controlli

1. `hugo --destination _tmp/public_prod --cleanDestinationDir`
2. `python scripts/controlla_sito.py _tmp/public_prod` (link interni, conteggi, voci da confermare)
3. `python scripts/controlla_riferimenti.py` (DOI e arXiv, richiede la rete)

La curva in home è una misura vera: l'accelerazione di un iOLab che striscia sul banco, figura 1a dell'articolo ISLE
(J. Phys.: Conf. Ser. 2950, 012021, CC BY 4.0). I punti, letti dall'immagine, sono in `scripts/attrito_fig1a.csv`;
la figura si rigenera con `python scripts/genera_traccia_attrito.py`.

## Pubblicare

Il sito è pensato per GitHub Pages, repository `etufino.github.io`, impostazione Settings > Pages > Source: GitHub Actions.
A ogni push su `main`, `.github/workflows/pubblica.yml` ricostruisce il sito e lo mette online. Prima del push fare i controlli qui sopra.
