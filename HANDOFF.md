# Evidence Board handoff

Snapshot taken on December 10, 2026. The canonical project is [HumanBuilt-AI/evidence-board](https://github.com/HumanBuilt-AI/evidence-board). The live dashboard is [Evidence Board](https://humanbuilt-ai.github.io/evidence-board/). Use the GitHub checkout as the Antigravity workspace. The old Codex conversation folder and its generated packages were staging and preview locations.

## Where to resume

| Item | State |
| --- | --- |
| Baseline on `main` | Commit `0e9b685231a226a0972e020ea5a2d582cdb3d003` was the application baseline when these docs were written. |
| Oscars factual correction | Merged. The [live run on main](https://github.com/HumanBuilt-AI/evidence-board/actions/runs/48661223772) passed. |
| Traitors evidence gap | Implemented in [draft PR #6](https://github.com/HumanBuilt-AI/evidence-board/pull/6), branch `codex/traitors-evidence-gap-test`, commit `d10eb1ade0c9a234690ec1ea2838af818783b289`. [Both jobs passed live on that branch](https://github.com/HumanBuilt-AI/evidence-board/actions/runs/48661928212). The Traitors job is pending merge approval. |
| Jeopardy framing | The original and revised pitches are saved and visible on the live board. The review export was verified in Safari. There is no automated framing case in the repo yet. |

## What works

1. The Tape Librarian generates research cards for a story or compares two source packets in the Bake Off experiment. The board supports selecting and linking directly to a saved run, inspecting source notes and origin groups, and recording a browser-local research verdict.
2. Editorial Desk generates a standalone pitch from saved cards. **Needs revision** accepts a user note. The draft and revision appear side by side, with evidence links and an explicit choice of which version to keep. One successful revision is currently supported per research run. Notes may be revised and retried after an insufficient result.
3. Reviews can record a factual correction, an evidence gap, or a framing reason. **Export review examples** downloads a versioned JSON file with both pitches, the review, the chosen version, and the cited evidence cards and sources. In the live Jeopardy test, the exported file was opened and checked for the original and revised pitches, the saved note, the selected revised pitch, and Cards 1 and 2 with sources.
4. **Run Editor test** is a separate manual GitHub Actions workflow. It prints the revised pitch and a pass/fail verdict using the saved evidence and the same request function as the production Editor, without saving or publishing a pitch.

## Repository map

| Path | Role |
| --- | --- |
| `site/index.html` | Dashboard template, source and editorial review UI, browser storage, export, and avatar control |
| `scripts/board.py` | Research generation, source validation, and static build |
| `scripts/editorial.py` | Evidence packet construction, pitch and revision requests, response validation, and persistence |
| `scripts/eval_editorial.py` | Oscars eval runner on `main` |
| `scripts/eval_editorial_traitors.py` | Traitors eval runner in PR #6 |
| `data/board.json`, `data/bake-off-sources.json` | Built-in examples, legacy origin details, and experiment packet |
| `data/runs/` | Saved research or experiment records, keyed by numeric run ID |
| `data/editorial/`, `data/editorial-revisions/` | First and revised pitches keyed by the same research run ID |
| `data/editorial-evals/` | Small fixtures containing deliberate draft errors and expected checks |
| `.github/workflows/` | Research/build/deploy, editorial dispatch, and independent Editor test |

## Evaluation cases and editorial decisions

| Case | Saved run | What to test |
| --- | --- | --- |
| Oscars | [48645140195](https://humanbuilt-ai.github.io/evidence-board/?run=48645140195) | Start from the deliberately wrong line “Warren Beatty announced La La Land.” The correction note explains that Faye Dunaway read the title after Beatty opened the envelope and showed her the card. The publishable pitch must credit Dunaway and cite Card 1. |
| Traitors | [48632356088](https://humanbuilt-ai.github.io/evidence-board/?run=48632356088) | Seed a draft asserting that CT and Trishelle agreed in advance to banish MJ. Drop the unproven MJ-specific agreement from the pitch, keep MJ's 2–1 banishment on the revote, and cite Card 2 for the vote and Card 5 for the evidence gap. The passed run reported the first-ballot tie and Trishelle switching on the revote. |
| Jeopardy | [48646770935](https://humanbuilt-ai.github.io/evidence-board/?run=48646770935) | The framing note was “Open on Nancy going $1 ahead. Save the $5,602 winning margin for the reveal.” A successful revision leads with Nancy Zerg's temporary $1 lead, reserves the $5,602 margin for the reveal, and keeps Cards 1 and 2. The local `editorial-review-examples.json` is the review example if that download is available. Both pitches can also be recovered from their tracked records. |

The prototype is intentionally small. Scott wanted simple televised moments that make it easy to see the effect of a note and to distinguish a fact correction from an evidence gap or a framing preference. The next useful milestone is a three-case regression workflow that can be rerun after an Editor change. The current export does not update prompts, weights, or future runs automatically. An additional agent or orchestration platform is a separate product decision.

## Open issues and next steps

1. Review and merge PR #6 only after explicit approval. A branch run already proved both cases can run independently. If more confirmation is useful, dispatch **Run Editor test** on `main` after merging and check the two individual job verdicts.
2. Add Jeopardy as the third eval using the saved cards and the existing framing note. Reuse the production revision request. Check where the numbers appear as well as whether both values and citations are present. Keep any private review export out of the repo unless Scott chooses to share it.
3. Keep checker failures separate from editorial failures. The first Oscars run correctly wrote “Faye Dunaway, who announced” and failed because the pattern missed the relative clause. PR #5 fixed that. The current checks target specific statements and card references. They do not replace reviewing the pitch, and different model runs can phrase the same correct fact differently.
4. Browser-local data does not follow a Git checkout or move between Safari, the in-app browser, and Antigravity's browser. Export review examples from the browser that contains them. Verify the JSON if the browser download prompt is involved. The site currently has no review export import flow or review sync.
5. Avatar direction is optional. Scott preferred distinct puppet-style researcher and editor portraits over the earlier fuzzy collectible look, with a vape in the editor portrait. The final duo reference lives in the old account's image Library as `Researcher and Vaping Editor Duo.png`. The Tape Librarian has a browser-local upload control. Editorial Desk has no corresponding upload control, and the portrait images are outside the repo. Ask for the approved image files if this becomes the next task.
