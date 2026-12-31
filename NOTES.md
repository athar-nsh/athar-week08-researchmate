# Design decisions and evaluation

## Decisions

**Code controls the workflow.** The order plan, search, analyse, write and email never changes, so a model does not need to choose it. This makes a run predictable and easy to trace. The follow-up chat is different: whether a new search is needed depends on the question, so there a model decides.

**Sources are checked by code.** The app asks the API for the list of pages that each search returned. A finding is used only if its URL is in that list. The model gives source numbers, and the code turns them into links.

**The report is attached to the email by code.** The Email Agent writes the subject and a short summary. This costs fewer tokens, and the report cannot change on the way. The recipient comes from the settings, so a visitor or a web page cannot change it.

**Two records of each run.** The SDK trace shows how the agents and tools are nested. The app's own record is easier to read, and it stays available when the SDK trace is turned off.

## Problems found with real runs

| Problem | Cause | Change |
|---|---|---|
| 7 findings were refused, and most came from the official FastAPI site | The search returned the same page as `//features/` or `/features/?h=...` | Addresses are compared after removing double slashes and tracking codes. In the final run of the same question, all 17 findings were accepted |
| "Latest" questions used pages from 2025 | The models did not know the date | Today's date is added to the instructions when an agent runs |
| The report listed missing evidence as unsupported statements | The writer mixed gaps with findings | Gaps have their own section, taken from the analysis |
| The filter that hides API keys could change a web address that contains `risk-` | The pattern `sk-` also matched inside words | The pattern now matches only at the start of a word |

## Known limits

- The source check proves that the search returned the page. It does not prove that the page supports the exact sentence.
- The same question can give a different plan and different sources each time.
- The web search decides which pages are seen. Paid or blocked pages are missing.
- The tests use scripted models. They check the workflow, not the quality of the writing.
- On the host used here, sessions and saved runs are lost when the app restarts.

## Deployment

The assignment asks for Hugging Face Spaces. Hugging Face now [requires a paid plan](https://huggingface.co/docs/hub/en/spaces-overview) to create a Gradio Space, with a limited exception for free accounts on ZeroGPU. The live app therefore runs on Modal: https://nsh-26--noha-researchmate.us-east.modal.run. The code is the same, and the README header is ready for a Space. A free [static Space](https://huggingface.co/spaces/neural-lab-26/researchmate) presents the project and opens the Modal app inside the page. It contains no Python code and no key, so if the Modal app stops, only the description and the screenshots remain there.

The live app was checked on 31 December 2026. An empty question was refused, one full research run finished in 50.5 seconds, a result file could be downloaded, and requests for `.env` and the server files were refused.
