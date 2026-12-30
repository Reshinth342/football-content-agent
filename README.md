# FootyTracker · Football Content Agent

Turn a final score into a portrait match graphic and editable posts for Instagram and X. Start with a fictional match, change the score and export a **1080 × 1350 PNG**. Local captions work without accounts or API keys.

![Edit a result, change poster styles and save a Tamil report](demo.gif)

[Full-size screenshot](preview.png) · [What changed](CHANGELOG.md) · [Contribute](CONTRIBUTING.md)

## Start on Windows

After installing the prerequisites below, double-click **Start.cmd** in the extracted folder. It creates a local Python environment and installs dependencies on first use or when requirements change. Open the address printed in the terminal. For manual setup, follow the steps below.


Download and extract the repository. With Python 3.11 installed, open PowerShell in the extracted folder and run

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
~~~

Open [the match desk](http://127.0.0.1:8060). Press Ctrl+C in the terminal to stop. On macOS or Linux use python3.11 and .venv/bin/python instead.

## First post

1. Enter the clubs, score, tournament and venue. The card updates while you type.
2. Select **Generate captions**. Switch platforms to edit each draft separately. Generating again replaces both drafts.
3. Check the facts, copy the caption and download your card. Drafts last until you refresh.

## Match desk

- Switch between English and Tamil drafts and read the score-based match report. Tamil and match reports use local rules. Optional Gemini applies to English social captions.
- Choose a poster style, add your own badges and header photo, then save a PNG. Artwork stays in memory.
- Save the selected caption with a local time under **Plan & share**. The browser keeps it on this device. Select Calendar to download an ICS reminder. Log views and interactions manually to see the engagement rate. Removing the browser data removes the planner.
- Review & share opens the device share sheet on supported browsers. Choose the recipient and complete the share yourself. Use Copy and Download where sharing is unavailable.
- Optionally set FOOTBALL_API_KEY in the server environment for API-Football via API-Sports. Refresh scores on demand. Successful responses are cached for 60 seconds. Provider limits and fees may apply. Live games are kept separate from final score drafts.

## Architecture

~~~mermaid
flowchart LR
  A[Match form] --> B[FastAPI]
  B --> C[Local templates or optional Gemini]
  C --> D[Caption editor]
  D --> E[Browser planner]
  A --> F[Canvas poster]
~~~

## Optional AI

Install google-genai with the same Python interpreter and set GEMINI_API_KEY in the server environment before launching. Optionally set GEMINI_MODEL. Only checking the Gemini box sends your match details for that draft. Provider usage charges may apply. Failed generations fall back to a local template. Verify model output before publishing.

This edition uses the original Python agent, fixture models and hashtag optimizer with a local FastAPI editor. It covers manual full-time results. Live scores refresh on request. The application never reads social account cookies or posts in the background.

## Tests

Install pytest and httpx in the environment, then run python -m pytest. The suite covers result handling, input checks and a mocked AI response. No live key is needed.
