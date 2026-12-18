#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figura 2 del manuscrito en cuatro paneles independientes (A-D), un PNG por panel a 300 dpi:
A por año de publicación, B por país o contexto, C clase de estudio (regla estricta de análisis
secundario) y D idioma del texto completo. Los cuatro comparten el número de figura en el manuscrito.

Datos leídos de f07_agregados.json (los agregados ya verificados), n = 140.
Estilo del programa: escala de grises, valores anotados sobre cada barra, sin bordes arriba/derecha.
constrained_layout=True y nada de tight_layout ni savefig con bbox_inches (recortan las leyendas).
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
plt.rcParams['font.sans-serif'] = ['Noto Sans SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

ag = json.load(open("/home/z/my-project/scripts/f07_agregados.json"))
OUT = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA/07_RESULTADOS"

NEGRO = "#1A1A1A"
GRIS_OSC = "#3F3F3F"
GRIS_MED = "#7A7A7A"
GRIS_BORDE = "#B3B3B3"


def estilo(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)


# ---------- Panel A: por año ----------
o = ag["oe1"]["anios"]
fig, ax = plt.subplots(figsize=(7.6, 4.6), constrained_layout=True)
ax.bar(list(o.keys()), list(o.values()), color=GRIS_OSC, edgecolor="white")
ax.set_title("Panel A. Estudios por año de publicación (n = 140)", fontsize=12, color=NEGRO, fontweight="bold")
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate(o.values()):
    ax.text(i, v + 0.4, str(v), ha="center", fontsize=8.5, color=GRIS_OSC)
estilo(ax)
fig.savefig(f"{OUT}/F07_Figura_panorama_2A.png", dpi=300)
plt.close(fig)

# ---------- Panel B: por país ----------
o = ag["oe1"]["pais_estudios"]
items = list(o.items())
fig, ax = plt.subplots(figsize=(7.6, 5.4), constrained_layout=True)
ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1], color=GRIS_OSC, edgecolor="white")
ax.set_title("Panel B. Estudios por país o contexto (primer país detectado; n = 140)",
             fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate([v for _, v in items][::-1]):
    ax.text(v + 1, i, str(v), va="center", fontsize=8.5, color=GRIS_OSC)
estilo(ax)
fig.savefig(f"{OUT}/F07_Figura_panorama_2B.png", dpi=300)
plt.close(fig)

# ---------- Panel C: clase de estudio ----------
o = ag["oe4"]["clase"]
labels = list(o.keys())[::-1]
vals = list(o.values())[::-1]
fig, ax = plt.subplots(figsize=(7.6, 3.8), constrained_layout=True)
ax.barh(labels, vals, color=[GRIS_MED, GRIS_OSC, NEGRO][:len(vals)], edgecolor="white", height=0.55)
ax.set_title("Panel C. Clase de estudio\n(regla estricta de análisis secundario; n = 140)",
             fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate(vals):
    pct = v / ag["n"] * 100
    ax.text(v + 1.5, i, f"{v} ({pct:.0f} %)", va="center", fontsize=9, color=GRIS_OSC)
ax.set_xlim(0, max(vals) * 1.22)
ax.tick_params(labelsize=9.5)
estilo(ax)
fig.savefig(f"{OUT}/F07_Figura_panorama_2C.png", dpi=300)
plt.close(fig)

# ---------- Panel D: idioma ----------
o = ag["oe1"]["idiomas"]
fig, ax = plt.subplots(figsize=(7.6, 3.8), constrained_layout=True)
ax.bar(list(o.keys()), list(o.values()), color=[NEGRO, GRIS_OSC, GRIS_MED][:len(o)],
       edgecolor="white", width=0.5)
ax.set_title("Panel D. Idioma del texto completo (n = 140)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="y", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate(o.values()):
    ax.text(i, v + 1.2, str(v), ha="center", fontsize=9.5, color=GRIS_OSC)
ax.set_ylim(0, max(o.values()) * 1.12)
estilo(ax)
fig.savefig(f"{OUT}/F07_Figura_panorama_2D.png", dpi=300)
plt.close(fig)

print("OK: 4 paneles en", OUT)
