---
description: 'Customer-facing hygiene rules, bullet-first stage-cleaned authoring, speaker-notes contract, and narrative architecture for tech-deck-builder.'
---

# Content, Customer-Facing Hygiene & Speaker Notes

Read this reference during `create`, `clean`, or when interpreting policy findings from `audit`.

## 1. Strict Customer-Facing Canvas Rules

Every slide canvas must be safe to project directly in front of any external customer or regulated enterprise audience:

* **Zero on-slide timeboxing:** Never print session or slide durations (`60 min`, `15 min`, `10 min`, `3 min`, `3/4/3 min`, `10-15m`, `(2m)`) on slides, titles, pills, or agendas. Put all pacing cues in speaker notes (`[03:00-04:30]`). Factual product SLAs or indexing latencies (such as `"indexed 30 min after"`) are allowed when clearly scoped as product behavior.
* **Zero cover audience blocks:** Do not put target-role badges (`Staff Engineers`, `Audience: ...`) on the cover splashscreen. Address cross-role relevance inside the narrative slides and speaker notes instead.
* **Zero presenter tips on slides:** Never display `Presenter tip:`, `Fallback:`, or speaking instructions on the slide canvas.
* **Zero on-slide `Source:` footers:** Do not clutter slide footers with `Source: ...` strings. Put complete clickable public URLs in speaker notes.
* **Zero customer names or internal links:** Never embed real customer names (use anonymous spoken references like *"a French enterprise customer"* in speaker notes if needed), internal URLs (`eng.ms`, SharePoint, private tenant IDs, Azure subscription GUIDs), or defunct public links (such as retired `learn.microsoft.com/en-us/industry/playbook/` paths) in either slides or speaker notes.
* **Grounded claims & illustrative labels:** Label internal/vendor benchmarks honestly as `(Illustrative)` when cited, and verify CLI flags, primitive layouts, and product capabilities against current primary documentation rather than memory.

## 2. Stage-Cleaned Bullet-First Discipline (`clean` & `create`)

When building for live presentation (stage-cleaned style):

* **Bold lead-in bullets only:** Format card points as `(lead, body)` tuples rendered on a single scannable line (`"Lead:", " 4-9 word payoff"`), not 3-line prose paragraphs.
* **Card density budget:** Aim for `2-4` bullets per standard card (`9.0-10.2pt`), keeping at least `25-35%` visual breathing room and targeting a `25-35%` word reduction compared to reference/handout prose.
* **Single takeaway per slide:** One clear title (`<= 62` chars), one concise subtitle (`1` line, `11.2-11.4pt`), and at most one bottom synthesis banner when it genuinely closes the slide.
* **Preserve depth in speaker notes:** Never delete technical rigor when cleaning a slide; move the explanation, nuances, examples, and Q&A rebuttals into the slide's speaker notes.

## 3. Narrative Structure & Lifecycle Ordering

* **Core + Appendix split:** Keep the main presentation tightly focused on the core storyline, and move secondary enterprise platform deep dives or optional governance matrices behind an **Appendix Splashscreen** (`APPENDICES A1-AN` / `ANNEXES A1-AN`) followed by indexed slides (`A1`, `A2`, ...).
* **End-of-deck governance synthesis:** For agentic or enterprise governance talks, place **Human Accountability / Governed Approvals** as a dedicated closing-arc slide immediately before the final Closing & Q&A slide (connecting Dev gates, PR merge gates, and Production approvals end to end) rather than burying it mid-deck.
* **True lifecycle flow order:** Whenever illustrating multi-step workflows, review routing, or escalation paths, order cards strictly in chronological lifecycle order from upstream back-routing to final completion (for example, `Broken assumption -> Return to Discovery` ... through `Compliant -> Done / Open PR`).
* **Visual Notation hygiene:** Keep the cover's Visual Notation legend strictly accurate to primitives actually shown in the deck (omit retired elements such as legacy top-level custom-agent chips or `.prompt.md` files).

## 4. Speaker Notes Contract

Every slide (including Cover, Live Demo, Closing, Appendix Splashscreen, and Appendices) must have populated speaker notes built programmatically via `set_notes(slide, body)`:

1. **Pacing & spoken talk track:** Include `[MM:SS-MM:SS]` timing cues (on core slides), concise presenter narrative, and Q&A prep (on the Closing slide).
2. **Kickstart skill metadata (for Copilot/HVE decks with chipped stage slides):** Whenever a slide carries top-right `/skill` kickstart chips, `set_notes` appends:
   * Language-appropriate section header (`Kickstart Skills:` for EN, `Lancement des Skills :` for FR)
   * Copilot CLI / repo-copy invocation (exact chips shown on slide)
   * Applicable client plugin prefixes (for example unified `/hve-core:<skill>` and modular plugin prefixes when presenting HVE Core)
   * Full official `argument-hint` string per skill from `SKILL_NOTES_META`
3. **Verified public `Sources & References:` block:** Every slide maps via `SLIDE_SOURCES[slide_index]` to one or more verified public `https://` URLs appended to speaker notes.
