# FootyTracker · Football Content Agent

[![Python tests](https://github.com/Reshinth342/football-content-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/Reshinth342/football-content-agent/actions/workflows/tests.yml) [![Windows installer](https://github.com/Reshinth342/football-content-agent/actions/workflows/windows.yml/badge.svg)](https://github.com/Reshinth342/football-content-agent/actions/workflows/windows.yml)

Turn a final score into a portrait match graphic and editable posts for Instagram and X. Start with a fictional match, change the score and export a **1080 × 1350 PNG**. Local captions work without accounts or API keys.

**[Download for Windows x64](https://github.com/Reshinth342/football-content-agent/releases/download/v1.2.0/FootyTracker-Setup-x64.exe)** · [SHA-256](https://github.com/Reshinth342/football-content-agent/releases/download/v1.2.0/FootyTracker-Setup-x64.exe.sha256) · [Release notes](https://github.com/Reshinth342/football-content-agent/releases/tag/v1.2.0)

![Edit a result, change poster styles and save a Tamil report](demo.gif)

[Full-size screenshot](preview.png) · [What changed](CHANGELOG.md) · [Contribute](CONTRIBUTING.md)

## Windows x64 installer

[Get the latest Windows release](https://github.com/Reshinth342/football-content-agent/releases/latest) · [Check the build](https://github.com/Reshinth342/football-content-agent/actions/workflows/windows.yml)

1. Download **FootyTracker-Setup-x64.exe** and its matching **.sha256** file. This is an unsigned community build. Compare the checksum with the output of the following PowerShell command before running it.

   ~~~powershell
   Get-FileHash .\FootyTracker-Setup-x64.exe -Algorithm SHA256
   ~~~

2. Install for your Windows account. Open **FootyTracker** in the Start menu. Python and the local editor dependencies are included. Local captions and poster exports work offline.
3. Your browser opens automatically. Keep the console window open while editing. Press Ctrl+C to stop the local server.

To remove the application, use Windows Settings → Apps. User-created files and browser storage may remain. Back up anything you want to keep first.

## Run from source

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

## Publish with approval

**Practice mode is the default.** Open Publishing queue, choose an X or Instagram caption, and review it. Leave the delivery time empty for an immediate simulation. No social request is made in practice mode.

Live posting is optional. Use a private machine. Set environment variables for the server process before starting it. Never place tokens in the HTML, repository, issues or screenshots. Only enable the network you intend to use.

| Service | Server settings |
| --- | --- |
| X | Set X_USERNAME and X_USER_TOKEN. Supply a user OAuth token with profile read and post write access. Text only. The app verifies the connected username before posting. |
| Instagram | Set IG_USER_ID, IG_ACCESS_TOKEN and META_GRAPH_VERSION for the Facebook Login Graph API. Use a professional account with publishing access, a supported version such as v23.0 and a publicly reachable HTTPS JPEG URL that you control. |
| Live switch | Set FOOTY_LIVE to 1 and restart. The editor still starts each review in practice mode. |

Review the network, account, caption, time and media address in the confirmation dialog. For Instagram the hosted JPEG is used. The editor never uploads the canvas automatically. Publishing can incur provider charges. Review [X developer access](https://docs.x.com/) and [Instagram publishing](https://developers.facebook.com/docs/instagram-platform/) first.

The queue runs in one server process for up to seven days. Closing the server discards pending deliveries. Keep your computer awake. Cancel an item while it is Scheduled. Deliveries over two minutes late expire, and uncertain results are never retried automatically. Check the target account before resubmitting. Calendar reminders and saved drafts do not authorize delivery.

## Optional AI

For source installations, install google-genai with the same Python interpreter and set GEMINI_API_KEY in the server environment before launching. Optionally set GEMINI_MODEL. Select the Gemini checkbox for an English draft to send its match details to Google. Provider usage charges may apply. Failed generations fall back to a local template. Verify model output before publishing.

This edition uses the original Python agent, fixture models and hashtag optimizer with a local FastAPI editor. It covers manual full-time results. Live scores refresh on request. The application never reads browser cookies. Only explicitly approved live queue entries can publish in the background.

## Tests

Install pytest and httpx in the environment, then run python -m pytest. The suite covers result handling, input checks and a mocked AI response. Publishing tests simulate both providers, cancellation, account changes and duplicate submissions. No live key is needed.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| The browser did not open | Open [the local desk](http://127.0.0.1:8060/) while the server is running. |
| Live delivery is disabled | Choose an X or Instagram caption. Check the matching server environment settings and restart. A report cannot be sent directly. |
| A caption is stale | Regenerate after changing the score. This replaces your edits, so save a copy first. |
| Publishing is unconfirmed | Check the provider account before taking any further action. A timeout can happen after a successful post. |

The Windows release check installs the EXE and generates a caption from a fictional result. The test suite uses simulated provider responses. It never publishes a real post.
