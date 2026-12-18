#!/usr/bin/env python3
"""Figura 1 del manuscrito: diagrama de flujo PRISMA 2020 (versión corregida de la auditoría,
con el detalle E8 = 205). Cifras congeladas de la cadena: 3.635 -> 2.683 -> 602 -> 201 -> 153 -> 140.

El diagrama es HTML+CSS renderizado con Playwright: el texto sale nítido a 300 dpi (scale factor
2) y no dependemos de librerías de dibujo. Escala de grises porque la revista imprime en b/n.
Las cifras van hardcodeadas a propósito — es la versión congelada del manuscrito, no se recalculan
al vuelo. Si algún día hay que cambiar una cifra, se cambia el HTML y se re-verifica el cuadre.
"""
import os
from playwright.sync_api import sync_playwright

RAIZ = "/home/z/my-project/download/INVESTIGACION_EDUCACION_FINANCIERA"
OUT = os.path.join(RAIZ, "04_SELECCION", "F07_Diagrama_PRISMA_2020_sintesis.png")

HTML = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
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
  .pie { font-size:12px; color:#666666; margin-top:22px; line-height:1.6; }
</style></head><body>
  <div class="titulo">Diagrama de flujo PRISMA 2020 — revisión sistemática (bibliografía final)</div>
  <div class="subtitulo">Educación financiera en estudiantes de educación secundaria en Iberoamérica (2016–2026)</div>

  <div class="marco">
    <div class="rail">
      <div class="fase fase-1">Identificación</div>
      <div class="fase fase-2">Cribado</div>
      <div class="fase fase-3">Recuperación y elegibilidad</div>
      <div class="fase fase-4">Incluido</div>
    </div>

    <div class="col-main" style="display:flex; flex-direction:column; align-items:stretch;">
      <div class="caja"><b>Registros identificados en las 4 bases</b><br>(n = 3.635)</div>
      <div class="caja detalle">Scopus (n = 579) · Web of Science (n = 2.183) · ERIC (n = 332) · SciELO (n = 541)</div>
      <div class="flecha-v">↓</div>
      <div class="caja" style="background:#FAFAFA; border-color:#A6A6A6;"><b>Registros eliminados antes del cribado</b><br>Duplicados (n = 952)</div>
      <div class="flecha-v">↓</div>
      <div class="caja"><b>Registros cribados (título/abstract)</b><br>(n = 2.683)</div>
      <div class="flecha-v">↓</div>
      <div class="caja"><b>Registros que avanzan a texto completo</b><br>(n = 602)</div>
      <div class="flecha-v">↓</div>
      <div class="caja"><b>Informes evaluados para elegibilidad (texto completo)</b><br>(n = 201)</div>
      <div class="flecha-v">↓</div>
      <div class="caja terminal"><b>Estudios incluidos en la revisión</b><br>(n = 153)</div>
      <div class="flecha-v">↓</div>
      <div class="caja final"><b>Estudios incluidos en la SÍNTESIS (bibliografía final)</b><br>(n = 140)</div>
    </div>

    <div class="col-excl" style="display:flex; flex-direction:column;">
      <div style="flex:0.9"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluidos en cribado título/abstract</b> (n = 1.270)<br>
        <span style="font-size:12.5px;">E2 población no secundaria (383) · E4 tipo de documento (345) ·
        E1 fuera de tema (305) · E6 fecha (211) · E3 contexto (14) · E5 idioma (11) · E10 retractado (1)</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluidos por ámbito geográfico E11</b> (n = 761)<br>
        <span style="font-size:12.5px;">Fuera de Iberoamérica, con evidencia en metadatos y afiliaciones.</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl gris" style="flex:1;"><b>Otros retirados del pool</b> (n = 50)<br>
        <span style="font-size:12.5px;">Duplicados de la misma obra consolidados (7) ·
        antecedentes separados en cribado (43).</span></div></div>
      <div style="flex:1"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Informes NO recuperados</b> (n = 401)<br>
        <span style="font-size:12.5px;">Texto de pago sin vía de acceso abierto (52) ·
        OA no descargable automáticamente (205) · sin DOI sin descarga (143) · PDF escaneado (1).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluidos con motivo verificado en texto</b> (n = 41)<br>
        <span style="font-size:12.5px;">E11 fuera de Iberoamérica verificado (40) · E2 población universitaria (1).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl gris" style="flex:1;"><b>Otros retirados en elegibilidad</b> (n = 7)<br>
        <span style="font-size:12.5px;">Dudosos E9 excluidos tras revisión manual (4) ·
        antecedentes separados en texto completo (3).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl" style="flex:1;"><b>Excluidos en lectura final de pertinencia y datos</b> (n = 11)<br>
        <span style="font-size:12.5px;">E1 fuera de tema (3) · E2 población de primaria (1) ·
        E12 sin datos utilizables para la síntesis (7).</span></div></div>
      <div style="height:14px"></div>
      <div class="excl-wrap"><div class="linea"></div>
      <div class="excl gris" style="flex:1;"><b>Duplicados de la misma obra consolidados</b> (n = 2)<br>
        <span style="font-size:12.5px;">E7 misma obra detectada en la verificación final: dos pares de registros
        que correspondían al mismo estudio en distintas versiones lingüísticas o con DOI idéntico.
        La unidad de análisis es el estudio; se conserva un registro por estudio.</span></div></div>
      <div style="flex:0.9"></div>
    </div>
  </div>
</body></html>"""

tmp = "/tmp/prisma_f7_sintesis.html"
open(tmp, "w").write(HTML)
with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 1500, "height": 1900}, device_scale_factor=2)
    page.goto("file://" + tmp)
    page.wait_for_timeout(400)
    el = page.locator("body")
    bb = el.bounding_box()
    page.set_viewport_size({"width": int(bb["width"]) + 40, "height": int(bb["height"]) + 40})
    page.wait_for_timeout(200)
    el.screenshot(path=OUT)
    b.close()
print("OK", OUT)
