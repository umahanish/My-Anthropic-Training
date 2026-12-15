# Module slide decks

Every module in the programme has a trainer slide deck. The AI Fluency deck
(`Training/AI-Fluency/AI_Fluency_Session1_4D_Framework.pptx`) was made by hand.
The ten decks below are built by `build_decks.js` from the JSON files in
`content/`, in the same navy, coral and teal style.

| Module | Deck |
|---|---|
| 1 | `Training/GENAI-AI-ML/GenAI_Foundations_Session1_Slides.pptx` (the GenAI half of Module 1; AI Fluency covers the other half) |
| 2 | `Training/Claude-Platform-Mastery/Claude_Course_Session2_Platform_Mastery_Slides.pptx` |
| 3 | `Training/Prompt-Engineering-and-Evaluation/Claude_Course_Session3_Prompt_Engineering_Slides.pptx` |
| 4 | `Training/Building with the Claude API/Claude_Course_Session4_Claude_API_Slides.pptx` |
| 5 | `Training/RAG/Claude_Course_Session5_RAG_Slides.pptx` |
| 6 | `Training/MCP/Claude_Course_Session6_MCP_Slides.pptx` |
| 7 | `Training/Claude-code/Claude_Course_Session7_Claude_Code_Slides.pptx` |
| 8 | `Training/Agentic Systems & Workflow Architecture/Claude_Course_Session8_Agentic_Systems_Slides.pptx` |
| 9 | `Training/Enterprise Integration & Deployment/Claude_Course_Session9_Enterprise_Integration_Slides.pptx` |
| 10 | `Training/Observability, Guardrails & the AI-Native Operating Model/Claude_Course_Session10_Observability_Guardrails_Slides.pptx` |

Each deck has a cover and 24 slides: objectives, agenda, section dividers,
concept slides, a code slide or two, the module's labs, and a closing slide.
Every slide carries speaker notes for the trainer. All content comes from that
module's own lessons, objectives and labs.

## Changing a deck

1. Edit the module's file in `content/` (for example `content/m05.json`).
   Each slide is an object with a `type` and that type's fields. The types are
   `objectives`, `agenda`, `section`, `cards`, `compare`, `rows`, `flow`,
   `table`, `code`, `lab`, `stats` and `closing`. Copy an existing slide of the
   same type as a starting point.
2. Rebuild all decks:

   ```bash
   cd programme/slides
   npm install
   npm run build
   ```

3. Open the rebuilt deck and check the slides you changed. Keep slide text
   short: long titles or bullets will run past their boxes.

Edit the JSON rather than the `.pptx` files. A rebuild overwrites the ten
generated decks, so edits made in PowerPoint are lost on the next build.
