# Genera assets/trace.svg: angolo di un pendolo forzato e smorzato, usato come figura della home.
# Equazione: theta'' = -(g/L) sin(theta) - gamma*theta' + A cos(w t), integrata con Runge-Kutta 4.
# È una simulazione illustrativa: i parametri sono scelti qui, NON sono i dati dell'articolo sul pendolo.
# Uso, dalla cartella del progetto: python scripts/genera_traccia_pendolo.py
from pathlib import Path

import numpy as np

G = 9.81          # accelerazione di gravità, m/s^2
L = 0.50          # lunghezza, m
GAMMA = 0.13      # smorzamento, 1/s
A = 0.95          # ampiezza della forzante, rad/s^2
W_RATIO = 0.86    # pulsazione forzante / pulsazione propria
THETA0 = 0.0      # angolo iniziale, rad
DURATA = 60.0     # s
DT = 0.005        # s

LARGH, ALT, MARGINE = 1200, 200, 14   # unità del viewBox
PASSO = 8                              # un punto ogni PASSO passi di integrazione

w0 = np.sqrt(G / L)
w = W_RATIO * w0


def f(t, y):
    return np.array([y[1], -w0**2 * np.sin(y[0]) - GAMMA * y[1] + A * np.cos(w * t)])


n = int(DURATA / DT)
t = np.arange(n + 1) * DT
y = np.empty((n + 1, 2))
y[0] = THETA0, 0.0
for i in range(n):
    k1 = f(t[i], y[i])
    k2 = f(t[i] + DT / 2, y[i] + DT / 2 * k1)
    k3 = f(t[i] + DT / 2, y[i] + DT / 2 * k2)
    k4 = f(t[i] + DT, y[i] + DT * k3)
    y[i + 1] = y[i] + DT / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

theta = y[:, 0]
amax = np.abs(theta).max()
xs = t[::PASSO] / DURATA * LARGH
ys = ALT / 2 - theta[::PASSO] / amax * (ALT / 2 - MARGINE)
punti = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(xs, ys))

griglia = "".join(f'<line x1="{x:.0f}" y1="0" x2="{x:.0f}" y2="{ALT}"/>' for x in np.linspace(0, LARGH, 13))
griglia += "".join(f'<line x1="0" y1="{q:.0f}" x2="{LARGH}" y2="{q:.0f}"/>' for q in np.linspace(0, ALT, 5))

svg = (f'<svg viewBox="0 0 {LARGH} {ALT}" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
       f'<g class="trace-grid">{griglia}</g><polyline class="trace-line" points="{punti}"/></svg>\n')
uscita = Path("assets/trace.svg")
uscita.parent.mkdir(exist_ok=True)
uscita.write_text(svg, encoding="utf-8")

# Controllo: a regime il periodo deve coincidere con quello della forzante
coda = t > DURATA * 0.75
s, tc = theta[coda], t[coda]
zeri = tc[:-1][(s[:-1] < 0) & (s[1:] >= 0)]
print(f"ampiezza massima {np.degrees(amax):.1f} gradi, a regime {np.degrees(np.abs(s).max()):.1f} gradi")
print(f"periodo della forzante {2 * np.pi / w:.3f} s, periodo misurato a fine traccia {np.diff(zeri).mean():.3f} s")
print(f"scritto {uscita} ({uscita.stat().st_size / 1024:.0f} kB, {len(xs)} punti)")
