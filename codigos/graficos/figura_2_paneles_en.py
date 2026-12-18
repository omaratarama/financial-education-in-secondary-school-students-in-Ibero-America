#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""La misma Figura 2 pero en inglés (Figure 2A-2D) para el manuscrito EN.
Mismos datos y mismo estilo que la versión en español; lo único que cambia son los títulos de los
paneles y las categorías traducidas (países y clase de estudio van por diccionario fijo de mapeo,
así la traducción queda determinista y no depende de nada externo). n = 140.
"""
import os, json
from playwright.sync_api import sync_playwright
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

R1 = "/home/z/my-project/download/PROGRAMA_REVISIONES_SISTEMATICAS/INVESTIGACION_01_EDUCACION_FINANCIERA_SECUNDARIA"
PRISMA_OUT = f"{R1}/04_SELECCION/EN/Figura_1_PRISMA_2020_flow_diagram_300dpi.png"
PANELS_OUT = f"{R1}/07_RESULTADOS/EN"
os.makedirs(os.path.dirname(PRISMA_OUT), exist_ok=True)
os.makedirs(PANELS_OUT, exist_ok=True)

# ─────────────────────────── PRISMA EN ───────────────────────────
HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:'Helvetica Neue', Arial, sans-serif; background:#FFFFFF; color:#1A1A1A; padding:36px; }
  .titulo { font-size:24px; font-weight:700; text-align:center; margin-bottom:6px; }
  .subtitulo { font-size:14px; color:#666666; text-align:center; margin-bottom:28px; }
  .marco { display:grid; grid-template-columns:150px 1fr 1fr; column-gap:28px; align-items:stretch; }
  .rail { display:flex; flex-direction:column; }
  .rail .fase { flex:1; display:flex; align-items:center; justify-content:center;
      border-right:3px solid #4D4D4D; color:#1A1A1A; font-weight:700; font-size:14px;
      letter-spacing:0.5px; text-transform:uppercase; padding:8px 12px 8px 6px; }
  .fase-1 { background:#F2F2F2; } .fase-2 { background:#E9E9E9; } .fase-3 { background:#E0E0E0; } .fase-4 { background:#D7D7D7; }
  .caja { background:#F7F7F7; border:2px solid #4D4D4D; border-radius:10px; padding:14px 18px;
      text-align:center; font-size:15px; line-height:1.5; }
  .caja b { font-size:16px; }
  .caja.detalle { background:#F5F5F5; border:1px solid #999999; font-size:13px; color:#333333;
      margin-top:8px; text-align:left; padding:10px 14px; }
  .caja.terminal { background:#EFEFEF; border-color:#1A1A1A; }
  .caja.final { background:#E4E4E4; border-color:#000000; border-width:3px; }
  .excl { background:#FFFFFF; border:2px dashed #8C8C8C; border-radius:10px; padding:12px 14px;
      font-size:13.5px; line-height:1.5; color:#333333; }
  .excl b { font-size:14px; color:#1A1A1A; }
  .excl.gris { background:#FAFAFA; border-color:#B3B3B3; }
  .flecha-v { text-align:center; color:#7A7A7A; font-size:22px; line-height:1; margin:6px 0; }
  .excl-wrap { display:flex; align-items:center; }
  .excl-wrap .linea { width:26px; border-top:2px dashed #A6A6A6; flex:none; }
</style></head><body>
  <div class="titulo">PRISMA 2020 flow diagram — systematic review (final bibliography)</div>
  <div class="subtitulo">Financial education in secondary school students (2016–2026) · Ibero-American scope</div>

  <div class="marco">
    <div class="rail">
      <div class="fase fase-1">Identification</div>
      <div class="fase fase-2">Screening</div>
      <div class="fase fase-3">Retrieval and eligibility</div>
      <div class="fase fase-4">Included</div>
    </div>

    <div class="col-main" style="display:flex; flex-direction:column; align-items:stretch;">
      <div class="caja"><b>Records identified in the 4 databases</b><br>(n = 3,635)</div>
      <div class="caja detalle">Scopus (n = 579) · Web of Science (n = 2,183) · ERIC (n = 332) · SciELO (n = 541)</div>
      <div class="flecha-v">↓</div>
      <div class="caja" style="background:#FAFAFA; border-color:#A6A6A6;"><b>Records removed before screening</b><br>Duplicates (n = 952)</div>
      <div class="flecha-v">↓</div>
      <div class="caja"><b>Records screened (title/abstract)</b><br>(n = 2,683)</div>
      <div class="flecha-v">↓</div>
      <div class="caja"><b>Records advancing to full text</b><br>(n = 602)</div>
      <div class="flecha-v">↓</div>
      <div class="caja"><b>Reports assessed for eligibility (full text)</b><br>(n = 201)</div>
      <div class="flecha-v">↓</div>
      <div class="caja terminal"><b>Studies included in the review</b><br>(n = 153)</div>
      <div class="flecha-v">↓</div>
      <div class="caja final"><b>Studies included in the SYNTHESIS (final bibliography)</b><br>(n = 140)</div>
    </div>

    <div class="col-excl" style="display:flex; flex-direction:column;">
      <div style="flex:0.9"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluded in title/abstract screening</b> (n = 1,270)<br>
        <span style="font-size:12.5px;">E2 non-secondary population (383) · E4 document type (345) ·
        E1 off-topic (305) · E6 date (211) · E3 context (14) · E5 language (11) · E10 retracted (1)</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluded by geographic scope E11</b> (n = 761)<br>
        <span style="font-size:12.5px;">Outside Ibero-America, with evidence in metadata and affiliations.</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl gris" style="flex:1;"><b>Others removed from the pool</b> (n = 50)<br>
        <span style="font-size:12.5px;">Duplicates of the same work consolidated (7) ·
        background studies separated at screening (43).</span></div></div>
      <div style="flex:1"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Reports NOT retrieved</b> (n = 401)<br>
        <span style="font-size:12.5px;">Paywalled with no open access route (52, researcher's decision) ·
        OA not automatically downloadable (205) · no DOI no download (143) · scanned PDF (1).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluded with reason verified in text</b> (n = 41)<br>
        <span style="font-size:12.5px;">E11 outside Ibero-America verified (40) · E2 university population (1).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl gris" style="flex:1;"><b>Others removed at eligibility</b> (n = 7)<br>
        <span style="font-size:12.5px;">E9 uncertain excluded by the researcher's decision (4) ·
        background studies separated at full text (3).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluded at final relevance and data reading</b> (n = 11)<br>
        <span style="font-size:12.5px;">E1 off-topic (3) · E2 primary-school population (1) ·
        E12 no usable data for the synthesis (7).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl gris" style="flex:1;"><b>Duplicates of the same work consolidated</b> (n = 2)<br>
        <span style="font-size:12.5px;">E7 same work detected in the final verification: two pairs of records
        corresponding to the same study in different language versions or with an identical DOI.
        The unit of analysis is the study; one record per study is retained.</span></div></div>
      <div style="flex:0.9"></div>
    </div>
  </div>
</body></html>"""

tmp = "/tmp/prisma_est01_en.html"
open(tmp, "w", encoding="utf-8").write(HTML)
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1500, "height": 1900}, device_scale_factor=2)
    page.goto("file://" + tmp)
    page.wait_for_timeout(400)
    el = page.locator("body")
    bb = el.bounding_box()
    page.set_viewport_size({"width": int(bb["width"]) + 40, "height": int(bb["height"]) + 40})
    page.wait_for_timeout(200)
    el.screenshot(path=PRISMA_OUT)
    b.close()
im = Image.open(PRISMA_OUT)
im.save(PRISMA_OUT, dpi=(300, 300))
print("OK PRISMA EN", PRISMA_OUT, im.size)

# ─────────────────────────── Paneles 2A-2D EN ───────────────────────────
fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
plt.rcParams['font.sans-serif'] = ['Noto Sans SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

ag = json.load(open("/home/z/my-project/scripts/f07_agregados.json"))
NEGRO = "#1A1A1A"; GRIS_OSC = "#3F3F3F"; GRIS_MED = "#7A7A7A"; GRIS_BORDE = "#B3B3B3"

PAIS_EN = {"Brasil": "Brazil", "México": "Mexico", "España": "Spain", "Colombia": "Colombia",
           "Perú": "Peru", "Multinacional / regional": "Multinational / regional", "Ecuador": "Ecuador",
           "Chile": "Chile", "Portugal": "Portugal", "Puerto Rico": "Puerto Rico", "Costa Rica": "Costa Rica"}
CLASE_EN = {"Empírico de campo / documental": "Field / documentary empirical",
            "Análisis secundario (base de datos)": "Secondary analysis (database)",
            "Diseño no informado": "Design not reported"}
IDIOMA_EN = {"Portugués": "Portuguese", "Inglés": "English", "Español": "Spanish"}

def estilo(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9)

# Panel A
o = ag["oe1"]["anios"]
fig, ax = plt.subplots(figsize=(7.6, 4.6), constrained_layout=True)
ax.bar(list(o.keys()), list(o.values()), color=GRIS_OSC, edgecolor="white")
ax.set_title("Panel A. Studies by publication year (n = 140)", fontsize=12, color=NEGRO, fontweight="bold")
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate(o.values()):
    ax.text(i, v + 0.4, str(v), ha="center", fontsize=8.5, color=GRIS_OSC)
estilo(ax)
fig.savefig(f"{PANELS_OUT}/Figura_2A_Studies_by_year_300dpi.png", dpi=300)
plt.close(fig)

# Panel B
o = ag["oe1"]["pais_estudios"]
items = [(PAIS_EN.get(k, k), v) for k, v in o.items()]
fig, ax = plt.subplots(figsize=(7.6, 5.4), constrained_layout=True)
ax.barh([k for k, _ in items][::-1], [v for _, v in items][::-1], color=GRIS_OSC, edgecolor="white")
ax.set_title("Panel B. Studies by country or context (first country detected; n = 140)",
             fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate([v for _, v in items][::-1]):
    ax.text(v + 1, i, str(v), va="center", fontsize=8.5, color=GRIS_OSC)
estilo(ax)
fig.savefig(f"{PANELS_OUT}/Figura_2B_Studies_by_country_300dpi.png", dpi=300)
plt.close(fig)

# Panel C
o = ag["oe4"]["clase"]
labels = [CLASE_EN.get(k, k) for k in list(o.keys())][::-1]
vals = list(o.values())[::-1]
fig, ax = plt.subplots(figsize=(7.6, 3.8), constrained_layout=True)
ax.barh(labels, vals, color=[GRIS_MED, GRIS_OSC, NEGRO][:len(vals)], edgecolor="white", height=0.55)
ax.set_title("Panel C. Type of study\n(strict secondary-analysis rule; n = 140)",
             fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="x", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate(vals):
    pct = v / ag["n"] * 100
    ax.text(v + 1.5, i, f"{v} ({pct:.0f}%)", va="center", fontsize=9, color=GRIS_OSC)
ax.set_xlim(0, max(vals) * 1.22)
ax.tick_params(labelsize=9.5)
estilo(ax)
fig.savefig(f"{PANELS_OUT}/Figura_2C_Type_of_study_300dpi.png", dpi=300)
plt.close(fig)

# Panel D
o = ag["oe1"]["idiomas"]
o = {IDIOMA_EN.get(k, k): v for k, v in o.items()}
fig, ax = plt.subplots(figsize=(7.6, 3.8), constrained_layout=True)
ax.bar(list(o.keys()), list(o.values()), color=[NEGRO, GRIS_OSC, GRIS_MED][:len(o)],
       edgecolor="white", width=0.5)
ax.set_title("Panel D. Language of the full text (n = 140)", fontsize=12, color=NEGRO, fontweight="bold")
ax.grid(axis="y", alpha=0.3, color=GRIS_BORDE)
ax.set_axisbelow(True)
for i, v in enumerate(o.values()):
    ax.text(i, v + 1.2, str(v), ha="center", fontsize=9.5, color=GRIS_OSC)
ax.set_ylim(0, max(o.values()) * 1.12)
estilo(ax)
fig.savefig(f"{PANELS_OUT}/Figura_2D_Language_300dpi.png", dpi=300)
plt.close(fig)

print("OK paneles EN en", PANELS_OUT)
