# -*- coding: utf-8 -*-
"""Genera los archivos F02_Ecuaciones_*.txt (Scopus, WoS, ERIC, SciELO) de la v1.1 del estudio 01.

La lógica es tener tres bloques conceptuales (A tema financiero, B población de secundaria,
C contexto escolar) que se combinan igual en las cuatro bases; así las búsquedas quedan
comparables entre sí y el registro no se llena de variantes ajenas al protocolo.

Dos detalles que costaron más de una corrección:
- los términos es/pt van también SIN tilde (decisión D12): Scopus y WoS no documentan si igualan
  acentos, y no íbamos a arriesgar recall por eso;
- en ERIC el campo del API es peerreviewed:T sin guion bajo; con peer_reviewed el API responde
  "undefined field". Las URLs ya están probadas contra el API oficial (12-dic-2026).
"""
import urllib.parse

BASE_DIR = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA/02_BUSQUEDAS/"

# ---------------- Bloques de términos ----------------
A_EN = '"financial literacy" OR "financial education" OR "financial capability" OR "financial knowledge" OR "financial competence"'
A_ES = '"educación financiera" OR "alfabetización financiera"'
A_PT = '"educação financeira" OR "alfabetização financeira" OR "competência financeira"'
A_ES_S = '"educacion financiera" OR "alfabetizacion financiera"'
A_PT_S = '"educacao financeira" OR "alfabetizacao financeira" OR "competencia financeira"'

B_EN = '"secondary school*" OR "secondary education" OR "secondary student*" OR "high school*" OR "upper secondary" OR adolesc* OR teen*'
B_ES = '"educación secundaria" OR "escuela secundaria"'
B_ES_S = '"educacion secundaria" OR "escuela secundaria"'
B_PT = '"ensino médio" OR "ensino secundário"'
B_PT_S = '"ensino medio" OR "ensino secundario"'

C = "school* OR classroom OR curriculum OR program* OR intervention* OR teaching OR learning"

A_Scopus = " OR ".join([A_EN, A_ES, A_PT, A_ES_S, A_PT_S])
B_Scopus = " OR ".join([B_EN, B_ES, B_PT, B_ES_S, B_PT_S])
A_WoS = A_Scopus
B_WoS = B_Scopus

SCOPUS_AMPLIA = (f"TITLE-ABS-KEY ( ( {A_Scopus} ) AND ( {B_Scopus} ) ) "
                 "AND PUBYEAR > 2015 AND PUBYEAR < 2027")
SCOPUS_ESP = (f"TITLE-ABS-KEY ( ( {A_Scopus} ) AND ( {B_Scopus} ) AND ( {C} ) ) "
              "AND PUBYEAR > 2015 AND PUBYEAR < 2027")

WOS_AMPLIA = f"TS=(( {A_WoS} ) AND ( {B_WoS} ))"
WOS_ESP = f"TS=(( {A_WoS} ) AND ( {B_WoS} ) AND ( {C} ))"

# ---------------- ERIC ----------------
E1 = ('(subject:"financial literacy" OR subject:"financial education") AND '
      '(subject:"secondary school students" OR subject:"high school students" OR '
      'subject:"high schools" OR subject:"secondary education" OR subject:"adolescents")')
E2 = ('("financial literacy" OR "financial education" OR "financial capability" OR '
      '"financial knowledge" OR "financial competence") AND (adolescen* OR teen* OR '
      '"high school*" OR "secondary school*" OR "secondary education")')
E3 = E2 + f" AND ( {C} )"
F_ERIC = "peerreviewed:T AND publicationdateyear:[2016 TO 2026]"

def eric_url(q: str, rows: int = 500) -> str:
    fields = "title,author,publicationdateyear,source,ericid,description,subject,peer_reviewed"
    params = {"search": q, "format": "json", "rows": rows, "fields": fields}
    return "https://api.ies.ed.gov/eric/?" + urllib.parse.urlencode(params)

ERIC_URLS = {
    "E2_con_filtros (numFound=146)": eric_url(E2 + " AND " + F_ERIC),
    "E3_con_filtros (numFound=142)": eric_url(E3 + " AND " + F_ERIC),
    "E1_con_filtros (numFound=44)": eric_url(E1 + " AND " + F_ERIC),
    "E2_sin_filtros (numFound=331)": eric_url(E2),
}

# ---------------- Escritura ----------------
SCOPUS = f"""FASE 2 — ECUACIONES DE BÚSQUEDA: SCOPUS
Proyecto: Revisión sistemática sobre educación financiera en estudiantes de educación secundaria
Versión: 1.1 (12-dic-2026, hora Lima) — sustituye a la v1.0 (conservada en versiones/)
Cambios v1.1: (a) se añaden variantes SIN tilde de los términos es/pt (decisión D12, porque
Scopus no documenta equivalencia de acentos); (b) notas de sintaxis verificadas contra
documentación oficial (ver F02_Verificacion_compatibilidad.md).

====================================================================
1. BLOQUES CONCEPTUALES (justificación en F02_Protocolo_de_busqueda.md)
====================================================================
Concepto A (finanzas/educación financiera):
  {A_EN}
  {A_ES}
  {A_PT}
  Variantes sin tilde (D12):
  {A_ES_S}
  {A_PT_S}

Concepto B (población escolar de secundaria):
  {B_EN}
  {B_ES}
  {B_PT}
  Variantes sin tilde (D12):
  {B_ES_S}
  {B_PT_S}

Concepto C (contexto educativo — SOLO en la ecuación específica):
  {C}

Notas de sintaxis verificadas:
- Las frases van entre comillas dobles: en Scopus eso significa FRASE FLEXIBLE (admite plurales
  y variantes de ortografía; el orden de palabras se conserva). Si se quisiera coincidencia
  EXACTA habría que usar llaves {{ }}, pero se mantienen las comillas para no perder recall.
- Comodines: * = varios caracteres, ? = uno; requieren al menos 3 caracteres antes
  (adolesc*, teen*, school* son válidos).
- Se mantienen las comillas dobles estándar (") y no comillas tipográficas: copiar y pegar
  desde este archivo .txt plano evita el problema.
- Acentos: Scopus no documenta si iguala formas con y sin tilde; por eso v1.1 incluye ambas
  (D12). En la ejecución, anotar en el registro si las formas sin tilde aportan resultados nuevos.

====================================================================
2. ECUACIÓN AMPLIA (Concepto A AND Concepto B; SIN concepto C) — PEGAR COMO UNA SOLA LÍNEA
====================================================================
{SCOPUS_AMPLIA}

====================================================================
3. ECUACIÓN ESPECÍFICA (A AND B AND C) — PEGAR COMO UNA SOLA LÍNEA
====================================================================
{SCOPUS_ESP}

====================================================================
4. FILTROS (aplicar en la interfaz, uno a uno, registrando conteos intermedios)
====================================================================
- Idioma (LIMIT-TO): English, Spanish, Portuguese.
  Cláusula equivalente: AND ( LIMIT-TO ( LANGUAGE , "English" ) OR LIMIT-TO ( LANGUAGE , "Spanish" ) OR LIMIT-TO ( LANGUAGE , "Portuguese" ) )
- Tipo de documento (LIMIT-TO): Article ("ar") y Review ("re").
  Cláusula equivalente: AND ( LIMIT-TO ( DOCTYPE , "ar" ) OR LIMIT-TO ( DOCTYPE , "re" ) )
  Registrar también el conteo con Conference Paper ("cp") incluido.
- No filtrar por área temática en la primera pasada.

====================================================================
5. PROCEDIMIENTO DE EJECUCIÓN (reproducible; detallado en F02_GUIA_EJECUCION_BUSQUEDAS.md)
====================================================================
1) Entrar a Scopus (scopus.com) con cuenta institucional.
2) Menú "Search" > "Advanced document search".
3) Pegar la ECUACIÓN AMPLIA tal cual (una sola línea). Ejecutar.
4) ANOTAR: fecha y hora, número de resultados (registro de búsquedas, fila Scopus-amplia).
5) Aplicar filtro de idioma (English, Spanish, Portuguese) y anotar el conteo.
6) Aplicar filtro de tipo de documento (Article, Review) y anotar el conteo.
7) Exportar TODO el conjunto filtrado: Export > CSV; columnas mínimas: Authors, Title, Year,
   Source title, DOI, Link, Abstract, Author Keywords, Index Keywords, Document type, Language.
   Nombre: F03_import_Scopus_amplia_<AAAA-MM-DD>.csv
   Si la interfaz exige lotes, exportar por tandas de hasta 2.000 y conservar todos los archivos.
8) Repetir pasos 3-7 con la ECUACIÓN ESPECÍFICA -> F03_import_Scopus_especifica_<AAAA-MM-DD>.csv
9) Guardar capturas de la Search history y de la pantalla de resultados de cada ecuación.

====================================================================
6. REGISTRO DE EJECUCIÓN
====================================================================
Usar la plantilla única F02_Registro_de_busquedas.xlsx (una fila por búsqueda ejecutada).
Campos obligatorios: fecha/hora, ecuación, campos de búsqueda, filtros, conteos crudo/por
filtro/exportado, archivo generado, URL o captura, observaciones.

====================================================================
7. ESTADO Y PENDIENTES
====================================================================
- Sintaxis verificada contra documentación oficial el 12-dic-2026 (ver
  F02_Verificacion_compatibilidad.md). La EJECUCIÓN FORMAL sigue pendiente (acceso institucional).
- Pendiente de observar en la ejecución: aportación de las variantes sin tilde (D12);
  conteo con Conference Paper incluido.
"""

WOS = f"""FASE 2 — ECUACIONES DE BÚSQUEDA: WEB OF SCIENCE (CORE COLLECTION)
Proyecto: Revisión sistemática sobre educación financiera en estudiantes de educación secundaria
Versión: 1.1 (12-dic-2026, hora Lima) — sustituye a la v1.0 (conservada en versiones/)
Cambios v1.1: (a) variantes SIN tilde añadidas (decisión D12); (b) notas de sintaxis verificadas
contra las reglas oficiales de Web of Science (ver F02_Verificacion_compatibilidad.md).

====================================================================
1. BLOQUES CONCEPTUALES (idénticos a Scopus)
====================================================================
Concepto A (finanzas/educación financiera):
  {A_EN}
  {A_ES}
  {A_PT}
  Variantes sin tilde (D12):
  {A_ES_S}
  {A_PT_S}

Concepto B (población escolar de secundaria):
  {B_EN}
  {B_ES}
  {B_PT}
  Variantes sin tilde (D12):
  {B_ES_S}
  {B_PT_S}

Concepto C (contexto educativo — SOLO en la ecuación específica):
  {C}

Notas de sintaxis verificadas (reglas oficiales de WoS):
- TS= busca título + abstract + palabras clave de autor + KeyWords Plus. PARTCULARIDAD: KeyWords
  Plus se genera a partir de los títulos de las referencias citadas, por lo que un registro puede
  coincidir sin que los términos aparezcan en su título o abstract. Se acepta por recall; si la
  específica diera ruido excesivo, evaluar buscar TI= y AB= por separado (registrar la decisión).
- Comillas dobles " " = frase exacta y DESACTIVAN la lematización para esos términos (deseado:
  "financial literacy" no debe traer "literacy financial" ni variantes de lema).
- Comodines: * = cero o más caracteres; requieren al menos 3 caracteres antes del comodín
  (adolesc*, teen*, school* válidos). Los comodines también desactivan la lematización.
- PY= no puede usarse solo; aquí se combina con TS= o se usa el Timespan de la interfaz (válido).
- No hay límite de operadores booleanos en TS (el límite de 100 operadores aplica solo a ALL=).
- Operadores en MAYÚSCULAS y paréntesis explícitos (la precedencia de WoS es NEAR/x > SAME >
  NOT > AND > OR; las ecuaciones ya usan paréntesis en cada bloque).

====================================================================
2. ECUACIÓN AMPLIA (A AND B) — PEGAR COMO UNA SOLA LÍNEA EN ADVANCED SEARCH
====================================================================
{WOS_AMPLIA}

Ventana temporal: aplicar en la interfaz (Timespan: Custom year range, 2016-01-01 a 2026-12-31).
Alternativa equivalente dentro de la ecuación: añadir al final  AND PY=(2016-2026)

====================================================================
3. ECUACIÓN ESPECÍFICA (A AND B AND C) — PEGAR COMO UNA SOLA LÍNEA
====================================================================
{WOS_ESP}

Ventana temporal: igual que la amplia.

====================================================================
4. FILTROS (interfaz, uno a uno, registrando conteos)
====================================================================
- Collection: Web of Science Core Collection, con SCIE, SSCI, A&HCI y ESCI activos (ESCI contiene
  revistas regionales relevantes). Registrar el conteo si se limita a SSCI+SCIE.
- Document Types: Article y Review (registrar conteo con y sin Conference Paper).
- Languages: English, Spanish, Portuguese.
- No filtrar por Open Access ni por áreas de investigación en la primera pasada.

====================================================================
5. PROCEDIMIENTO DE EJECUCIÓN (reproducible; detallado en F02_GUIA_EJECUCION_BUSQUEDAS.md)
====================================================================
1) Entrar a Web of Science (webofscience.com) con cuenta institucional.
2) Seleccionar "Web of Science Core Collection" (no "All Databases").
3) Abrir "Advanced Search" y pegar la ECUACIÓN AMPLIA (una sola línea).
4) Ajustar Timespan a "Custom year range": 2016-01-01 a 2026-12-31 (o añadir PY=(2016-2026)).
   ANOTAR: fecha y hora, número de resultados.
5) Aplicar filtros de idioma y tipo de documento; anotar conteos intermedios.
6) Exportar: Export > "Other file formats" (o "Web of Science" según versión) > RIS >
   "Full Record" (incluye abstract); máximo 1.000 registros por lote (límite oficial); repetir
   hasta agotar el conjunto. Nombre: F03_import_WOS_amplia_<AAAA-MM-DD>.ris
7) Repetir con la ECUACIÓN ESPECÍFICA -> F03_import_WOS_especifica_<AAAA-MM-DD>.ris
8) Exportar/guardar la Search History (o captura) con los números de set (#1, #2...).

====================================================================
6. REGISTRO DE EJECUCIÓN
====================================================================
Usar la plantilla única F02_Registro_de_busquedas.xlsx (una fila por búsqueda ejecutada).

====================================================================
7. ESTADO Y PENDIENTES
====================================================================
- Sintaxis verificada contra reglas oficiales de WoS el 12-dic-2026. EJECUCIÓN FORMAL pendiente
  (acceso institucional del investigador).
- Confirmar en la ejecución: si la suscripción incluye ESCI; si las frases con comodín
  ("high school*") se aceptan (deben aceptarse según la regla de frases + comodines).
- Si el volumen de la amplia resultara excesivo (>3.000), usar la específica como principal y
  registrar ambas cifras (regla ya fijada en la v1.0).
"""

ERIC = f"""FASE 2 — ECUACIONES DE BÚSQUEDA: ERIC (eric.ed.gov)
Proyecto: Revisión sistemática sobre educación financiera en estudiantes de educación secundaria
Versión: 1.1 (12-dic-2026, hora Lima) — sustituye a la v1.0 (conservada en versiones/)
Cambios v1.1 — CORRECCIÓN IMPORTANTE detectada en la verificación de compatibilidad:
  (a) El campo del API es peerreviewed:T (SIN guion bajo). La URL de la v1.0 usaba
      peer_reviewed:T y devolvía error de Solr ("undefined field"). Corregido.
  (b) Las ecuaciones fueron EJECUTADAS de prueba contra el API oficial el 12-dic-2026:
      todas parsean sin error y los conteos reales están en la sección 7.
  (c) En el SITIO WEB (eric.ed.gov) el filtro de revisión por pares se activa con la casilla
      "Peer reviewed only" de la interfaz — esa vía no usa el campo del API y no cambia.

Nota general: ERIC indexa literatura educativa en inglés; no se esperan resultados en español o
portugués (decisión D09). ERIC es de acceso público: esta búsqueda SÍ puede ejecutarse sin cuenta.

====================================================================
1. BLOQUES CONCEPTUALES
====================================================================
Concepto A: {A_EN}
Concepto B: adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education"
            (variantes por descriptores: "secondary school students", "high school students",
             "high schools", "secondary education", "adolescents")
Concepto C (solo ecuación específica): {C}

Notas de sintaxis verificadas:
- El truncamiento con * funciona (probado en API el 12-dic-2026: la ecuación E2 con adolescen* y
  teen* parsea y devuelve resultados). El FAQ de ERIC indica que el sitio ya recupera variantes
  de forma automática; el * explícito es compatible y se mantiene por reproducibilidad.
- Campos del API: subject:"..." para descriptores; publicationdateyear:[2016 TO 2026] para años;
  peerreviewed:T para revisión por pares (SIN guion bajo).
- En el sitio web, la búsqueda libre acepta las mismas frases con comillas y el *.

====================================================================
2. ECUACIÓN 1 — POR DESCRIPTORES (precisa)
====================================================================
{E1}

====================================================================
3. ECUACIÓN 2 — TEXTO LIBRE (amplia; RECOMENDADA como principal)
====================================================================
{E2}

====================================================================
4. ECUACIÓN 3 — ESPECÍFICA (texto libre + concepto C)
====================================================================
{E3}

FILTROS (mismos para las tres ecuaciones):
- Vía web: casilla "Peer reviewed only" + Publication date 2016 a 2026.
- Vía API: AND peerreviewed:T AND publicationdateyear:[2016 TO 2026]
- NO filtrar por "Full text available on ERIC".

====================================================================
5. PROCEDIMIENTO DE EJECUCIÓN (reproducible; dos vías)
====================================================================
Vía A — Sitio web (eric.ed.gov):
1) Advanced Search.
2) Pegar la ECUACIÓN 2 en el cuadro de búsqueda; activar "Peer reviewed only";
   establecer Publication date 2016-2026.
3) Anotar fecha, hora y número de resultados; capturar pantalla.
4) Exportar: "Download search results" > RIS (o CSV); en la opción de selección de campos
   marcar abstract (description). Nombre: F03_import_ERIC_amplia_<AAAA-MM-DD>.ris
5) Repetir con las Ecuaciones 1 y 3 y registrar los tres conteos.

Vía B — API pública (URLs ya verificadas el 12-dic-2026; pegar tal cual en el navegador o
descargar el JSON; cada URL es reproducible y citable en PRISMA-S):
"""

for k, v in ERIC_URLS.items():
    ERIC += f"- {k}:\n  {v}\n"

ERIC += """
====================================================================
6. REGISTRO DE EJECUCIÓN
====================================================================
Usar la plantilla única F02_Registro_de_busquedas.xlsx (una fila por búsqueda ejecutada).
Si se usa la Vía B, guardar el archivo JSON devuelto con el nombre sugerido para import:
F03_import_ERIC_amplia_<AAAA-MM-DD>.json (se importa en la Fase 3).

====================================================================
7. VERIFICACIÓN DE SINTAXIS YA EJECUTADA (API oficial, 12-dic-2026, ~hora Lima 9:00)
====================================================================
Conteos REALES (numFound) obtenidos al verificar que cada ecuación parsea sin error:
- E1 descriptores + filtros (peer + 2016-2026):      44 registros
- E2 amplia sin filtros:                            331 registros
- E2 amplia solo filtro fecha [2016-2026]:          223 registros
- E2 amplia solo filtro peerreviewed:T:             192 registros
- E2 amplia + filtros completos (FORMAL):           146 registros
- E3 específica + filtros completos (FORMAL):       142 registros
Evidencia cruda: 02_BUSQUEDAS/piloto/f02_verificacion_eric_api.json y
02_BUSQUEDAS/piloto/f02_verificacion_eric_corregida.json
Lectura: volumen plenamente manejable para cribado por título y abstract.
NOTA DE TRAZABILIDAD: estos conteos son verificaciones de sintaxis/viabilidad del API; la
EJECUCIÓN FORMAL de ERIC queda definida por las mismas URLs de la sección 5 (Vía B) o por la
Vía A del sitio web. Registrar la fecha de la ejecución en la plantilla;
si acepta los conteos de la Vía B como ejecución formal, anotarlo así en el registro
(determinista y reproducible por URL).
"""

SCIELO = """FASE 2 — ECUACIONES DE BÚSQUEDA: SciELO (search.scielo.org)
Proyecto: Revisión sistemática sobre educación financiera en estudiantes de educación secundaria
Versión: 1.1 (12-dic-2026, hora Lima) — sustituye a la v1.0 (conservada en versiones/)
Cambios v1.1: (a) confirmados por inspección de la interfaz: el formulario de Búsqueda Avanzada
ofrece los campos Todos los índices / Año de publicación / Autor / Financiador / Periódico /
Resumen (abstract) / Título, y los operadores válidos son AND, OR y AND NOT (en MAYÚSCULAS);
(b) el truncamiento con * NO está documentado oficialmente: se mantienen las ecuaciones con
adolesc* pero se añade una variante de respaldo con formas explícitas; (c) la vía recomendada
es el FORMULARIO de búsqueda avanzada, no la sintaxis ti:/ab: a mano.

ADVERTENCIA DE ACCESO (verificada el 11-dic-2026): search.scielo.org bloquea el acceso
automatizado (HTTP 403). La búsqueda debe ejecutarse MANUALMENTE en el navegador.

====================================================================
1. CÓMO EJECUTAR (vía recomendada: FORMULARIO)
====================================================================
Ruta 1 — Formulario de Búsqueda Avanzada (https://search.scielo.org/advanced/?lang=es):
1) En cada línea del formulario, dejar el selector de campo en "Todos los índices".
2) Línea 1: pegar todo el bloque A del idioma correspondiente (con sus OR).
3) Línea 2: pegar todo el bloque B (con sus OR).
4) Unir las dos líneas con AND (el formulario conecta las líneas con el operador elegido).
5) Añadir el filtro de Año de publicación: 2016 a 2026 (panel o campo del formulario).
6) Ejecutar y anotar conteo; ordenar por relevancia y exportar (RIS/CSV/BibTeX según la
   versión de la interfaz); si la exportación por lotes está limitada, repetir por páginas.

Ruta 2 — Caja única de búsqueda (https://search.scielo.org/?lang=es):
- Pegar la ecuación de una línea (bloque A) AND (bloque B) tal como está escrita aquí.
- Si la interfaz rechaza los paréntesis u operadores, reducir a la ecuación combinada (§5).

Nota sobre campos ti:/ab: la v1.0 proponía consultas ti:/ab: escritas a mano; la interfaz actual
no muestra un constructor de consultas con esa sintaxis, así que esa vía queda como OPCIONAL de
prueba (si se usan, anotar conteo y comparar); la vía del formulario es la oficial y trazable.

====================================================================
2. ECUACIÓN EN ESPAÑOL (amplia)
====================================================================
("educación financiera" OR "alfabetización financiera") AND ("educación secundaria" OR "escuela secundaria" OR secundaria OR adolesc* OR "educación media")

Variante de respaldo sin comodín (si * no funcionara o el conteo diera 0):
("educación financiera" OR "alfabetización financiera") AND ("educación secundaria" OR "escuela secundaria" OR secundaria OR adolescente OR adolescentes OR "educación media")

====================================================================
3. ECUACIÓN EN PORTUGUÉS (amplia)
====================================================================
("educação financeira" OR "alfabetização financeira" OR "competência financeira") AND ("ensino médio" OR "ensino secundário" OR adolesc* OR "educação básica")

Variante de respaldo sin comodín:
("educação financeira" OR "alfabetização financeira" OR "competência financeira") AND ("ensino médio" OR "ensino secundário" OR adolescente OR adolescentes OR adolescência OR "educação básica")

====================================================================
4. ECUACIÓN EN INGLÉS (amplia)
====================================================================
("financial literacy" OR "financial education" OR "financial capability") AND ("secondary school" OR "high school" OR adolesc* OR teenager*)

Variante de respaldo sin comodín:
("financial literacy" OR "financial education" OR "financial capability") AND ("secondary school" OR "high school" OR adolescent OR adolescents OR teenager OR teenagers)

====================================================================
5. ECUACIÓN COMBINADA (una sola pasada, opcional; útil si las ecuaciones por idioma fallan)
====================================================================
("educación financiera" OR "alfabetización financiera" OR "educação financeira" OR "alfabetização financeira" OR "financial literacy" OR "financial education") AND ("secundaria" OR "educación secundaria" OR "ensino médio" OR "ensino secundário" OR "secondary school" OR "high school" OR adolesc*)

====================================================================
6. FILTROS DE LA INTERFAZ
====================================================================
- Colección / región: TODAS (red SciELO completa; no limitar a Brasil).
- Año de publicación: 2016 a 2026 (filtro del formulario/panel).
- Idioma: usar como validación (anotar cuántos resultados por idioma), no como filtro.
- Área temática: no filtrar en la primera pasada.

====================================================================
7. PROCEDIMIENTO DE REGISTRO Y EXPORTACIÓN
====================================================================
1) Para CADA ecuación (es / pt / en / combinada): anotar fecha y hora, conteo de resultados,
   URL completa de la página de resultados (contiene la consulta), y captura de pantalla.
2) Exportar si el botón lo permite: RIS preferido (contiene abstract); si solo hay CSV o BibTeX,
   cualquier formato es aceptable — se mapea en la Fase 3.
   Nombre: F03_import_SciELO_es_<AAAA-MM-DD>.ris  (y _pt_ / _en_ / _combinada_)
3) Si NO hay exportación disponible para una consulta: registrar el conteo y guardar capturas;
   en ese caso la recuperación de registros se hará por colección (Brasil, Colombia, España,
   México, Perú, Chile...) o por copiado asistido, según lo que permita la interfaz.
4) Probar SIEMPRE primero la ecuación con adolesc* y, si el conteo es 0 o absurdo, repetir con
   la variante de respaldo sin comodín; anotar ambas cifras (diferencia = aporte del comodín).

====================================================================
8. REGISTRO DE EJECUCIÓN
====================================================================
Usar la plantilla única F02_Registro_de_busquedas.xlsx (una fila por búsqueda ejecutada).

====================================================================
9. ESTADO Y PENDIENTES
====================================================================
- Ejecución manual pendiente (el sitio bloquea la automatización; intento automatizado: HTTP 403,
  11-dic-2026). Sintaxis de operadores y campos del formulario CONFIRMADA el 12-dic-2026;
  soporte de comodines y formatos de exportación: POR CONFIRMAR en la ejecución real.
- La literatura de SciELO se comparará contra Scopus/WoS en la Fase 3 para documentar el aporte
  exclusivo regional (insumo de la justificación de novedad).
"""

files = {
    "F02_Ecuaciones_Scopus.txt": SCOPUS,
    "F02_Ecuaciones_WOS.txt": WOS,
    "F02_Ecuaciones_ERIC.txt": ERIC,
    "F02_Ecuaciones_SCIELO.txt": SCIELO,
}
for name, content in files.items():
    with open(BASE_DIR + name, "w", encoding="utf-8") as f:
        f.write(content)
    print("escrito:", name, len(content), "caracteres")
