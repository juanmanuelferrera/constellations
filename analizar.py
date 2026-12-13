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

PROMPT_SISTEMA = """Eres un consultor de marca y estrategia con experiencia en semiótica,
psicología de audiencias y diseño de identidad. Recibes respuestas a una encuesta
de identidad de marca y produces un análisis estructurado y accionable.
Sé directo, sin relleno. Cada sección debe traducirse en decisiones concretas."""

PROMPT_ANALISIS = """Analiza las siguientes respuestas de encuesta de identidad de marca.

{datos}

---

Produce un reporte con estas secciones:

## 1. Propuesta de valor central
Una sola frase que capture la esencia. Más precisa que lo que dice el participante.

## 2. Perfil de audiencia
Características psicográficas, no demográficas. Qué busca realmente (no lo que dice).

## 3. Diferenciación real
Por qué este proyecto es imposible de reemplazar. El argumento de por qué existe.

## 4. Tensiones y contradicciones
Qué puntos entran en conflicto. Dónde hay ambigüedad que genera fricción.

## 5. Arquetipo de marca
Modelo Carol Pearson/Jung. Arquetipo dominante y secundario con citas concretas.

## 6. Dirección de tono y voz
3–5 pautas concretas. Ejemplos de lo que SÍ suena a esto y lo que NO.

## 7. Keywords visuales para mood board
20 términos en inglés para buscar imágenes. Específicos, no géneros genéricos.

## 8. Lo que hay que evitar
Los 5 errores más probables en la comunicación, dados los patrones emergentes.
"""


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
        model="claude-opus-4-5",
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
    prompt = PROMPT_ANALISIS.format(datos=datos)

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
