# Código del Estudio 01 — búsquedas, cribado y gráficos

Aquí están los scripts que se usaron en el proceso de la revisión, separados de todo lo demás.
No hay nada de construcción de texto del manuscrito: solo las búsquedas, el cribado y los
gráficos. Los archivos están tal cual se ejecutaron en diciembre de 2026; las rutas internas
apuntan a las carpetas del proyecto de esa fecha, así que si se corre en otra máquina hay que
ajustar la carpeta raíz de cada script.

## busquedas/
- `generar_ecuaciones.py` — genera los .txt de ecuaciones v1.1 (Scopus, WoS, ERIC, SciELO) desde
  los bloques conceptuales A/B/C. Incluye las variantes sin tilde (decisión D12) y las URLs de
  ERIC ya probadas contra el API oficial.
- `registro_eric_api.py` — llena las filas ERIC-01..03 del registro de búsquedas con las URLs
  reales de la ejecución (2026-12-11, hora Lima).

## cribado/
- `deduplicacion_reforzada.py` — chequeo de duplicados por DOI exacto, título normalizado y
  versiones lingüísticas de la misma obra (lección L2 del estudio). Solo señala candidatos;
  la consolidación se revisa a mano antes de fusionar.
- `reglas_clasificacion.py` — reglas documentadas que clasifican cada estudio incluido: clase de
  estudio (regla estricta de análisis secundario), diseño principal, familias OE2, estrategias
  OE3, instrumentos OE4, dominios OE5 y vacíos OE6, más idioma y país.
- `construir_base_maestra.py` — recalcula TODAS las clasificaciones desde los registros
  individuales y arma la base maestra validada (140 filas). Aborta sin escribir si el recálculo
  no reproduce exactamente los agregados publicados.
- `ambito_geografico.py` — completa país/región por DOI en los registros sin señal; de aquí salió
  la evidencia de la exclusión geográfica E11 (761 registros fuera de Iberoamérica).

## graficos/
- `prisma_figura_1.py` — Figura 1: diagrama PRISMA 2020 (HTML + Playwright, 300 dpi, escala de
  grises). Cifras congeladas: 3.635 -> 2.683 -> 602 -> 201 -> 153 -> 140.
- `figura_2_paneles_es.py` — Figura 2 A-D en español: año, país/contexto, clase de estudio e
  idioma (matplotlib, 300 dpi, datos de f07_agregados.json).
- `figura_2_paneles_en.py` — Figure 2 A-D en inglés: mismos datos, títulos y categorías
  traducidos con diccionario fijo.

## Dependencias
Python 3 con `openpyxl`, `matplotlib` y `playwright` (navegador chromium instalado con
`playwright install chromium`). Las fuentes de matplotlib son Noto Sans SC + DejaVu Sans.

## Notas
- Las cifras PRISMA van congeladas dentro de los scripts de gráficos a propósito: son las del
  manuscrito final, no un cálculo al vuelo.
- El resto del pipeline (tablas 1–6 con fórmulas vivas, espejo del Word, manuscrito EN) no
  entra aquí porque no es cribado ni gráficos.
