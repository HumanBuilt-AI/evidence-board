# Setup and Antigravity migration

## Open the repository

Clone [HumanBuilt-AI/evidence-board](https://github.com/HumanBuilt-AI/evidence-board) or use an existing clean clone. Add the repository root, the folder that contains `.git`, to your Antigravity project.

```sh
git clone https://github.com/HumanBuilt-AI/evidence-board.git
cd evidence-board
```

If the handoff pull request is awaiting merge, use its branch to get these docs. The Traitors implementation is on a separate branch.

```sh
git fetch origin
git switch --track origin/codex/antigravity-handoff
```

## Dependencies and configuration

| Item | Purpose |
| --- | --- |
| Git | Clone the repo, make branches and PRs, and inspect workflow-generated records. GitHub write access is needed for hosted changes. |
| Python 3 | Standard-library scripts only. There is no package install, virtual environment, or dependency lockfile required for the current app. The hosted workflows use `python3` on `ubuntu-latest`. |
| Modern browser | Loads the static dashboard. HTTPS on the live Pages site supports the clipboard shortcuts. Safari can ask for download permission for the export. |
| GitHub Actions and Pages | The existing repo deploys Pages from Actions. The public site contains the embedded board data. |
| `OPENAI_API_KEY` | Existing repository Actions secret for live research, editorial generation, and Editor tests. Local static previews do not use it. Use the existing secret on GitHub and keep the value out of files, chat, and logs. |
| `OPENAI_MODEL` | Optional Actions repository variable or local environment override. The current repository fallback is `gpt-6.2-astra`. Research needs Structured Outputs and the web search tool. Editor and eval requests use Structured Outputs with an empty tool list. |
| `GITHUB_REPOSITORY` | Supplied by Actions. Optional in a local build if you want the deployed repository and workflow links. |
| `GITHUB_RUN_ID`, `STORY_TOPIC`, `RUN_MODE` | Research workflow run ID and inputs. Actions supplies the ID, the workflow maps the story prompt and passes the mode to the runner. |
| `EDITORIAL_RUN_ID`, `GITHUB_EVENT_PATH` | Saved story ID and GitHub event payload. Editorial revisions read `revision_note` from the event payload. |
| `HAS_REVISION_NOTE`, `BOARD_URL`, `GITHUB_STEP_SUMMARY` | Workflow-only values for choosing which editorial record to save and linking back to the board in the job summary. |

Normal research and editorial jobs write eligible run records to `main` and deploy the dashboard. The manual Editor test uses only `contents: read` and does not run the Pages deploy job. Leave the existing Actions permissions and secrets in place for the same repository. A fork or new repository needs its own configuration.

## Development and verification

For a quick static check from the root:

```sh
python3 -m py_compile scripts/*.py
python3 scripts/board.py build _site
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open <http://127.0.0.1:8000/> or open `_site/index.html` directly. Use the same origin and path when checking browser-local persistence. The build is offline and uses saved data. Commit the source template and relevant data changes, leaving the generated output, Python caches, and `.env` out of Git.

| Check | Procedure |
| --- | --- |
| Research and card browsing | Open a saved story, follow evidence and source links, then check labels and origin groups. A run deep link looks like `?run=48645140195`. |
| Editorial UI | Open the saved Jeopardy run, compare both versions, follow Cards 1 and 2, and verify the selection persists after refresh. Use a temporary review only if doing so will not change an existing user review. |
| Review export | With a reason or note saved on a revised run, click **Export review examples**. Open the JSON and confirm that the before-and-after pitches, chosen version, note or reason, and cited cards agree with the board. |
| Live Editor tests | Open [Run Editor test](https://github.com/HumanBuilt-AI/evidence-board/actions/workflows/editorial-test.yml), click **Run workflow**, and choose the branch containing the changes. Open each job and read the pitch and `PASS` or `FAIL` line. The live run uses the existing GitHub secret. |
| Optional local live eval | In a shell that already has `OPENAI_API_KEY` configured privately, run `python3 scripts/eval_editorial.py`. On the Traitors PR branch, use `python3 scripts/eval_editorial_traitors.py` for the second case. Each command makes a model call, prints the pitch and checks, and exits nonzero on failure. |

For normal production runs, use **New run** on the dashboard or [Evidence Board Actions](https://github.com/HumanBuilt-AI/evidence-board/actions/workflows/evidence-board.yml) and choose `story` or `experiment`. Generate or revise a pitch from [Editorial Desk Actions](https://github.com/HumanBuilt-AI/evidence-board/actions/workflows/editorial-desk.yml) with the saved run ID. The optional revision note is sent through the public repository's workflow. Use shareable notes there and keep private review notes in browser storage or a local export.

## Codex items to adapt

- **Rules.** Antigravity discovers root `AGENTS.md` as a project rule file. Use the checked-in file. The old Codex session wrapper named the wider project **Context Engineering**. Its useful project guidance has been recorded here. Personal Codex rules in `~/.codex/AGENTS.md` require a separate review if you want any of them in Antigravity.
- **MCP.** This project has no checked-in MCP config and needs no MCP server to build, test on GitHub, or deploy. The old Codex host has MCP entries named `computer-use`, `node_repl`, `taste`, and `playwright`. Those are optional host tools. Codex used its connected GitHub tools and in-app browser for remote work. In Antigravity, use its browser and Git integration, or reauthorize a GitHub MCP integration if useful. Configure only selected servers in project `.agents/mcp_config.json` or personal `~/.gemini/config/mcp_config.json`. Verify the command or remote transport for each selected server and supply credentials through the target tool's private configuration. Avoid importing the entire Codex TOML.
- **Skills.** The repo has no workspace skills or skill dependencies. The old machine has these optional skills under `~/.agents/skills`: `antislop`, `banner-design`, `brand`, `design`, `design-system`, `find-skills`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `slides`, `style-sampling`, `taste`, `ui-styling`, and `ui-ux-pro-max`. A separate `linkedin-marketing` skill was observed under `~/.codex/skills`. Codex-bundled and account-connected capabilities are separate from these filesystem skills. If an optional skill is useful, check it for Codex-only commands and tool names before installing it in Antigravity's project `.agents/skills/` or personal skill location.
- **Approvals and local state.** Configure tool permissions in Antigravity for its own runtime. Old Codex approvals, browser permissions, chat context, and Library references are outside the Git checkout. Browser-local review, theme, and avatar state stay with the browser that created them. The production Tape Librarian and Editorial Desk are Python/API workflows, so changing coding agents does not change the runtime model configuration.

Reference the official [Antigravity rules](https://antigravity.google/docs/rules/), [customization discovery](https://antigravity.google/docs/customization-discovery/), and [MCP configuration](https://antigravity.google/docs/mcp/).
