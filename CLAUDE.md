# constellations

Clon del concepto de la herramienta Constellations (constellations.app) adaptado a Jaganat Ferrera
y sus proyectos (Vedalearn, ferrera-me, distribución del Gītā, etc.).

## Concepto (del video "The last moat in AI is gone?")

Dos módulos encadenados:

1. **Encuesta de texto** — 21 preguntas al equipo/liderazgo → análisis AI de acuerdos,
   desacuerdos y outliers → dirección conceptual clara.
2. **Mood board con votación** — colección de imágenes → el participante marca verde (gusta)
   o rojo (no gusta) → análisis de patrones → dirección visual clara.

## Estructura

- `encuesta/preguntas.md` — las 21 preguntas adaptadas al contexto de Jaganat
- `encuesta/respuestas/` — JSON con respuestas de cada participante
- `moodboard/index.html` — interfaz de votación (abre en el navegador, funciona offline)
- `moodboard/imagenes/` — carpeta de imágenes para el test (el usuario las pone aquí)
- `datos/` — resultados exportados, análisis AI

## Uso

1. Abrir `encuesta/preguntas.md`, responder, guardar como `encuesta/respuestas/<nombre>.json`
2. Poner imágenes en `moodboard/imagenes/`
3. Abrir `moodboard/index.html` en el navegador, votar, exportar resultados
4. Pasar los JSON a Claude para análisis

## Proyecto actual

Contexto: Jaganat Ferrera, 62 años, Arenys de Mar.
Propósito: difundir conocimiento védico / Vedalearn Academy / Journey to Success.
Audiencia objetivo: hispanohablantes interesados en filosofía védica y desarrollo personal.
