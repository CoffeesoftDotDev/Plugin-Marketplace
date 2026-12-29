---
description: 'Customer-facing hygiene rules, audience & technical level calibration (L100-200 vs L300-400), bullet-first stage-cleaned authoring, speaker-notes contract, and narrative architecture for tech-deck-builder.'
---

# Content, Audience Calibration, Hygiene & Speaker Notes

Read this reference during `create`, `clean`, when recalibrating `level`/`audience` or content/notes during `edit`/`variant`, or when interpreting policy findings from `audit`.

## 1. Strict Customer-Facing Canvas Rules

Every slide canvas must be safe to project directly in front of any external customer or regulated enterprise audience:

* **Zero on-slide timeboxing:** Never print session or slide durations (`60 min`, `15 min`, `10 min`, `3 min`, `3/4/3 min`, `10-15m`, `(2m)`) on slides, titles, pills, or agendas. Put all pacing cues in speaker notes (`[03:00-04:30]`). Factual product SLAs or indexing latencies (such as `"indexed 30 min after"`) are allowed when clearly scoped as product behavior.
* **Zero cover audience blocks:** Do not put target-role badges (`Staff Engineers`, `Audience: ...`) on the cover splashscreen. Use `level` and `audience` to calibrate depth, examples, and speaker notes rather than printing audience pills on slide 1.
* **Zero presenter tips on slides:** Never display `Presenter tip:`, `Fallback:`, or speaking instructions on the slide canvas.
* **Zero on-slide `Source:` footers:** Do not clutter slide footers with `Source: ...` strings. Put complete clickable public URLs in speaker notes.
* **Zero customer names or internal links:** Never embed real customer names (use anonymous spoken references like *"a French enterprise customer"* in speaker notes if needed), internal URLs (`eng.ms`, SharePoint, private tenant IDs, Azure subscription GUIDs), or defunct public links (such as retired `learn.microsoft.com/en-us/industry/playbook/` paths) in either slides or speaker notes.
* **Grounded claims & illustrative labels:** Label internal/vendor benchmarks honestly as `(Illustrative)` when cited, and verify CLI flags, primitive layouts, and product capabilities against current primary documentation rather than memory.

## 2. Audience & Technical Level Calibration (`level=` & `audience=`)

`level` and `audience` are orthogonal: **`level`** governs core slide count, technical depth, and code/CLI/YAML density, while **`audience`** governs framing, examples, and speaker-note Q&A emphasis (without breaking Section 1 cover-hygiene rules).

### Technical Level (`level=`)

| Level | Common role pairings | Core slide count | On-slide depth & visual mix | Code / CLI / YAML policy |
|---|---|---|---|---|
| `L100-200` | Often `bdm`, `tpm`, or executive `cross-role` | 10–18 (+ optional Appendix) | Business outcomes, operating model, risk & governance, adoption phases, KPIs, clean value/workflow cards | Zero raw YAML/JSON/code walls on main slides; move technical config specifics to speaker notes or Appendix |
| `L300-400` | Often `arch`, `dev`, or technical `cross-role` | 20–34 (+ Appendices `A1–AN`) | Control vs. data plane, architecture trade-offs, failure modes, token/latency math, live demo & real screenshots | Full `/skill` kickstart chips (verified `mode=`/`phase=`), monospace code/policy cards (`applyTo`, `gh-aw`, `apm-policy.yml`), exact paths & commands |

### Audience Lens (`audience=`, Composable via Comma-Separated Roles)

* **`bdm` (Business Decision Maker / Exec):** Lead with measurable outcomes, velocity-with-quality economics, risk reduction, vendor lock-in avoidance (e.g., MIT/open patterns), and phased adoption (`Awareness -> Pilot -> Scale`); focus speaker-note Q&A on ROI, licensing/cost model, compliance, and rollout.
* **`tpm` (Technical Program / Product Manager / BA):** Emphasize upstream discovery-to-requirements traceability (BRD/PRD/acceptance criteria), backlog/tracker integration (GitHub/ADO/Jira), predictable milestones, and clear human approval gates; focus Q&A on governance, scope control, and team handoffs.
* **`arch` (Architect / Security Lead):** Emphasize system boundaries, least-privilege isolation, policy-as-code, defense-in-depth matrices, ADR lineage, and production observability/autonomy curves; focus Q&A on trust boundaries, security verification, and brownfield migration limits.
* **`dev` (Software Engineer / SRE):** Emphasize concrete inner-loop commands, file conventions, deterministic feedback loops (tests/linters/audits), context hygiene (`/clear`), real screenshots, and live-demo fallback paths; focus Q&A on edge cases, failure modes, and CI enforcement.
* **`cross-role` (Multi-Role Room — e.g., `bdm,tpm,arch,dev` + BA/Sec):** Keep main-slide bullets scannable for non-engineers, tag workflow steps by role, include an end-of-deck Human Accountability synthesis, offload deep CLI/CI configs to speaker notes and Appendices `A1–AN`, and prepare dual-track (executive + engineering) Q&A in notes—using the selected `level` (`L100-200` or `L300-400`) to set slide count and code density.

## 3. Stage-Cleaned Bullet-First Discipline (`clean` & `create`)

When building for live presentation (stage-cleaned style):

* **Bold lead-in bullets only:** Format card points as `(lead, body)` tuples rendered on a single scannable line (`"Lead:", " 4-9 word payoff"`), not 3-line prose paragraphs.
* **Card density budget:** Aim for `2-4` bullets per standard card (`9.0-10.2pt`), keeping at least `25-35%` visual breathing room and targeting a `25-35%` word reduction compared to reference/handout prose.
* **Single takeaway per slide:** One clear title (`<= 62` chars), one concise subtitle (`1` line, `11.2-11.4pt`), and at most one bottom synthesis banner when it genuinely closes the slide.
* **Preserve depth in speaker notes:** Never delete technical rigor when cleaning a slide; move the explanation, nuances, examples, and Q&A rebuttals into the slide's speaker notes.

## 4. Narrative Structure & Lifecycle Ordering

* **Core + Appendix split:** Keep the main presentation tightly focused on the core storyline, and move secondary enterprise platform deep dives or optional governance matrices behind an **Appendix Splashscreen** (`APPENDICES A1-AN` / `ANNEXES A1-AN`) followed by indexed slides (`A1`, `A2`, ...).
* **End-of-deck governance synthesis:** For agentic or enterprise governance talks, place **Human Accountability / Governed Approvals** as a dedicated closing-arc slide immediately before the final Closing & Q&A slide (connecting Dev gates, PR merge gates, and Production approvals end to end) rather than burying it mid-deck.
* **True lifecycle flow order:** Whenever illustrating multi-step workflows, review routing, or escalation paths, order cards strictly in chronological lifecycle order from upstream back-routing to final completion (for example, `Broken assumption -> Return to Discovery` ... through `Compliant -> Done / Open PR`).
* **Visual Notation hygiene:** Keep the cover's Visual Notation legend strictly accurate to primitives actually shown in the deck (omit retired elements such as legacy top-level custom-agent chips or `.prompt.md` files).

## 5. Speaker Notes Contract

Every slide (including Cover, Live Demo, Closing, Appendix Splashscreen, and Appendices) must have populated speaker notes built programmatically via `set_notes(slide, body)`:

1. **Pacing & spoken talk track:** Include `[MM:SS-MM:SS]` timing cues (on core slides), concise presenter narrative, and Q&A prep (on the Closing slide).
2. **Kickstart skill metadata (for Copilot/HVE decks with chipped stage slides):** Whenever a slide carries top-right `/skill` kickstart chips, `set_notes` appends:
   * Language-appropriate section header (`Kickstart Skills:` for EN, `Lancement des Skills :` for FR)
   * Copilot CLI / repo-copy invocation (exact chips shown on slide)
   * Applicable client plugin prefixes (for example unified `/hve-core:<skill>` and modular plugin prefixes when presenting HVE Core)
   * Full official `argument-hint` string per skill from `SKILL_NOTES_META`
3. **Verified public `Sources & References:` block:** Every slide maps via `SLIDE_SOURCES[slide_index]` to one or more verified public `https://` URLs appended to speaker notes.
