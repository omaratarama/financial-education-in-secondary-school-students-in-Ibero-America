#!/usr/bin/env python3
"""Aplica el checkpoint doi_paises_ckpt.json a la base maestra: a los registros que avanzan y
quedaron "Sin señal" les completa Ámbito_geográfico y Países_detectados buscando el país por DOI.

De aquí salió la exclusión geográfica E11 del estudio 01 (fuera de Iberoamérica con evidencia en
metadatos y afiliaciones). Las 7 regiones del programa vienen de regiones.json.
"""
import json, re, os
import openpyxl
from collections import Counter

RAIZ = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA"
RUTA = os.path.join(RAIZ, "03_BASE_BIBLIOGRAFICA", "F03_Base_maestra.xlsx")
CKPT = "/home/z/my-project/scripts/doi_paises_ckpt.json"
M = json.load(open(CKPT))

REGIONES = {
 "América del Norte", "América Central y Caribe", "América del Sur",
 "Europa", "Asia", "África", "Oceanía",
}
def region_de(p):
    for r, ps in REGIONES_BY_P.items():
        if p in ps: return r
    return None

REGIONES_BY_P = json.load(open("/home/z/my-project/scripts/regiones.json"))

wb = openpyxl.load_workbook(RUTA)
ws = wb["Base_maestra"]
filas = list(ws.iter_rows(values_only=True))
hdr_i = next(i for i, f in enumerate(filas[:8]) if f and "ID" in f)
hdr = [str(v) if v else "" for v in filas[hdr_i]]
idx = {h: j for j, h in enumerate(hdr)}
idc, ec, dic = idx["ID"], idx["Estado_selección"], idx["DOI"]
colA = hdr.index("Ámbito_geográfico") + 1
colP = hdr.index("Países_detectados") + 1
AVANZA = {"Potencialmente_elegible", "Pendiente_texto_completo", "Antecedente"}

def ambito_de(paises):
    regiones = {region_de(p) for p in paises if region_de(p)}
    if not regiones: return None
    if len(regiones) == 1: return list(regiones)[0]
    return "Global/multinacional"

stats = Counter()
for i, f in enumerate(filas[hdr_i+1:]):
    if not (f[idc] and str(f[idc]).startswith("EF-")): continue
    fila_xls = hdr_i + 2 + i
    if f[ec] not in AVANZA: continue
    if (ws.cell(row=fila_xls, column=colA).value or "") != "Sin señal": continue
    doi = str(f[dic] or "").strip().lower().replace("https://doi.org/", "")
    paises = M.get(doi) or []
    if not paises:
        stats["sin_países_en_checkpoint"] += 1
        continue
    amb = ambito_de(paises)
    if amb:
        ws.cell(row=fila_xls, column=colA, value=amb)
        ws.cell(row=fila_xls, column=colP, value=", ".join(sorted(paises)))
        stats[f"{amb}|OpenAlex"] += 1

wb.save(RUTA)
print("=== ASIGNACIÓN DESDE CHECKPOINT ===")
for k, v in sorted(stats.items()): print(f"  {v:5d}  {k}")

# distribución final
dist = Counter()
wb2 = openpyxl.load_workbook(RUTA, read_only=True)
ws2 = wb2["Base_maestra"]
for f in list(ws2.iter_rows(values_only=True))[hdr_i+1:]:
    if not (f[idx["ID"]] and str(f[idx["ID"]]).startswith("EF-")): continue
    if f[ec] in AVANZA:
        dist[f[idx["Ámbito_geográfico"]] or "Sin señal"] += 1
print("\n=== DISTRIBUCIÓN FINAL DE LOS QUE AVANZAN ===")
for k, v in dist.most_common(): print(f"  {v:5d}  {k}")
