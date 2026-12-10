# Evidence Board project instructions

Read [HANDOFF.md](HANDOFF.md) for the current state and [SETUP.md](SETUP.md) for setup, commands, and Antigravity migration. This repository is the working prototype for a reality TV intelligence and editorial context engine. The dashboard makes evidence and editorial judgment visible so a human can steer the agents and see what changed.

## Architecture to preserve

- Keep the current static GitHub Pages architecture. `site/index.html` contains the UI, CSS, and browser JavaScript. `scripts/board.py` embeds saved JSON into a generated `_site/index.html`. Treat `_site/` as build output.
- The Tape Librarian is the research role. It writes numbered evidence cards with claims, sources, what each source supports, what it does not establish, and source-origin groups. Distinguish footage, firsthand accounts, later statements, and inference. Multiple articles repeating the same underlying evidence count as one origin.
- Editorial Desk works from the evidence packet for a saved research run. It returns an angle, two pitch sentences, card references, and an unsupported claim to leave out with the reason. A revision uses those same cards, the original pitch, and the user's note. Treat notes as direction on framing or corrections. The saved cards remain the source of truth.
- Keep original and revised records separate and traceable. The UI shows both and lets the human choose which version to keep. Research verdicts, editorial reviews, and the version choice are browser-local. A review export is a collection of examples for evaluation. The Editor has no automatic learning path from it.
- Keep evaluation runs independent of publishing. Use saved evidence and the production Editor request. A test should distinguish a model or API failure from a checker failure, and should never write production story or pitch records.

## Coding and design

- Follow the repository's existing conventions. Prefer Python standard-library modules, small functions, and vanilla HTML, CSS, and JavaScript. Use current schemas and rendering helpers where they fit. Discuss framework, database, or orchestration changes before introducing them.
- Preserve compatibility with historical records and the supported examples, story runs, and comparisons. Keep numeric run IDs and one-based evidence-card citations stable. Treat the public data files as retained records when changing the application.
- Keep the board easy to scan. Put the pitch and linked evidence close together, keep comparison views readable on small screens, and keep detailed review and source origins accessible. Use meaningful labels, keyboard-operable controls, and visible state changes.
- Make small, reviewable changes. Show the exact claim, note, run ID, and expected outcome when adding an eval. Run the narrow test and relevant regression checks, and report which checks ran live, which used mocks, and which remain unverified.
- Scott prefers the coding agent to handle routine GitHub and browser actions and explain consequential choices or failures. Prefer GitHub Actions for live model runs over asking Scott to set up a local API key. Use a branch and pull request for changes, and get explicit approval before merging to `main`, which triggers a public deployment.
- Keep secrets and private notes out of tracked files, generated pages, and logs. Check the intended sharing scope before placing review data, exports, or design assets in this public repository. Read access is sufficient for eval workflows.
