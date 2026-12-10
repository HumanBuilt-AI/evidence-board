# Evidence Board

The dashboard is a view of the research record. The UI lives in `site/index.html`. The two starting stories live in `data/board.json`. Each completed agent run writes its own `data/runs/<run-id>.json` with the cards, source links, requested and resolved model, and instructions. Experiment records also preserve both source packets. Updating the design leaves these records intact.

## One-time GitHub setup

1. Commit the files in this package to a dedicated GitHub repository on `main`. Include the hidden `.github` directory. GitHub Pages requires a public repository on GitHub Free. The generated site is public in this setup, so use only material you intend to share.
2. Under **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**. Under **Actions → Evidence Board**, use **Re-run all jobs** on the initial push if it attempted to deploy before Pages was enabled. The Pages deployment job shows the site URL.
3. Under **Settings → Secrets and variables → Actions**, add a repository secret named `OPENAI_API_KEY` from an OpenAI API project with billing enabled. The default model is `gpt-6.2-astra`. You can set the Actions repository variable `OPENAI_MODEL` to a model that supports both Responses web search and Structured Outputs.

The workflow commits records to `main` using the workflow token, so the repository must permit that token to write to `main`. The API key is available only to the research step. GitHub Pages receives the generated static site.

## Run an experiment

On the live board, select **New run** and then **Run workflow → experiment** in GitHub. The workflow sends both Bake Off requests with the same prompt, topic, and model. The first request gets the BBC packet. The second gets the identical packet plus the Guardian's firsthand interview with Iain. Both requests use the supplied evidence exclusively. The source packets are labeled paraphrases and linked to the original reporting. Model responses can vary between identical requests, so repeat the experiment before treating a difference as a stable effect.

The workflow saves both responses and refreshes the site. Compare the timing and elimination claims in the two columns. Each completed comparison remains available in the story picker.

Use **Run workflow → story** for a new incident. The agent searches the web. Every new card has an evidence label and source links returned by the search. Each source has two fields, **Supports** and **Doesn’t establish**, to review beside the link. Older runs still display their original source notes. Each research run involves OpenAI API usage.

## Review a run

Choose a saved story from the board. Its Review panel groups cited articles by the statements or records they trace back to. Unverified origins are counted separately. The researcher supplies source traces. The reviewer chooses the verdict, which is saved per run in the current browser. After launching a topic from **New run**, open the board again or use **Latest result** to view the latest published run.

## Preview locally

Run `python3 scripts/board.py build _site` and open `_site/index.html` in a browser. The repository and API key are only needed for the live workflow. The two starting stories are available immediately. The comparison appears after the first successful experiment.
