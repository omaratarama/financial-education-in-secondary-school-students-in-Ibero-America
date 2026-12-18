#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arma BASE_MAESTRA_ESTUDIOS.xlsx: una fila por estudio incluido (140), con TODAS las
clasificaciones recalculadas desde los registros individuales (fase 3 + fase 5 + extracción
+ textos completos) vía reglas_clasificacion.py.

Antes de escribir nada compara el recálculo contra f07_agregados.json (los agregados ya
publicados). Si difiere UNA sola cifra, aborta sin escribir la base y deja el diagnóstico en
fase1_recalculo.json. Así no hay manera de "arreglar a mano" la base sin que salte la alarma.

Salida: hoja Datos (140 x N) + hoja Origen_de_los_datos (de dónde sale cada columna y con qué
regla). La única clasificación manual que no es derivable por reglas (fiabilidad del instrumento
reportada, 3 estudios por lectura) va como dato de entrada, marcada como tal.
"""
import json, os, sys
sys.path.insert(0, "/home/z/my-project/scripts")
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from reglas_clasificacion import cargar_estudios, cargar_textos, clasificar, FAM, ESTR, INSTR, DOM, VAC

RAIZ = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA"
SALIDA_DIR = f"{RAIZ}/09_TABLAS_REPRODUCIBLES"
F07 = f"{RAIZ}/07_RESULTADOS/F07_Tablas_sintesis.xlsx"
LOG = "/home/z/my-project/scripts/fase1_recalculo.json"

os.makedirs(SALIDA_DIR, exist_ok=True)

# ---------- 1) recálculo completo desde registros individuales ----------
print("Cargando estudios, textos y extracción...")
estudios = cargar_estudios()
textos = cargar_textos(estudios)
f06 = json.load(open("/home/z/my-project/scripts/f06_extraccion.json"))
asign, agreg = clasificar(estudios, textos, f06)
print("estudios recalculados:", agreg["n"])

original = json.load(open("/home/z/my-project/scripts/f07_agregados.json"))
iguales = (agreg == original)
audit_fase1 = {
    "f07_agregados_igual_al_recalculado": iguales,
    "n_estudios_recalculado": agreg["n"],
    "n_estudios_original": original["n"],
}
if not iguales:
    # diagnostico de primera diferencia
    def primera_diff(a, b, ruta=""):
        if type(a) != type(b):
            return ruta, a, b
        if isinstance(a, dict):
            for k in sorted(set(a) | set(b)):
                r = primera_diff(a.get(k), b.get(k), f"{ruta}.{k}")
                if r:
                    return r
        elif isinstance(a, list):
            if len(a) != len(b):
                return ruta, f"len {len(a)}", f"len {len(b)}"
            for i, (x, y) in enumerate(zip(a, b)):
                r = primera_diff(x, y, f"{ruta}[{i}]")
                if r:
                    return r
        elif a != b:
            return ruta, a, b
        return None
    d = primera_diff(agreg, original)
    audit_fase1["primera_diferencia"] = d
    print("DIFERENCIA:", d)
    json.dump(audit_fase1, open(LOG, "w"), ensure_ascii=False, indent=1)
    sys.exit("ABORTADO: el recálculo no reproduce f07_agregados.json; no se escribe la base.")
print("RECALCULO = ORIGINAL: True (los agregados OE1–OE6 se reproducen exactamente)")

# ---------- 2) fuentes bibliográficas ----------
from openpyxl import load_workbook
wbb = load_workbook(F07, read_only=True)
wsb = wbb["Bibliografia_final"]
biblio = {}
rows = list(wsb.iter_rows(values_only=True))
hdr = [str(h).strip() if h else "" for h in rows[0]]
ih = {h: i for i, h in enumerate(hdr)}
for r in rows[1:]:
    rid = str(r[ih["ID"]]).strip()
    biblio[rid] = {
        "revista": str(r[ih["Revista / Fuente"]] or ""),
        "doi": str(r[ih["DOI"]] or ""),
        "aporte": str(r[ih["Tipo de aporte a la síntesis"]] or ""),
    }
wbb.close()

matriz = {m["ID"]: m for m in json.load(open("/home/z/my-project/scripts/f07_matriz.json"))}

# ---------- 3) filas de la base maestra ----------
NOTAS_DUP = {
    "EF-0407": "Registro consolidado: se detectó la misma obra en EF-2523 (DOI idéntico, Uniciencia). Se conserva un registro por estudio.",
    "EF-0735": "Registro consolidado: se detectó la misma obra en EF-0364 (versión inglesa del original portugués, Educação e Pesquisa). Se conserva un registro por estudio.",
}

FAM_KEYS = list(FAM.keys())
ESTR_KEYS = list(ESTR.keys())
INS_KEYS = list(INSTR.keys())
DOM_KEYS = list(DOM.keys())
VAC_KEYS = list(VAC.keys())

TEXT_META = [
    ("ID", None), ("Autores", "Autores"), ("Año", "Año"), ("Título", "Título"),
    ("País o contexto", "País/contexto"), ("Idioma", "Idioma"), ("Base de procedencia", "Base"),
    ("Revista / Fuente", None), ("DOI", None), ("Tipo de aporte a la síntesis", None),
    ("Clase de estudio", "Clase de estudio"), ("Diseño principal", "Diseño principal"),
    ("Nivel detectado", "Nivel"), ("Edades", "Edades"), ("Muestra (texto extraído)", "Muestra"),
    ("n de muestra (informado)", None), ("Estrategia / intervención (texto extraído)", "Estrategia"),
    ("Instrumentos (texto extraído)", "Instrumentos"), ("Resultados (texto extraído)", "Resultados"),
    ("Conclusiones (texto extraído)", "Conclusiones"), ("Vacíos declarados (texto extraído)", "Vacíos"),
    ("Dirección del hallazgo", None), ("Fuente documental", None), ("Observaciones de clasificación", None),
]

cols = [c for c, _ in TEXT_META]
cols += [f"Fam: {k}" for k in FAM_KEYS]
cols += [f"Estr: {k}" for k in ESTR_KEYS]
cols += ["Estr: estrategia documentada con cita (campo Intervención de la extracción)"]
cols += [f"Ins: {k}" for k in INS_KEYS]
cols += [f"Dom: {k}" for k in DOM_KEYS]
cols += ["Dir: Efecto o mejora positiva (lenguaje explícito)",
         "Dir: Límites, nulidad o dificultades",
         "Dir: Resultados descriptivos sin lenguaje de efecto",
         "Vac: vacíos declarados por los autores"]
cols += [f"Vac: {k}" for k in VAC_KEYS]
cols += ["Fia: fiabilidad de instrumento reportada (clasificación manual)"]

# Clasificación MANUAL conservada como dato de entrada (no derivable por reglas):
# estudios que declaran fiabilidad del instrumento (alfa de Cronbach / consistencia interna)
# identificados por lectura: Garcia-Santillan (2020); Moreno-Garcia et al. (2022); Altunay (2024)
FIA_MANUAL = {"EF-0194", "EF-0361", "EF-1638"}

ids_orden = sorted(matriz.keys())
assert len(ids_orden) == 140, f"esperados 140, hay {len(ids_orden)}"

filas = []
for rid in ids_orden:
    m = matriz[rid]
    b = biblio.get(rid, {})
    obs = []
    if rid in NOTAS_DUP:
        obs.append(NOTAS_DUP[rid])
    if asign["pais_estudios"].get(rid) == "Sin señal":
        obs.append("País no detectado en el texto (OE1: «Sin señal»); queda fuera del conteo de países.")
    n_all = asign["n_muestra_extraidos"]
    if rid in n_all and rid not in asign["n_muestra"]:
        obs.append("n informado en el texto pero descartado por la regla de rango (8–200.000).")
    if rid in asign["definicion_explicita"]:
        obs.append("Vincula definición/concepto/marco teórico al constructo (OE2).")
    fuente = f"{m['Autores']} ({m['Año']}). {m['Título']}. {b.get('revista','')}".strip()
    if b.get("doi"):
        fuente += f". https://doi.org/{b['doi']}"
    # dirección como texto
    if rid in asign["dir_positivo"]:
        dir_txt = "Efecto o mejora positiva (lenguaje explícito)"
    elif rid in asign["dir_nulo"]:
        dir_txt = "Límites, nulidad o dificultades"
    else:
        dir_txt = "Resultados descriptivos sin lenguaje de efecto"
    fila = {
        "ID": rid, "Autores": m["Autores"], "Año": m["Año"], "Título": m["Título"],
        "País o contexto": m["País/contexto"], "Idioma": m["Idioma"], "Base de procedencia": m["Base"],
        "Revista / Fuente": b.get("revista", ""), "DOI": b.get("doi", ""),
        "Tipo de aporte a la síntesis": b.get("aporte", ""),
        "Clase de estudio": m["Clase de estudio"], "Diseño principal": m["Diseño principal"],
        "Nivel detectado": m["Nivel"], "Edades": m["Edades"], "Muestra (texto extraído)": m["Muestra"],
        "n de muestra (informado)": asign["n_muestra"].get(rid, ""),
        "Estrategia / intervención (texto extraído)": m["Estrategia"],
        "Instrumentos (texto extraído)": m["Instrumentos"],
        "Resultados (texto extraído)": m["Resultados"],
        "Conclusiones (texto extraído)": m["Conclusiones"],
        "Vacíos declarados (texto extraído)": m["Vacíos"],
        "Dirección del hallazgo": dir_txt,
        "Fuente documental": fuente,
        "Observaciones de clasificación": " | ".join(obs),
    }
    for k in FAM_KEYS:
        fila[f"Fam: {k}"] = 1 if rid in set(asign["familias"][k]) else 0
    for k in ESTR_KEYS:
        fila[f"Estr: {k}"] = 1 if rid in set(asign["estrategias"][k]) else 0
    fila["Estr: estrategia documentada con cita (campo Intervención de la extracción)"] = 1 if rid in asign["con_intervencion"] else 0
    for k in INS_KEYS:
        fila[f"Ins: {k}"] = 1 if rid in set(asign["instrumentos"][k]) else 0
    for k in DOM_KEYS:
        fila[f"Dom: {k}"] = 1 if rid in set(asign["dominios"][k]) else 0
    fila["Dir: Efecto o mejora positiva (lenguaje explícito)"] = 1 if rid in asign["dir_positivo"] else 0
    fila["Dir: Límites, nulidad o dificultades"] = 1 if rid in asign["dir_nulo"] else 0
    fila["Dir: Resultados descriptivos sin lenguaje de efecto"] = 1 if rid in asign["dir_descriptivo"] else 0
    fila["Vac: vacíos declarados por los autores"] = 1 if rid in asign["vac_declarado"] else 0
    for k in VAC_KEYS:
        fila[f"Vac: {k}"] = 1 if rid in set(asign["vacios_temas"][k]) else 0
    fila["Fia: fiabilidad de instrumento reportada (clasificación manual)"] = 1 if rid in FIA_MANUAL else 0
    if rid in FIA_MANUAL and "Fiabilidad" not in " ".join(obs):
        obs.append("Fiabilidad del instrumento reportada (alfa de Cronbach o consistencia interna); clasificación manual por lectura, conservada como dato de entrada.")
    filas.append(fila)

assert all(len(f) == len(cols) for f in filas)

# ---------- 4) libro Excel ----------
FIN = Font(name="Sitka Display", size=10)
FHB = Font(name="Sitka Display", size=10, bold=True, color="FFFFFF")
FILL_H = PatternFill("solid", fgColor="595959")
BORDE = Border(*[Side(style="thin", color="BFBFBF")] * 4)
AL_H = Alignment(horizontal="center", vertical="center", wrap_text=True)
AL_D = Alignment(horizontal="left", vertical="top", wrap_text=True)
AL_C = Alignment(horizontal="center", vertical="top")

wb = Workbook()
ws = wb.active
ws.title = "Datos"
ws.append(cols)
for c in ws[1]:
    c.font = FHB; c.fill = FILL_H; c.alignment = AL_H; c.border = BORDE
for f in filas:
    ws.append([f[c] for c in cols])
for r in ws.iter_rows(min_row=2, max_row=141, max_col=len(cols)):
    for c in r:
        c.font = FIN; c.border = BORDE
        c.alignment = AL_C if (c.column <= 3 or str(cols[c.column - 1]).startswith(("Fam:", "Estr:", "Ins:", "Dom:", "Dir:", "Vac:"))) else AL_D
anchos = {"A": 10, "B": 26, "C": 7, "D": 34, "E": 16, "F": 10, "G": 14, "H": 24, "I": 22, "J": 18,
          "K": 18, "L": 16, "M": 20, "N": 16, "O": 24, "P": 10, "Q": 24, "R": 24, "S": 28, "T": 28, "U": 24,
          "V": 22, "W": 36, "X": 30}
for k, v in anchos.items():
    ws.column_dimensions[k].width = v
for j in range(25, len(cols) + 1):
    ws.column_dimensions[get_column_letter(j)].width = 6
ws.freeze_panes = "B2"
ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}141"

# hoja de procedencia
ws2 = wb.create_sheet("Origen_de_los_datos")
PROC = [
    ("Columna", "Fuente de datos", "Regla / tratamiento"),
    ("ID", "F03_Base_maestra.xlsx (hoja Base_maestra) · F07_Tablas_sintesis.xlsx (Matriz_sintesis_140)", "Identificador original del registro; sin renumeración."),
    ("Autores · Año · Título", "F03_Base_maestra.xlsx · Matriz_sintesis_140", "Metadatos bibliográficos del registro incluido."),
    ("País o contexto", "F05_Incluidos.xlsx (países detectados en el texto) · Matriz_sintesis_140", "Primera señal del texto; «Multinacional / regional» si se detectan 4 o más países; «Sin señal» si no hay detección."),
    ("Idioma", "F03 (metadato) · detección lingüística del texto completo (f05_txt)", "Metadato si existe; si no, conteo lingüístico PT/ES/EN (regla documentada)."),
    ("Base de procedencia", "F03_Base_maestra.xlsx", "Web of Science / Scopus / SciELO / ERIC."),
    ("Revista · DOI · Tipo de aporte", "F07_Tablas_sintesis.xlsx (hoja Bibliografia_final)", "Metadatos de la bibliografía final."),
    ("Clase de estudio · Diseño principal", "Reglas de clasificación (reglas_clasificacion.py) sobre texto completo + f06_extraccion.json", "Regla estricta de análisis secundario: exige frase explícita de uso de base externa; jerarquía mixto > experimental > cualitativo/caso > encuesta."),
    ("Nivel · Edades · Muestra · Estrategia · Instrumentos · Resultados · Conclusiones · Vacíos", "F07_Tablas_sintesis.xlsx (Matriz_sintesis_140; citas literales de la extracción F06)", "Campos de la matriz de síntesis publicada, sin reescritura."),
    ("n de muestra (informado)", "f06_extraccion.json (campo muestra) con regla de extracción numérica", "Solo si n es recuperable y está en el rango 8–200.000; en otro caso vacío + observación."),
    ("Fam: … (10 columnas)", "Presencia de términos en el texto completo (reglas OE2)", "Multi-etiqueta 0/1; presencia ≠ definición operativa."),
    ("Estr: … (11 columnas)", "Presencia de términos en el texto completo (reglas OE3); «Familia y entorno» exige coocurrencia en la misma oración con el constructo. La columna «estrategia documentada con cita» proviene del campo Intervención de la extracción F06", "Multi-etiqueta 0/1."),
    ("Ins: … (7 columnas)", "Presencia de términos en el campo Instrumentos de la extracción (OE4)", "Multi-etiqueta 0/1."),
    ("Dom: … · Dir: …", "Presencia de términos en los campos Resultados y Conclusiones (OE5); dirección por lenguaje explícito de efecto", "Multi-etiqueta 0/1; dirección descriptiva = sin lenguaje de efecto."),
    ("Vac: … (9 columnas)", "Presencia de términos en el campo Vacíos de la extracción (OE6)", "Solo estudios que declaran vacíos (57 de 140); multi-etiqueta 0/1."),
    ("Fuente documental", "Construida con Autores (Año). Título. Revista. DOI", "Referencia que respalda la extracción de cada fila."),
]
for fila_p in PROC:
    ws2.append(list(fila_p))
for c in ws2[1]:
    c.font = FHB; c.fill = FILL_H; c.alignment = AL_H; c.border = BORDE
for r in ws2.iter_rows(min_row=2, max_row=len(PROC), max_col=3):
    for c in r:
        c.font = FIN; c.alignment = AL_D; c.border = BORDE
ws2.column_dimensions["A"].width = 34
ws2.column_dimensions["B"].width = 52
ws2.column_dimensions["C"].width = 62
ws2.freeze_panes = "A2"

wb.properties.creator = "Investigador"
out = f"{SALIDA_DIR}/BASE_MAESTRA_ESTUDIOS.xlsx"
wb.save(out)

# ---------- 5) registro de auditoría ----------
bloques = {
    "T1_anios": (sum(agreg["oe1"]["anios"].values()), 140),
    "T1_paises": (sum(agreg["oe1"]["pais_estudios"].values()), 140),
    "T1_idiomas": (sum(agreg["oe1"]["idiomas"].values()), 140),
    "T1_bases": (sum(agreg["oe1"]["bases"].values()), 140),
    "T4_clase": (sum(agreg["oe4"]["clase"].values()), 140),
    "T4_diseno": (sum(agreg["oe4"]["diseno_principal"].values()), 140),
    "T5_direccion": (agreg["oe5"]["mencion_efecto_positivo"], 58),
    "T5_limites": (agreg["oe5"]["mencion_limite_nulo_dificultad"], 9),
    "T5_descriptivo_estricto": (140 - len(set(agreg["oe5"]["ids_positivo"]) | set(agreg["oe5"]["ids_nulo"])), 73),
    "T5_interseccion_pos_nulo": (len(set(agreg["oe5"]["ids_positivo"]) & set(agreg["oe5"]["ids_nulo"])), 0),
    "T4_fiabilidad_manual": (len(FIA_MANUAL), 3),
    "T6_declaran": (agreg["oe6"]["con_vacios_declarados"], 57),
}
audit_fase1["sumas_bloque"] = {k: {"recalculado": v[0], "esperado": v[1], "ok": v[0] == v[1]} for k, v in bloques.items()}
audit_fase1["columnas_base"] = len(cols)
audit_fase1["filas_base"] = len(filas)
audit_fase1["multi_etiqueta"] = {
    "OE2_suma_familias": sum(agreg["oe2"]["familias"].values()),
    "OE3_suma_estrategias": sum(agreg["oe3"]["estrategias_n"].values()),
    "OE5_suma_dominios": sum(agreg["oe5"]["dominios_n"].values()),
    "OE6_suma_temas": sum(agreg["oe6"]["temas_n"].values()),
}
json.dump(audit_fase1, open(LOG, "w"), ensure_ascii=False, indent=1)
print("BASE:", out)
print("columnas:", len(cols), "| filas:", len(filas))
print(json.dumps(audit_fase1, ensure_ascii=False, indent=1))
