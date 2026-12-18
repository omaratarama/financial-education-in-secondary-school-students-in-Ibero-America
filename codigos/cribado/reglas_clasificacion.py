#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reglas de clasificación de los 140 estudios del corpus (transcripción fiel de
f07_sintesis_agregados.py, para que el recálculo sea reproducible).

Lo que se aplica a cada estudio incluido:
- clase de estudio y diseño principal. La regla estricta de análisis secundario exige una frase
  explícita del tipo "análisis de datos de la encuesta PISA"; sin esa frase no clasifica como
  secundario aunque use datos secundarios de verdad. La evidencia experimental fuerte anula la regla.
- familias (OE2), estrategias (OE3), instrumentos (OE4), dominios de resultado (OE5) y vacíos
  (OE6): presencia de términos en el texto completo, multi-etiqueta (un estudio puede marcar en
  varias categorías, por eso las sumas de bloques no dan 140).
- idioma: el metadato si está informado; si no, conteo lingüístico del texto (pt/es/en).
- país: primera señal de la fase 5; con 4 o más países se reporta como multinacional/regional.

CUIDADO: si se toca cualquier regla, el recálculo ya no reproduce f07_agregados.json y
construir_base_maestra.py aborta a propósito. Ese es el control de seguridad del paquete.
"""
import json, re
from collections import Counter, OrderedDict
import openpyxl

BASE = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA/"
TXT = "/home/z/my-project/scripts/f05_txt/"
F06 = "/home/z/my-project/scripts/f06_extraccion.json"

# Excluidos en la lectura final (11) y duplicados de la misma obra consolidados (2)
EXCL = {"EF-0606", "EF-0976", "EF-1036", "EF-1103", "EF-0996", "EF-0963", "EF-1191",
        "EF-1082", "EF-1189", "EF-2420", "EF-2142",
        "EF-2523",  # = EF-0407 (DOI idéntico 10.15359/ru.36-1.45)
        "EF-0364",  # = EF-0735 (versión inglesa del original portugués, Educação e Pesquisa)
        }


def val(j, k):
    x = j.get(k, "")
    if isinstance(x, list):
        x = x[0] if x else ""
    return str(x)


def cargar_estudios():
    """Metadatos de los estudios incluidos (140) desde F03 + F05."""
    wb = openpyxl.load_workbook(BASE + "03_BASE_BIBLIOGRAFICA/F03_Base_maestra.xlsx", read_only=True)
    ws = wb["Base_maestra"]
    rows = list(ws.iter_rows(min_row=4, values_only=True))
    hdr = {str(h).strip(): i for i, h in enumerate(rows[0]) if h}
    estudios = {}
    for r in rows[1:]:
        rid = str(r[hdr["ID"]]).strip() if r[hdr["ID"]] else None
        if not rid:
            continue
        if str(r[hdr["Estado_selección"]]).strip() == "Incluido" and rid not in EXCL:
            estudios[rid] = {
                "titulo": str(r[hdr["Título"]] or ""), "autores": str(r[hdr.get("Autores", 2)] or ""),
                "anio": r[hdr.get("Año", 3)], "revista": str(r[hdr.get("Revista / Fuente", 4)] or ""),
                "base": str(r[hdr["Base_de_procedencia"]] or ""), "doi": str(r[hdr["DOI"]] or ""),
                "idioma": str(r[hdr["Idioma"]] or ""), "tipo_doc": str(r[hdr["Tipo_de_documento"]] or ""),
                "paises_f5": str(r[hdr["Países_detectados"]] or "") if "Países_detectados" in hdr else "",
            }
    wb.close()
    wb2 = openpyxl.load_workbook(BASE + "05_TEXTO_COMPLETO/F05_Incluidos.xlsx", read_only=True)
    ws2 = wb2["Incluidos"]
    rr = list(ws2.iter_rows(values_only=True))
    h2 = {str(h).strip(): i for i, h in enumerate(rr[0]) if h}
    for r in rr[1:]:
        rid = str(r[h2["ID"]]).strip()
        if rid in estudios:
            if not estudios[rid]["idioma"].strip():
                idi5 = str(r[h2["Idioma"]] or "").strip()
                if idi5:
                    estudios[rid]["idioma"] = idi5
            estudios[rid]["paises_f5"] = str(r[h2["Países detectados en el texto"]] or "")
    wb2.close()
    return estudios


def cargar_textos(estudios):
    textos = {}
    for rid in estudios:
        try:
            textos[rid] = re.sub(r"\s+", " ", open(TXT + rid + ".txt", encoding="utf-8", errors="ignore").read())
        except FileNotFoundError:
            textos[rid] = ""
    return textos


# ---------------- reglas término (OE1) ----------------
PT = re.compile(r"educa[çc][ãa]o|ç\w*|\b(n[ãa]o|s[ãa]o|ensino m[ée]dio|pesquisa|alunos|estudantes|financeira)\b")
ES = re.compile(r"educaci[óo]n|\b(las?|los|el\b|financier[ao]s?|estudiantes|secundaria|alumnos|pesquis(a|ador))\b")
EN = re.compile(r"\b(the|of|and|financial|literacy|education|students|school)\b")

# ---------------- OE2 familias ----------------
FAM = OrderedDict([
    ("Alfabetización financiera (literacy)", r"alfabetiza[çc][ãa]o financeira|alfabetiza[çc][ãa]o econ|alfabetizaci[óo]n financiera|financial literacy|letramento financeiro|literacia financeira|literacidad financeira|letramento financeiro"),
    ("Educación financiera (educación/educação)", r"educa[çc][ãa]o financeira|educaci[óo]n financiera|financial education|educa[çc][ãa]o para o consumo|educa[çc][ãa]o do consumidor"),
    ("Competencia / capacidad financiera", r"compet[eê]ncia financiera|competencia financiera|compet[eê]ncias financeiras|financial competence|financial capability|capacidad financiera|capacidades financieras"),
    ("Conocimiento financiero", r"conhecimento financeiro|conocimiento financiero|financial knowledge|saberes docentes|financial understanding"),
    ("Comportamiento financiero", r"comportamento financeiro|comportamiento financiero|financial behavio|conduta financeira|conducta financiera"),
    ("Actitudes financieras", r"atitudes? financeir|actitudes? financieras|financial attitude|percepci[óo]n.*financier|percep[çc][ãa]o.*financeir"),
    ("Bienestar financiero", r"bem[- ]?estar financeiro|bienestar financiero|financial well[- ]?being|financial wellbeing"),
    ("Inclusión financiera", r"inclusi[óo]n financiera|inclus[ãa]o financeira|financial inclusion|bancarizaci[óo]n"),
    ("Educación del consumidor / consumo", r"educa[çc][ãa]o do consumidor|educa[çc][ãa]o para o consumo|educaci[óo]n del consumidor|consumer education|consumo consciente|consumo respons[áa]vel"),
    ("Gestión / planeamiento del dinero", r"planejamento financeiro|planeamiento financiero|gest[ãa]o financeira|gesti[óo]n financiera|money management|or[çc]amento|presupuesto|budgeting|finan[çc]as pessoais|finanzas personales|personal finance"),
])
# Definición explícita: oración con término EF + defin/conceito/marco
DEF = re.compile(r"(?:[^.]*?(?:alfabetiza[çc][ãa]o financeira|alfabetizaci[óo]n financiera|educa[çc][ãa]o financeira|educaci[óo]n financiera|financial literacy|financial education)[^.]*?(defin(?:e|es|ida|ido|ition|em|i[çc][ãa]o)|conceito|concepto|constructo|marco te[óo]rico|framework)[^.]*\.)", re.I)

# ---------------- OE3 estrategias ----------------
ESTR = OrderedDict([
    ("Juegos y gamificación", r"gamifica[çc][ãa]o|gamificaci[óo]n|gamification|jogos? (?:did[áa]ticos|matem[áa]ticos|educativos)|juegos? (?:did[áa]cticos|educativos)|board game|serious game|RPG|jogo dos juros"),
    ("Resolución / proposición de problemas", r"resolu[çc][ãa]o de problemas|resoluci[óo]n de problemas|problem solving|problem posing|proposi[çc][ãa]o de problemas|proposici[óo]n de problemas|situ[çc][ãa]o-problema|situaci[óo]n problema|situações-problema"),
    ("Proyectos e investigación escolar", r"projeto (?:de |did[áa]tico|pedag|extens|investig)|proyecto (?:de |pedag|educat|extens)|project[- ]based|tarefa investigativa|tareas investigativas|aprendizagem baseada em projetos"),
    ("Secuencias didácticas y unidades curriculares", r"sequ[êe]ncia did[áa]tica|secuencia did[áa]ctica|unidade curricular|unidad curricular|sequ[êe]ncias did[áa]ticas|planejamento de aula|planificaci[óo]n de aula|itiner[áa]rio formativo|disciplina de (?:educação financeira|educación financiera)"),
    ("Aula invertida y metodologías activas", r"sala de aula invertida|aula invertida|flipped classroom|aprendizagem colaborativa|aprendizaje colaborativo|aprendizagem significativa|aprendizaje significativo|peer learning"),
    ("Aplicativos y entornos digitales", r"aplicativo|aplicaci[óo]n m[óo]vil|\bapp\b|fintech|wallet|minhas economias|plataforma digital|conte[úu]dos digitais|entorno digital|digital learning"),
    ("Olimpiadas y concursos", r"olimp[íi]ad|olimpiada|olimpiadas|concurso|competici[óo]n"),
    ("Formación de docentes", r"forma[çc][ãa]o (?:de|continuada|inicial) professores|forma[çc][ãa]o docente|forma[çc][ãa]o do professor|formaci[óo]n (?:docente|de profesores|inicial)|teacher training|treinamento de professores|resid[êe]ncia pedag[óo]gica|saberes docentes"),
    ("Libros didácticos y materiales curriculares", r"livro did[áa]tico|libro did[áa]tico|textbook|livros did[áa]ticos|material did[áa]tico|material pedag[óo]gico|obras dos projetos|BNCC|curr[íi]culo oficial|proposta curricular"),
    ("Familia y entorno", r"(?:fam[íi]lia|familia|parents|padres|hogar)"),
])
EF_RX = re.compile(r"educa[çc][ãa]o financeira|educaci[óo]n financiera|financial (?:literacy|education)|"
                   r"alfabetiza[çc][ãa]o|alfabetizaci[óo]n|comportamento financeiro|comportamiento financiero", re.I)

# ---------------- OE4 clase de estudio / instrumentos ----------------
SEC_ESTRICTA = re.compile(
    r"(?:using|used|usa(?:ndo|mos)?|usam|us[oa]|utiliza(?:ndo|mos|r|ou|se)?|com base (?:em|no|na|en)|based on|"
    r"analys(?:is|ed|es)|analiza(?:mos|ndo|r)?|an[áa]lise de dados|an[áa]lisis de datos|"
    r"data from|drawn from|estudio secundario|estudo secund[áa]rio|provienen? de|provenientes? de|"
    r"obtenid[oa]s? a partir de|a partir de (?:los |las |os |as )?datos|extra[\u00ed]d[oa]s? de|retrieved from|"
    r"datos (?:de la|del) (?:ENIF|Encuesta)|estimated? (?:with|using)|estima(?:dos|se) (?:com|con))[^.]{0,90}?"
    r"(PISA|microdata|microdados|dados secund[áa]rios|secondary data|ENIF|SEDLAC|ENEF|ENIGH|EDIS|"
    r"base de datos|banca central|central bank|OECD data)"
    r"|(dados secund[áa]rios|secondary data|microdata|microdados|an[áa]lisis secundario|an[áa]lise secund[áa]ri[oa]|"
    r"secondary analysis|data from the PISA|datos del PISA|dados do PISA|microdatos del PISA|microdados do PISA)",
    re.I)

INSTR = OrderedDict([
    ("Cuestionario / encuesta", r"questionnaire|question[áa]rio|cuestionario|survey|encuesta|levantamento"),
    ("Escala (Likert / actitudes)", r"escala|scale|likert"),
    ("Test de conocimiento financiero", r"\btest\b|quiz|FINLIT|test de|teste de|prueba de conocimiento|avalia[çc][ãa]o de conhecimentos"),
    ("Prueba PISA / ítems oficiales", r"PISA"),
    ("Entrevistas / grupos focales", r"entrevist|interview|grupo focal|focus group"),
    ("Análisis documental / de contenido", r"an[áa]lise de conte|an[áa]lisis de contenido|content analysis|documental|document analysis|livro did[áa]tico|material"),
    ("Observación / registro de aula", r"observa[çc][ãa]o|observaci[óo]n|diario de campo|video-graba[çc][ãa]o|grabaciones"),
])

# ---------------- OE5 resultados ----------------
DOM = OrderedDict([
    ("Conocimiento / desempeño financiero", r"conhecimento|conocimiento|desempenho|desempeño|score|pontuaci[óo]n|acertos|financial literacy (?:score|level)|letra|knowled"),
    ("Actitudes y percepciones", r"atitud|atitude|percepci[óo]n|percep[çc][ãa]o|percepciones|motiva[çc][ãa]o|motivaci[óo]n|confian[çc]a|confidence"),
    ("Comportamientos / prácticas", r"comportamento|comportamiento|pr[áa]ticas?|habitos|h[áa]bitos|saving|poupan[çc]a|ahorro|consumo|endividamento|endeudamiento"),
    ("Bienestar financiero", r"bem[- ]?estar|bienestar|well[- ]?being|fragility|fragilidad"),
    ("Desempeño matemático / académico", r"matem[áa]tic|math|acad[êe]mic|acad[ée]mic"),
])
POS = re.compile(r"eficaz|efetiv[oa]|efectiv[oa]|melhor(?:ou|a|aram)|mejor(?:ó|a|aron)|increment|aument|aumentó|positiv|contribui(?:u)?|ganhos|desenvolv(?:eu|eram)|foment|fortalec|significativamente (?:maior|superior|higher)|improved|higher (?:scores|performance)|mayor (?:conocimiento|niveau|nivel)", re.I)
NULO = re.compile(r"sem diferen|sin diferenc|no (?:significant|effect|differen|associat)|n[ãa]o (?:houve|apresent) diferen|no meaningful|efecto (?:nulo|no significativo)|reduz|reducc|dificuldade|dificultad|fragil|bajo desempen|baixo desempenho|low (?:performance|level)", re.I)

# ---------------- OE6 vacíos ----------------
VAC = OrderedDict([
    ("Futuras investigaciones (genérico)", r"future (?:research|studies|work)|further research|futuras? (?:investigaci|pesquis)|futuros? (?:estudios|trabalhos)|pr[óo]ximas? pesquisas|mais investiga"),
    ("Evaluación de impacto / efectividad de programas", r"(?:long[- ]?term|longitudinal|largo prazo|longo prazo|impacto|impact|efectiv|efic[áa]ci|efetiv|causal|causalidade)"),
    ("Formación docente", r"professores|docentes|teachers|formaci[óo]n|forma[çc][ãa]o"),
    ("Currículo y políticas públicas", r"curr[íi]culo|curriculum|pol[íi]ticas? p[úu]blicas|BNCC|política"),
    ("Instrumentos de medición", r"instrument|escala|scale|medici[óo]n|mensura[çc][ãa]o|measure|valida[çc][ãa]o"),
    ("Desigualdad y factores socioeconómicos", r"desiguald|inequal|socioecon|socio-econ|pobreza|vulnerab|renda|ingresos"),
    ("Familia y entorno", r"fam[íi]lia|familia|parents|hogar"),
    ("Tecnología y entornos digitales", r"digital|tecnolog|aplicativ|fintech|online"),
    ("Muestra y representatividad", r"amostra|muestra|sample|representativ|mostra|pequena amostra|small sample"),
])


def clasificar(estudios, textos, f06):
    """Aplica las reglas y devuelve asignaciones por estudio + agregados (estructura idéntica a f07_agregados.json)."""
    # ---- idioma ----
    idioma_detect = {}
    for rid, t in textos.items():
        n_pt, n_es, n_en = len(PT.findall(t)), len(ES.findall(t)), len(EN.findall(t))
        mejor = max(("Portugués", n_pt), ("Español", n_es), ("Inglés", n_en), key=lambda x: x[1])
        idioma_detect[rid] = mejor[0] if mejor[1] >= 3 else "No determinado"
    idiomas_meta = sum(1 for e in estudios.values() if e["idioma"] and "(detectado" not in e["idioma"])
    idiomas_final = {rid: (estudios[rid]["idioma"].split(" (detectado")[0].strip() or idioma_detect[rid])
                     for rid in estudios}
    idiomas = Counter(idiomas_final.values())

    # ---- OE1 ----
    anios = Counter(str(e["anio"]) for e in estudios.values())
    bases = Counter(e["base"] for e in estudios.values())
    revistas = Counter(e["revista"] for e in estudios.values())
    tipos = Counter(e["tipo_doc"] for e in estudios.values())
    pais_estudios = {}
    paises_cnt = Counter()
    for rid, e in estudios.items():
        lista = [p.strip() for p in re.split(r",|;", e["paises_f5"]) if p.strip()]
        if len(lista) >= 4:
            pais_estudios[rid] = "Multinacional / regional"
        elif lista:
            pais_estudios[rid] = lista[0]
        else:
            pais_estudios[rid] = "Sin señal"
        for p in lista:
            paises_cnt[p] += 1

    # ---- presencia de términos ----
    def presencia(rx, fuente=None):
        out = []
        rx = re.compile(rx, re.I)
        for rid, t in textos.items():
            if rx.search(t):
                out.append(rid)
        return out

    familias_ids = {k: sorted(presencia(rx)) for k, rx in FAM.items()}
    defin_ids = [rid for rid, t in textos.items() if DEF.search(t)]

    estrategias_ids = {k: sorted(presencia(rx)) for k, rx in ESTR.items()}
    ids_fam = set()
    for rid, t in textos.items():
        for sent in re.split(r"(?<=[.!?])\s+", t):
            if EF_RX.search(sent) and re.search(ESTR["Familia y entorno"], sent, re.I):
                ids_fam.add(rid)
                break
    estrategias_ids["Familia y entorno"] = sorted(ids_fam)
    f06_interv = {rid: val(f06.get(rid, {}), "interv") for rid in estudios}
    con_interv = [rid for rid, v in f06_interv.items() if v.strip() and not v.startswith(("No informado", "No aplica"))]
    sec_count = sum(1 for rid in estudios if f06_interv[rid].startswith("No aplica"))

    # ---- clase de estudio / diseño principal ----
    f06_diseno = {rid: val(f06.get(rid, {}), "diseno") for rid in estudios}
    clase = {}
    dis_principal = {}
    for rid in estudios:
        d = f06_diseno[rid].replace("Diseño:", "").strip()
        senales = []
        for cat in ["Métodos mixtos", "Experimental / cuasi-experimental", "Análisis de datos secundarios (PISA u otra base)",
                    "Cualitativo", "Estudio de caso / evaluación de programa", "Encuesta transversal"]:
            if cat.lower() in d.lower():
                senales.append(cat)
        f06_mue = str(f06.get(rid, {}).get("muestra", ""))
        f06_mue = f06_mue[0] if isinstance(f06_mue, list) else f06_mue
        n_big = False
        m_n = re.search(r"[nN]\s*=\s*(\d[\d.,]{3,})", f06_mue + " " + textos.get(rid, ""))
        if m_n:
            try:
                s = m_n.group(1).strip().rstrip(".")
                if re.fullmatch(r"\d{1,3}(\.\d{3})+", s.replace(",", "")) and "," not in s:
                    n_big = int(s.replace(".", "")) >= 1000
                else:
                    n_big = int(float(s.replace(",", ""))) >= 1000
            except ValueError:
                pass
        if not n_big:
            def _int_thousands(s):
                s = s.strip().rstrip(".")
                sin_coma = s.replace(",", "")
                if re.fullmatch(r"\d{1,3}(\.\d{3})+", sin_coma):
                    return int(sin_coma.replace(".", ""))
                if re.fullmatch(r"\d{1,3}(,\d{3})+", s):
                    return int(sin_coma)
                if re.fullmatch(r"\d{4,6}", s):
                    return int(s)
                try:
                    v = float(sin_coma)
                    return int(v) if v >= 1000 else 0
                except ValueError:
                    return 0
            SUST = r"(?:students?|estudantes?|estudiantes?|adolescent(?:es|s)?|15-year-old|j[óo]venes|adults?|adultos?|hogares?|households?|participants?|participantes?|respondents?|respondentes?|teachers?|professores?|docentes?|individuals?|people|pessoas|schools?|escolas?)"
            m_np = re.search(r"\b(\d[\d.,]{2,})\s+" + SUST, textos.get(rid, ""))
            if m_np:
                n_big = _int_thousands(m_np.group(1)) >= 1000
            if not n_big:
                m_n2 = re.search(r"(?:sample|sample size|amostra|muestra)[^.]{0,80}?\b(\d[\d.,]{2,})\b", textos.get(rid, ""), re.I)
                if m_n2:
                    n_big = _int_thousands(m_n2.group(1)) >= 1000
        fuerte_exp = bool(re.search(r"quasi[- ]?experimen|quase[- ]?experimen|aleatoriz|random(ly|ized)?\s*(assign|allocat|split|trial)|randomized controlled|\bRCT\b|grupo (?:experimental|de controle|control)", textos.get(rid, ""), re.I))
        es_caso = "Estudio de caso / evaluación de programa" in senales
        sec = SEC_ESTRICTA.search(textos.get(rid, "")) and not (fuerte_exp or es_caso)
        if "Métodos mixtos" in senales and not sec:
            clase[rid] = "Empírico de campo / documental"
            dis_principal[rid] = "Métodos mixtos"
        elif sec:
            clase[rid] = "Análisis secundario (base de datos)"
            dis_principal[rid] = "Análisis de datos secundarios"
        elif "Experimental / cuasi-experimental" in senales and fuerte_exp:
            clase[rid] = "Empírico de campo / documental"
            dis_principal[rid] = "Experimental / cuasi-experimental"
        elif not senales:
            clase[rid] = "Diseño no informado"
            dis_principal[rid] = "No informado"
        else:
            clase[rid] = "Empírico de campo / documental"
            for cat in ["Cualitativo", "Estudio de caso / evaluación de programa", "Encuesta transversal", "Experimental / cuasi-experimental"]:
                if cat in senales:
                    dis_principal[rid] = "Cualitativo / estudio de caso" if cat in (
                        "Cualitativo", "Estudio de caso / evaluación de programa") else cat
                    break
            else:
                dis_principal[rid] = "Encuesta transversal"
    clase_cnt = Counter(clase.values())
    dis_cnt = Counter(dis_principal.values())

    # ---- instrumentos ----
    f06_instr = {rid: val(f06.get(rid, {}), "instr") for rid in estudios}
    instrumentos_ids = {k: sorted([rid for rid in estudios if re.search(v, f06_instr[rid], re.I)])
                        for k, v in INSTR.items()}
    f06_muestra = {rid: val(f06.get(rid, {}), "muestra") for rid in estudios}
    con_n = []
    for rid in estudios:
        m = re.search(r"n\s*=\s*(\d[\d.,]*)", f06_muestra[rid], re.I)
        m2 = re.search(r"Muestra: (\d[\d.,]{1,8})", f06_muestra[rid])
        if m:
            con_n.append((rid, int(float(m.group(1).replace(",", "").rstrip(".")))))
        elif m2 and not f06_muestra[rid].startswith("No"):
            try:
                con_n.append((rid, int(float(m2.group(1).replace(",", "")))))
            except ValueError:
                pass
    n_informada = [x for x in con_n if 8 <= x[1] <= 200000]

    # ---- OE5 resultados ----
    f06_res = {rid: val(f06.get(rid, {}), "resul") for rid in estudios}
    f06_con = {rid: val(f06.get(rid, {}), "concl") for rid in estudios}
    dominios_ids = {k: sorted([rid for rid in estudios if re.search(v, f06_res[rid] + " " + f06_con[rid], re.I)])
                    for k, v in DOM.items()}
    pos_ids, nulo_ids = [], []
    for rid in estudios:
        blob = f06_res[rid] + " " + f06_con[rid]
        if POS.search(blob):
            pos_ids.append(rid)
        if NULO.search(blob):
            nulo_ids.append(rid)
    desc_ids = sorted(set(estudios) - set(pos_ids) - set(nulo_ids))

    # ---- OE6 vacíos ----
    f06_vac = {rid: val(f06.get(rid, {}), "vacios") for rid in estudios}
    con_vacios = [rid for rid in estudios if f06_vac[rid].strip() and not f06_vac[rid].startswith("No informado")]
    vacios_temas_ids = {k: sorted([rid for rid in con_vacios if re.search(v, f06_vac[rid], re.I)])
                        for k, v in VAC.items()}

    agreg = {
        "n": len(estudios),
        "oe1": {"anios": dict(sorted(anios.items())), "idiomas": dict(idiomas.most_common()),
                "idiomas_meta_informados": idiomas_meta,
                "idiomas_detectados": dict(Counter(idioma_detect.values()).most_common()),
                "bases": dict(bases.most_common()), "revistas_top": dict(revistas.most_common(12)),
                "tipo_documento": dict(tipos.most_common()),
                "pais_estudios": dict(Counter(pais_estudios.values()).most_common()),
                "paises_menciones": dict(paises_cnt.most_common(25))},
        "oe2": {"familias": {k: len(v) for k, v in familias_ids.items()}, "con_definicion_explicita": len(defin_ids),
                "ids_definicion": defin_ids},
        "oe3": {"estrategias_n": {k: len(v) for k, v in estrategias_ids.items()},
                "estrategias_ids": {k: v for k, v in estrategias_ids.items()},
                "con_intervencion_documentada": len(con_interv), "secundarios": sum(1 for v in clase.values() if v == "Análisis secundario (base de datos)")},
        "oe4": {"clase": dict(clase_cnt.most_common()), "diseno_principal": dict(dis_cnt.most_common()),
                "instrumentos": {k: len(v) for k, v in instrumentos_ids.items()}, "n_muestra_informada": len(n_informada),
                "n_muestra_min": min([x[1] for x in n_informada], default=None),
                "n_muestra_max": max([x[1] for x in n_informada], default=None),
                "n_muestra_ids_extremos": [rid for rid, n in n_informada if n in
                                           (min([x[1] for x in n_informada], default=0),
                                            max([x[1] for x in n_informada], default=0))][:6]},
        "oe5": {"dominios_n": {k: len(v) for k, v in dominios_ids.items()},
                "dominios_ids": {k: v for k, v in dominios_ids.items()},
                "mencion_efecto_positivo": len(pos_ids), "ids_positivo": pos_ids,
                "mencion_limite_nulo_dificultad": len(nulo_ids), "ids_nulo": nulo_ids},
        "oe6": {"con_vacios_declarados": len(con_vacios), "temas_n": {k: len(v) for k, v in vacios_temas_ids.items()},
                "temas_ids": {k: v for k, v in vacios_temas_ids.items()}},
    }

    asign = {
        "idioma": idiomas_final, "pais_estudios": pais_estudios,
        "familias": familias_ids, "definicion_explicita": set(defin_ids),
        "estrategias": estrategias_ids, "con_intervencion": set(con_interv),
        "clase": clase, "dis_principal": dis_principal,
        "instrumentos": instrumentos_ids,
        "n_muestra": dict(n_informada),
        "n_muestra_extraidos": dict(con_n),
        "dominios": dominios_ids,
        "dir_positivo": set(pos_ids), "dir_nulo": set(nulo_ids), "dir_descriptivo": set(desc_ids),
        "vac_declarado": set(con_vacios), "vacios_temas": vacios_temas_ids,
    }
    return asign, agreg
