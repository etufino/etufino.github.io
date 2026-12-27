# Genera assets/trace.svg: accelerazione di un iOLab spinto a mano e lasciato strisciare sul banco (figura della home).
# Fonte: figura 1a di E. Tufino, P. Onorato, S. Oss, J. Phys.: Conf. Ser. 2950 (2025) 012021,
#        doi 10.1088/1742-6596/2950/1/012021, licenza CC BY 4.0.
# I dati grezzi non sono disponibili qui: i punti sono letti dall'immagine della figura (circa 1 punto ogni 2,4 ms).
#
# Uso, dalla cartella del progetto:
#   python scripts/genera_traccia_attrito.py                 ridisegna l'SVG da scripts/attrito_fig1a.csv
#   python scripts/genera_traccia_attrito.py figura.png      rilegge prima i punti dall'immagine (729 x 380 pixel)
import sys
from pathlib import Path

import numpy as np

CSV = Path("scripts/attrito_fig1a.csv")
SVG = Path("assets/trace.svg")

# Calibrazione, in pixel dell'immagine: tacche dei tempi a 1,0 s e 2,2 s, linee orizzontali a 8 e -4 m/s^2
X1, X2 = 180.0, 677.0
Y8, YM4 = 116.0, 307.0
FASCIA = (467, 589)            # colonne della parte evidenziata
MEDIA, DURATA = -3.224, 0.29915  # valori scritti nella figura: m/s^2, s

T0, T1 = 0.9, 2.3              # finestra mostrata, s
A0, A1 = -6.0, 10.0            # m/s^2
DIV_T, DIV_A = 0.1, 4.0        # lato di un quadretto: s, m/s^2
LARGH, ALT = 1200, 200         # unità del viewBox


def area(y, x):
    return float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(x)))


def leggi(immagine):
    from PIL import Image
    a = np.asarray(Image.open(immagine).convert("RGB")).astype(int)
    assert a.shape[:2] == (380, 729), "la calibrazione vale solo per l'immagine da 729 x 380 pixel"
    r, b = a[..., 0], a[..., 2]
    blu = (b - r > 70) & (r < 140)
    blu[:100] = blu[316:] = False   # sopra ci sono le scritte, sotto l'asse
    px = np.flatnonzero(blu.any(axis=0))
    py = [np.flatnonzero(blu[:, x])[[0, -1]].mean() for x in px]   # centro della linea in ogni colonna
    t = 1.0 + (px - X1) * 1.2 / (X2 - X1)
    acc = 8.0 - (np.array(py) - Y8) * 12.0 / (YM4 - Y8)
    np.savetxt(CSV, np.column_stack([t, acc]), fmt="%.4f", delimiter=",", header="t_s,a_m_s2", comments="")


if len(sys.argv) > 1:
    leggi(sys.argv[1])
t, acc = np.loadtxt(CSV, delimiter=",", skiprows=1, unpack=True)

# Controlli con i valori stampati nella figura e con la fisica (parte da fermo e torna fermo)
f0, f1 = (1.0 + (c - X1) * 1.2 / (X2 - X1) for c in FASCIA)
s = (t >= f0) & (t <= f1)
print(f"punti letti: {len(t)}, da {t[0]:.2f} a {t[-1]:.2f} s")
print(f"fascia: durata {f1 - f0:.3f} s (figura {DURATA:.3f}), "
      f"media {area(acc[s], t[s]) / np.ptp(t[s]):.3f} m/s^2 (figura {MEDIA})")
print(f"velocita guadagnata nella spinta {area(np.clip(acc, 0, None), t):.2f} m/s, "
      f"persa dopo {area(np.clip(acc, None, 0), t):.2f} m/s")


def X(v):
    return (v - T0) / (T1 - T0) * LARGH


def Y(v):
    return (A1 - v) / (A1 - A0) * ALT


m = (t >= T0) & (t <= T1)
punti = " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in zip(t[m], acc[m]))
griglia = "".join(f'<line x1="{X(v):.0f}" y1="0" x2="{X(v):.0f}" y2="{ALT}"/>' for v in np.arange(T0, T1 + 1e-6, DIV_T))
griglia += "".join(f'<line x1="0" y1="{Y(v):.0f}" x2="{LARGH}" y2="{Y(v):.0f}"/>' for v in np.arange(-4, A1, DIV_A))
SVG.write_text(
    f'<svg viewBox="0 0 {LARGH} {ALT}" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
    f'<rect class="trace-band" x="{X(f0):.1f}" y="0" width="{X(f1) - X(f0):.1f}" height="{ALT}"/>'
    f'<g class="trace-grid">{griglia}</g><polyline class="trace-line" points="{punti}"/></svg>\n', encoding="utf-8")
print(f"scritto {SVG} ({SVG.stat().st_size / 1024:.0f} kB); fascia da {100 * X(f0) / LARGH:.1f}% a {100 * X(f1) / LARGH:.1f}%")
