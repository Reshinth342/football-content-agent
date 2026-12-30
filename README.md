# FootyTracker · Football Content Agent

Turn a final score into a portrait match graphic and editable posts for Instagram and X. Start with a fictional match, change the score and export a **1080 × 1350 PNG**. Local captions work without accounts or API keys.

![Match studio with a live scorecard and caption editor](preview.png)

## Start on Windows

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

## Optional AI

Install google-genai with the same Python interpreter and set GEMINI_API_KEY in the server environment before launching. Optionally set GEMINI_MODEL. Only checking the Gemini box sends your match details for that draft. Provider usage charges may apply. Failed generations fall back to a local template. Verify model output before publishing.

This edition uses the original Python agent, fixture models and hashtag optimizer with a local FastAPI editor. It covers manual full-time results. It does not monitor matches, access browser profiles or publish to social accounts.

## Tests

Install pytest and httpx in the environment, then run python -m pytest. The suite covers result handling, input checks and a mocked AI response. No live key is needed.
