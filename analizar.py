#!/usr/bin/env python3
"""
Constellations — Análisis automático de encuesta
Lee todos los JSON de encuesta/respuestas/ y produce un reporte con un LLM.

Uso:
  python analizar.py                        # Claude opus (default)
  python analizar.py --model gemini         # Gemini
  python analizar.py --model claude         # Claude opus explícito
  python analizar.py --proyecto Vedalearn   # filtrar por proyecto
"""

import json
import os
import sys
import argparse
from pathlib import Path
from datetime import date

RESPUESTAS_DIR = Path(__file__).parent / "encuesta" / "respuestas"
DATOS_DIR = Path(__file__).parent / "datos"
DATOS_DIR.mkdir(exist_ok=True)

PREGUNTAS = {
    "1":  "¿Qué problema resuelves en una sola frase?",
    "2":  "¿Qué ofreces que nadie más puede ofrecer exactamente igual?",
    "3":  "¿Qué NO eres?",
    "4":  "¿Cuál es el resultado más importante que has dado?",
    "5":  "¿Quién es la persona que más se beneficia de tu trabajo?",
    "6":  "¿Quién NO es tu audiencia?",
    "7":  "¿Dónde están tus personas y qué hacen?",
    "8":  "¿Qué objeción tienen antes de comprometerse?",
    "9":  "¿Quiénes son tus competidores más cercanos?",
    "10": "¿En qué te diferencias radicalmente de tus competidores?",
    "11": "¿Por qué elegir tu producto físico y no una alternativa gratuita?",
    "12": "¿Qué ha sorprendido a tus alumnos o lectores de ti?",
    "13": "Lista 5 valores que definen cómo trabajas.",
    "14": "Lista 3 palabras que NUNCA describirían tu trabajo.",
    "15": "¿Cómo es tu tono?",
    "16": "¿Qué personaje ficticio sería tu marca y por qué?",
    "17": "¿Cuál ha sido tu mayor fracaso? ¿Qué aprendiste?",
    "18": "¿Cuál ha sido tu mayor éxito?",
    "19": "¿Qué canales han funcionado mejor?",
    "20": "¿Qué te gustaría que dijeran de ti cuando te recomiendan?",
    "21": "Si en 5 años todo va bien, ¿cómo es un día normal?",
}

PROMPT_SISTEMA = """Eres un consultor de marca usando la metodología Constellations (Joe Fogarty / Dark Square).
El método se basa en tres principios:
1. El gusto es un dato, no un activo. Una sola opinión es una hipótesis; muchas son un patrón.
2. Los acuerdos, desacuerdos y outliers entre participantes son la señal más valiosa del análisis.
3. El arquetipo de marca (Carol Pearson/Jung) comprime datos de personalidad: en lugar de listar atributos, un personaje ficticio transmite todo en un instante.

Cuando hay un solo participante, el análisis busca tensiones internas y contradicciones en sus propias respuestas.
Cuando hay múltiples, compara sistemáticamente sus respuestas pregunta por pregunta.
Sé directo, sin relleno. Cada sección debe traducirse en decisiones concretas de diseño o comunicación."""

PROMPT_ANALISIS = """Analiza las siguientes respuestas de encuesta de identidad de marca usando la metodología Constellations.

{datos}

---

Produce un reporte con estas secciones exactas:

## 1. Puntos de acuerdo
{acuerdo_instruccion}
Lista todos los puntos donde las respuestas convergen. Estos son la base segura sobre la que construir.

## 2. Puntos de desacuerdo
{desacuerdo_instruccion}
Lista todos los puntos de fricción. Cada desacuerdo es un problema de comunicación interna pendiente.
Si no se resuelven antes del diseño, aparecerán como inconsistencias en la marca.

## 3. Opiniones outlier
{outlier_instruccion}
Respuestas que no encajan con el consenso. Pueden ser señales de algo importante que el grupo no ve aún,
o simplemente ruido. Señala cuál es cuál y por qué.

## 4. Propuesta de valor central
Una sola frase que capture la esencia. Más precisa y más usable que lo que dicen los participantes.
Debe emerger de los acuerdos, no de una sola opinión.

## 5. Arquetipo de marca (Carol Pearson / Jung)
Arquetipo dominante y secundario. Explica con citas concretas de las respuestas por qué ese arquetipo,
especialmente a partir de la respuesta al personaje ficticio (pregunta 16).
Polisemia: si distintos participantes eligieron personajes distintos, explica qué dice eso sobre la tensión
de identidad del proyecto.

## 6. Dirección de tono y voz
3–5 pautas concretas basadas en los acuerdos de las secciones 1 y 2.
Un ejemplo de frase que SÍ suena a esto y uno que NO.

## 7. Keywords visuales para mood board
20 términos en inglés específicos para buscar imágenes que representen el territorio visual.
Deben derivarse directamente del arquetipo y los valores acordados, no ser genéricos.
Incluye también 5 términos "anti" (lo que definitivamente NO es este proyecto visualmente).

## 8. Preguntas conceptuales para rondas de mood board
5 preguntas para usar en el mood board tipo Rorschach — el mismo set de imágenes, pregunta distinta cada vez.
Ejemplo: "¿Cuáles de estas imágenes comunican rigor?", "¿Cuáles parecen comerciales?"
Las preguntas deben surgir de los desacuerdos y tensiones identificadas arriba.

## 9. Lo que hay que resolver antes de diseñar
Los 3–5 desacuerdos o tensiones que, si no se resuelven, harán que el diseño quede mal o genere
fricción con la audiencia. Esto es lo que el equipo debe discutir antes de que el diseñador haga una sola marca.
"""

# Instrucciones dinámicas según número de participantes
def instrucciones_por_participantes(n):
    if n == 1:
        return {
            "acuerdo_instruccion": "(Participante único: lista las afirmaciones más consistentes y claras en sus respuestas.)",
            "desacuerdo_instruccion": "(Participante único: identifica las contradicciones internas — respuestas que se contradicen entre sí.)",
            "outlier_instruccion": "(Participante único: señala las respuestas más inesperadas o que rompen el patrón general de sus otras respuestas.)"
        }
    else:
        return {
            "acuerdo_instruccion": f"({n} participantes: lista las preguntas donde todos o casi todos respondieron de forma similar.)",
            "desacuerdo_instruccion": f"({n} participantes: lista las preguntas donde hubo respuestas claramente distintas. Cita quién dijo qué.)",
            "outlier_instruccion": f"({n} participantes: identifica al participante o respuesta que más difiere del resto. Evalúa si es señal o ruido.)"
        }


def cargar_respuestas(proyecto=None):
    archivos = sorted(RESPUESTAS_DIR.glob("*.json"))
    if not archivos:
        print("No hay archivos en encuesta/respuestas/")
        sys.exit(1)
    participantes = []
    for f in archivos:
        with open(f) as fp:
            p = json.load(fp)
        if proyecto:
            if proyecto.lower() not in p.get("proyecto", "").lower() and \
               proyecto.lower() not in p.get("participante", "").lower():
                continue
        participantes.append(p)
    if not participantes:
        print(f"No se encontraron respuestas para '{proyecto}'")
        sys.exit(1)
    return participantes


def formatear_para_prompt(participantes):
    bloques = []
    for p in participantes:
        nombre = p.get("participante", "Anónimo")
        proyecto = p.get("proyecto", "")
        respuestas = p.get("respuestas", {})
        lineas = [f"## Participante: {nombre} ({proyecto})\n"]
        for num, pregunta in PREGUNTAS.items():
            resp = respuestas.get(num, "(sin respuesta)")
            if isinstance(resp, list):
                resp = ", ".join(resp)
            lineas.append(f"**P{num}. {pregunta}**\n{resp}\n")
        bloques.append("\n".join(lineas))
    return "\n\n---\n\n".join(bloques)


def llamar_claude(prompt):
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model="claude-opus-5-5",
        max_tokens=4096,
        system=PROMPT_SISTEMA,
        messages=[{"role": "user", "content": prompt}]
    )
    return msg.content[0].text


def llamar_gemini(prompt):
    import google.generativeai as genai
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
    model = genai.GenerativeModel(
        model_name="gemini-1.5-pro",
        system_instruction=PROMPT_SISTEMA
    )
    response = model.generate_content(prompt)
    return response.text


def analizar(modelo="claude", proyecto=None):
    participantes = cargar_respuestas(proyecto)
    datos = formatear_para_prompt(participantes)
    instrucciones = instrucciones_por_participantes(len(participantes))
    prompt = PROMPT_ANALISIS.format(datos=datos, **instrucciones)

    print(f"Analizando {len(participantes)} participante(s) con {modelo}...")

    if modelo == "gemini":
        reporte = llamar_gemini(prompt)
    else:
        reporte = llamar_claude(prompt)

    nombres = "-".join(p.get("participante", "anonimo").lower() for p in participantes)
    salida = DATOS_DIR / f"analisis-{nombres}-{modelo}-{date.today()}.md"
    with open(salida, "w") as f:
        f.write(f"# Análisis — {date.today()} ({modelo})\n\n")
        f.write(f"Participantes: {', '.join(p.get('participante','?') for p in participantes)}\n\n")
        f.write("---\n\n")
        f.write(reporte)

    print(f"\nGuardado en: {salida}\n")
    print(reporte)
    return salida


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--modelo", default="claude", choices=["claude", "gemini"])
    parser.add_argument("--proyecto", default=None)
    args = parser.parse_args()
    analizar(modelo=args.modelo, proyecto=args.proyecto)
