"""Llena las filas ERIC-01..03 del registro de búsquedas (F02_Registro_de_busquedas.xlsx).

Las tres búsquedas de ERIC se ejecutaron por el API pública (2026-12-11, hora Lima) y quedaron
registradas con la URL exacta de cada llamada: son deterministas, o sea que se pueden re-correr
y dan el mismo resultado (útil si un revisor lo pide).
El crudo 331 de ERIC-01 es la misma ecuación sin filtros, medido aparte solo como referencia.
"""
import openpyxl

RUTA = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA/02_BUSQUEDAS/F02_Registro_de_busquedas.xlsx"
URL_E2 = ("https://api.ies.ed.gov/eric/?search=(%22financial+literacy%22+OR+%22financial+education%22+"
          "OR+%22financial+capability%22+OR+%22financial+knowledge%22+OR+%22financial+competence%22)"
          "+AND+(adolescen*+OR+teen*+OR+%22high+school*%22+OR+%22secondary+school*%22+OR+%22secondary+education%22)"
          "+AND+peerreviewed:T+AND+publicationdateyear:[2016+TO+2026]&format=json&rows=500")
URL_E3 = URL_E2.replace(
    "OR+%22secondary+education%22)+AND+peerreviewed",
    "OR+%22secondary+education%22)+AND+(+school*+OR+classroom+OR+curriculum+OR+program*"
    "+OR+intervention*+OR+teaching+OR+learning+)+AND+peerreviewed")
URL_E1 = ("https://api.ies.ed.gov/eric/?search=(subject:%22financial+literacy%22+OR+subject:%22financial+education%22)"
          "+AND+(subject:%22secondary+school+students%22+OR+subject:%22high+school+students%22"
          "+OR+subject:%22high+schools%22+OR+subject:%22secondary+education%22+OR+subject:%22adolescents%22)"
          "+AND+peerreviewed:T+AND+publicationdateyear:[2016+TO+2026]&format=json&rows=500")

FILAS = [
    # ID, Base, Fecha, Hora, Ecuación/variante, Campos, Filtros, crudo, f.idioma, f.tdocto, final, export, archivos, URL, obs
    ("ERIC-01", "ERIC (eric.ed.gov)", "2026-12-11", "22:20",
     "E2 amplia (texto libre) + filtros", "Búsqueda libre (API: search)",
     "peerreviewed:T + publicationdateyear:[2016 TO 2026]; sin filtro idioma (D09)",
     331, "—", "192 (solo peer)", 146, 146,
     "F03_import_ERIC_amplia_2026-12-11.json", URL_E2,
     "Ejecutada vía API pública oficial (URL determinista, reproducible). "
     "146/146 registros con abstract. Crudo 331 = misma ecuación sin filtros (verificado 12-12-2026 por URL)."),
    ("ERIC-02", "ERIC (eric.ed.gov)", "2026-12-11", "22:20",
     "E3 específica (A+B+C) + filtros", "Búsqueda libre (API: search)",
     "peerreviewed:T + publicationdateyear:[2016 TO 2026]",
     "—", "—", "—", 142, 142,
     "F03_import_ERIC_especifica_2026-12-11.json", URL_E3,
     "Ejecutada vía API pública oficial. 142/142 registros con abstract. "
     "Crudo sin filtros no medido (—)."),
    ("ERIC-03", "ERIC (eric.ed.gov)", "2026-12-11", "22:20",
     "E1 por descriptores (subject:) + filtros", "subject:\"...\"",
     "peerreviewed:T + publicationdateyear:[2016 TO 2026]",
     "—", "—", "—", 44, 44,
     "F03_import_ERIC_descriptores_2026-12-11.json", URL_E1,
     "Ejecutada vía API pública oficial. 44/44 registros con abstract. "
     "Crudo sin filtros no medido (—)."),
]

wb = openpyxl.load_workbook(RUTA)
ws = wb["Registro"]
fila = 5  # la fila 4 es el encabezado
for datos in FILAS:
    for col, valor in enumerate(datos, start=2):  # B=2 ... P=16
        c = ws.cell(row=fila, column=col, value=valor)
        c.alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top")
    fila += 1
wb.save(RUTA)

# Verificación
wb2 = openpyxl.load_workbook(RUTA)
ws2 = wb2["Registro"]
for r in range(5, 8):
    print([ws2.cell(row=r, column=c).value for c in range(2, 8)])
print("OK — filas ERIC-01..03 escritas")
