# Estudio 01 — Educación financiera en estudiantes de educación secundaria en Iberoamérica: una revisión sistemática (2016–2026)

README del estudio: qué es, cómo se buscó, cómo se cribó y cómo se construyó todo, desde la
primera ecuación hasta el manuscrito final. El estudio se cerró el 14-dic-2026 con un corpus
final de **140 estudios**.

## Qué hay en esta carpeta

| Carpeta | Contenido |
|---|---|
| `Manuscritos/` | Artículo en español y en inglés, solo HTML autocontenidos (imágenes embebidas) |
| `graficos/ES`, `graficos/EN` | Figura 1 (PRISMA 2020) y Figuras 2A–2D a 300 dpi, en los dos idiomas |
| `tablas/ES`, `tablas/EN` | Matriz de extracción original (base maestra validada, 140×73), matriz de resultados y Tablas 1–6 para copiar |
| `codigos/` | Scripts de búsquedas, cribado y gráficos (detalle en `codigos/README.md`) |

---

## 1. Búsqueda (fases 2–3)

**Cuatro bases, ventana 2016–2026, idiomas ES/EN/PT, tipos Article + Review.** Los términos se
organizaron en tres bloques conceptuales que se combinan igual en todas las bases:

- **A · tema financiero** (EN): `"financial literacy" OR "financial education" OR "financial capability" OR "financial knowledge" OR "financial competence"`
- **A · tema financiero** (ES): `"educación financiera" OR "alfabetización financiera"` · (PT): `"educação financeira" OR "alfabetização financeira" OR "competência financeira"`
- **B · población**: `"secondary school*" OR "secondary education" OR "secondary student*" OR "high school*" OR "upper secondary" OR adolesc* OR teen*` (+ equivalentes es/pt: `"educación secundaria"`, `"escuela secundaria"`, `"ensino médio"`, `"ensino secundário"`, `"educação básica"`)
- **C · contexto escolar** (solo en la ecuación específica): `school* OR classroom OR curriculum OR program* OR intervention* OR teaching OR learning`
- Variante sin tilde de todos los términos es/pt (decisión **D12**): Scopus y WoS no documentan
  si igualan acentos, así que se buscaron ambas formas.

**Ecuaciones ejecutadas (línea única en cada base):**

- Scopus — amplia: `TITLE-ABS-KEY ( ( A ) AND ( B ) ) AND PUBYEAR > 2015 AND PUBYEAR < 2027`; específica: añade `AND ( C )`. Filtros del panel: idioma (EN/ES/PT) y Article + Review.
- Web of Science (Core Collection) — amplia: `TS=(( A ) AND ( B ))`; específica añade `AND ( C )`; Timespan 2016-01-01 a 2026-12-31; idiomas EN/ES/PT; Article + Review.
- ERIC (API pública, sin cuenta) — tres consultas:
  - E2 amplia: `("financial literacy" OR "financial education" OR "financial capability" OR "financial knowledge" OR "financial competence") AND (adolescen* OR teen* OR "high school*" OR "secondary school*" OR "secondary education")`
  - E3 específica: E2 + `AND ( school* OR classroom OR curriculum OR program* OR intervention* OR teaching OR learning )`
  - E1 descriptores: `(subject:"financial literacy" OR subject:"financial education") AND (subject:"secondary school students" OR subject:"high school students" OR subject:"high schools" OR subject:"secondary education" OR subject:"adolescents")`
  - Filtros en la URL: `AND peerreviewed:T AND publicationdateyear:[2016 TO 2026]`
- SciELO (manual; el sitio bloquea automatización con HTTP 403) — una búsqueda por idioma:
  - ES: `("educación financiera" OR "alfabetización financiera") AND ("educación secundaria" OR "escuela secundaria" OR secundaria OR adolesc* OR "educación media")`
  - PT: `("educação financeira" OR "alfabetização financeira" OR "competência financeira") AND ("ensino médio" OR "ensino secundário" OR adolesc* OR "educação básica")`
  - EN: `("financial literacy" OR "financial education" OR "financial capability") AND ("secondary school" OR "high school" OR adolesc* OR teenager*)`
  - Cada ecuación llevaba variante de respaldo sin comodín; año 2016–2026 como filtro del formulario.

**Ejecución y conteos** (todo registrado en el registro de búsquedas del protocolo, con fechas, URLs y capturas):

| Base | Fecha | Registros |
|---|---|---|
| ERIC (API) | 11-dic-2026, 22:20 Lima | 332 (E2 amplia 146 con filtros · crudo 331 · E3 específica 142 · E1 descriptores 44) |
| Scopus | 12-dic-2026 | 579 |
| Web of Science | 12-dic-2026 | 2.183 (export RIS en 3 lotes) |
| SciELO | 12-dic-2026 | 541 (3 lotes CSV, es/pt/en) |
| **Total identificado** | | **3.635** |

Las ecuaciones literales completas (una sola línea, listas para pegar en cada base) se
regeneran con `codigos/busquedas/generar_ecuaciones.py`, que también deja listas las URLs de
ERIC contra el API oficial.

**Importación y deduplicación:** 3.635 → **952 duplicados** retirados → **2.683 únicos**
(Scopus 579 · WoS 2.183 · ERIC 332 · SciELO 541). Deduplicación por DOI y título+año, con
re-chequeo de títulos ~idénticos (Jaccard ≥ 0,80) y, en la verificación final, dos pares más de
la misma obra consolidados (un DOI idéntico en Uniciencia y una versión inglesa del original
portugués en Educação e Pesquisa). Herramienta: `codigos/cribado/deduplicacion_reforzada.py`.

## 2. Cribado (fase 4)

Criterios **E1–E12** de la taxonomía de exclusión usada en todo el programa:

| Código | Motivo |
|---|---|
| E1 | Fuera de tema (no es EF/alfabetización/competencia/conducta financiera) |
| E2 | Población no secundaria (universitarios, primaria, adultos, docentes como foco) |
| E3 | Sin contexto escolar ni adolescentes con EF |
| E4 | Tipo de documento no apto (tesis, congresos, capítulos, editoriales, errata) |
| E5 | Idioma fuera de ES/EN/PT |
| E6 | Publicado antes de 2016 |
| E7 / E8 / E9 | Duplicado de obra · texto no recuperable · registro dudoso (se resuelve en texto completo) |
| E10 | Artículo retractado |
| E11 | Fuera de Iberoamérica (con evidencia en metadatos/afiliaciones) |
| E12 | Sin datos utilizables para la síntesis |

Método (**revisor único**: pre-clasificación con reglas deterministas y revisión manual de los
casos dudosos; no se simulan dos revisores ni kappa):

1. Pasada determinista por metadatos (555 registros con banderas E4/E5/E6/E10 de la fase 3).
2. Pasada de contenido sobre 2.128 registros con las **5 preguntas de cribado** (el primer NO
   excluye), en 12 lotes auditables. Regla conservadora: **la duda avanza**, y toda exclusión
   exige cita literal ≤ 120 caracteres guardada en la nota.
3. Re-cribado del 10 % (216 registros): coincidencia 81,0 %; discrepancias reconciliadas a favor
   de avanzar, y la tasa real se reporta en el manuscrito.
4. Exclusión geográfica E11 con país detectado por DOI (`codigos/cribado/ambito_geografico.py`).

**Flujo (cuadrado por tramos):**

```
3.635 identificados → 952 duplicados → 2.683 cribados (título/abstract)
  → 1.270 excluidos T/A (E2 383 · E4 345 · E1 305 · E6 211 · E3 14 · E5 11 · E10 1)
  → 602 avanzan  (−761 por E11 geográfica; −50 otros: 7 duplicados de obra + 43 antecedentes)
  → 201 recuperados  (401 NO recuperados: 52 de pago · 205 OA no descargable · 143 sin DOI · 1 escaneado)
  → 153 incluidos  (−41 excluidos en texto: E11 40 + E2 1; −7 otros: 4 dudosos E9 + 3 antecedentes)
  → 140 en la síntesis  (−11 en lectura final: E1 3 · E2 1 · E12 7; −2 duplicados de obra consolidados)
```

## 3. Extracción y análisis (fases 6–7)

- Matriz de extracción de 22 campos por estudio (edades, país, idioma y diseño siempre llenos;
  citas literales de la extracción conservadas).
- Clasificaciones por reglas documentadas y reproducibles: `codigos/cribado/reglas_clasificacion.py`
  (clase de estudio con regla estricta de análisis secundario, diseño principal, familias OE2,
  estrategias OE3, instrumentos OE4, dominios OE5, vacíos OE6, idioma y país).
- **Base maestra validada** (`tablas/ES/Matriz_extraccion_original.xlsx`, 140×73): se recalculó
  desde los registros individuales con `codigos/cribado/construir_base_maestra.py`; si el
  recálculo no reproduce los agregados publicados, el script aborta sin escribir nada. Resultado
  de la auditoría: 83 de 84 valores comparables idénticos, la diferencia restante documentada.
- Tablas 1–6 con fórmulas vivas (COUNTIF/SUMPRODUCT) sobre la base: `tablas/ES/Matriz_resultados.xlsx`;
  LibreOffice recalculó las 222 fórmulas con 0 errores.
- Tablas y notas espejo del manuscrito en `tablas/ES/Tablas_1_a_6_para_copiar_y_pegar.xlsx`
  (168 comprobaciones celda a celda, 0 discrepancias).

## 4. Gráficos

- **Figura 1 — PRISMA 2020**: `codigos/graficos/prisma_figura_1.py` (HTML+CSS → Playwright,
  300 dpi, escala de grises). Cifras congeladas del manuscrito, no recalculadas al vuelo.
- **Figura 2A–2D** (año, país/contexto, clase de estudio, idioma):
  `codigos/graficos/figura_2_paneles_es.py` y `figura_2_paneles_en.py` (matplotlib, 300 dpi,
  datos de los agregados verificados). Estilo: valores anotados sobre cada barra, sin bordes
  superiores/derechos, Noto Sans.
- Las versiones finales están en `graficos/ES/` y `graficos/EN/`.

## 5. Manuscrito

- Manuscrito final: 8.499 palabras sin referencias, resumen estructurado de 246 palabras,
  6 tablas + Figura 1 + Figura 2 (paneles A–D) = 8 elementos, abstract bilingüe y
  **57 referencias APA verificadas**.
- Versión en inglés completa (28 páginas, misma maquetación; porcentajes en formato inglés y
  referencias conservadas en su idioma original conforme a APA) y paquete bilingüe ES-EN.
- Los HTML de `Manuscritos/` se generaron con pandoc 3.1.11 (`--embed-resources`) desde los
  Word fuente; verificados por conteo automático (5 imágenes embebidas, 6 tablas, 0 referencias
  externas) y por revisión visual página a página.

## 6. Cómo reproducir

1. Generar los .txt de ecuaciones con `codigos/busquedas/generar_ecuaciones.py` (o copiar las
   de este README) y ejecutar las búsquedas siguiendo la guía del protocolo.
2. Importar a la base maestra y correr `codigos/cribado/deduplicacion_reforzada.py` antes del cribado.
3. Cribar con los criterios y la regla conservadora (guardando la cita literal de cada exclusión).
4. Geolocalizar los registros que avanzan (`codigos/cribado/ambito_geografico.py`) y aplicar la E11.
5. Recuperar textos completos (Unpaywall/OpenAlex/ERIC/URL), registrar cada no-recuperable con E8.
6. Extraer en la plantilla de 22 campos y clasificar con `reglas_clasificacion.py`.
7. Construir la base validada (`construir_base_maestra.py`), generar tablas y figuras, y componer
   el manuscrito final.

Dependencias: Python 3 con `openpyxl`, `matplotlib` y `playwright`. Las rutas internas de los
scripts apuntan a las carpetas del proyecto del momento en que se ejecutaron; ajústalas si lo
corres en otra máquina.

## 7. Decisiones y límites declarados

- Decisiones de protocolo (D01–D12) tomadas y justificadas en el registro del protocolo de búsqueda.
- Revisor único con pre-clasificación por reglas y revisión manual; tasa de estabilidad del
  re-cribado (81 %) reportada tal cual, con reconciliación conservadora.
- Los 401 textos no recuperables quedaron documentados registro a registro (motivo y enlace).
- No se agregan efectos numéricos entre estudios: la síntesis es descriptiva.
