# Constellations

A brand identity methodology that treats taste as data, not as a creative moat.

Built from the methodology described by Joe Fogarty (Dark Square) in [constellations.app](https://constellations.app).
Video reference: ["The last moat in AI is gone?"](https://www.youtube.com/watch?v=_fzxZ2YcVmw)

---

## The core argument

> "Taste is just a data point. It's one person's hypothesis."
> — Joe Fogarty

Everyone in the design community says taste is the last moat against AI. Fogarty disagrees: a single designer's opinion is an independent researcher with one data point. The moat is not in having better taste — it's in having a **system to collect, compare, and compress taste data from many people**.

The key outputs of that system are:
1. **Points of agreement** between participants — the safe foundation to build on
2. **Points of disagreement** — unresolved internal conflicts that will show up as inconsistencies in the brand
3. **Outlier opinions** — signals of things the group hasn't discussed yet

---

## Theoretical basis (from Joe's thesis, Savannah College of Art & Design, 2010)

**Shannon's entropy/redundancy balance:**
Every communication — visual or verbal — lives on a scale between redundancy (familiar elements that signal belonging) and entropy (unexpected elements that demand attention). Great design finds the sweet spot: redundant enough to look like it belongs, different enough to be worth noticing. Too much redundancy: invisible. Too much entropy: looks wrong.

**Semiotics + Gestalt:**
Signs only mean something in context. White = purity in the West, death in the Far East. The same color, different semiosphere. Gestalt is how elements combine into a whole message — none of the parts mean much alone. This is why asking "what color should we use?" is the wrong question: the question is what do these elements mean *together*, for *this* audience, in *this* context.

**Polysemy:**
Any symbol or word can hold multiple related meanings. When a client says "make it edgy," every person in the room has a different mental image. The mood board resolves polysemy: instead of debating words, everyone points at images. The debate collapses.

**Data compression via archetypes (Carol Pearson / Jung):**
Instead of listing adjectives — "we're bold, disruptive, authentic, forward-looking" — a fictional character compresses all of that into one instant: "We're Tyler Durden from Fight Club." Everyone understands immediately. This is not a cute exercise; it's information compression.

---

## How it works (3 steps)

### Step 1 — Survey (21 business questions)
Leadership answers 21 questions: what problem they solve, who the audience is, who the competitors are, what has caused sales friction, what's the brand's fictional character, etc.

The AI analysis then produces:
- **Agreements** between all respondents
- **Disagreements** (the ones that cause brand inconsistency if not resolved before design)
- **Outlier opinions**
- Archetype mapping
- Visual keywords for the mood board
- Conceptual questions to use as mood board rounds

This used to take weeks by hand. With AI it takes minutes.

### Step 2 — Mood board (visual Rorschach)
The same set of images, shown with different conceptual questions in multiple rounds:
- Round 1: "Which of these images feel like this brand?"
- Round 2: "Which of these look trustworthy?"
- Round 3: "Which look commercial?" (anti-pattern identification)
- Round 4: "Which feel edgy?" (capturing what the word means visually, not verbally)

Each round captures what visual vocabulary a person associates with a concept. The pattern across rounds is a psychometric map of their aesthetic values — without needing to know design vocabulary.

Directly inspired by the Net Promoter Score mechanic: a simple binary signal (like / don't like) collected at scale becomes a statistical picture of collective taste.

### Step 3 — Integrated brief
The text analysis (Step 1) + mood board votes (Step 2) produce a creative brief the designer works from. The designer knows before making a single mark what the audience likes, what they dislike, and what visual territory the brand needs to occupy.

---

## Setup

```bash
git clone https://github.com/juanmanuelferrera/constellations
cd constellations
python3 -m venv .venv
source .venv/bin/activate
pip install anthropic              # for Claude
pip install google-generativeai    # for Gemini (optional)
```

---

## Usage

**Survey:**
1. Copy `encuesta/preguntas.md` and answer all 21 questions
2. Save to `encuesta/respuestas/<your-name>.json` (format shown at the bottom of the questions file)
3. Multiple participants: each person saves their own JSON file

**Survey analysis:**
```bash
# single participant or all participants in respuestas/
python analizar.py

# compare by project
python analizar.py --proyecto Vedalearn

# use Gemini instead
GEMINI_API_KEY=your-key python analizar.py --modelo gemini
```

The report goes to `datos/analisis-<name>-<model>-<date>.md` and includes:
- Agreements, disagreements, and outlier opinions
- Core value proposition
- Archetype mapping (Carol Pearson / Jung)
- Tone and voice guidelines
- Visual keywords for the mood board
- 5 conceptual questions to use as mood board rounds
- What to resolve before designing

**Mood board:**

Versión online (sin instalar nada): https://claude.ai/artifact/MegAvjxA9Mc1qbwXKcPPAy

Online, votes are also saved in the artifact itself, so Claude can read them directly.

Local version:
1. Put 20 images in `moodboard/imagenes/` named `img-01.jpg` … `img-20.jpg`
2. Open `moodboard/index.html` in a browser — no server, fully offline
3. Enter your name
4. 25 rounds load automatically, each with a different conceptual question
5. Per image: click once = fits the question, twice = doesn't fit, three times = unmarked
6. "Siguiente →" / "← Anterior" (or the arrow keys) move between rounds; the numbered circles jump to any round
7. Progress is saved in the browser: closing or reloading the page loses nothing
8. "Guardar resultados ↓" downloads one JSON file with every round
9. Each participant saves their own file; compare results across participants

Images show only a number, never a file name, so the name can't steer the vote.

---

## What's not in this repo

- `encuesta/respuestas/` — personal survey answers (gitignored)
- `datos/` — analysis reports (gitignored)
- `moodboard/imagenes/` — images (gitignored; each user sources their own)

Each user builds their own private data layer on top of the shared tooling.

---

## Credits

Methodology: [Joe Fogarty](https://www.linkedin.com/in/joefogarty/) / [Dark Square](https://darksquare.com) / [constellations.app](https://constellations.app)
Theoretical basis: Claude Shannon (1948), Carol Pearson archetypes, semiotics (Peirce / Eco), Gestalt psychology
Built with Claude Code.
