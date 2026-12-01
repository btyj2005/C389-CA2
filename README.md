# HabitFlow · Streamlit frontend (C389 CA2 S3)

A responsive frontend prototype with five selectable colour palettes, animated gradient, animated progress, hover effects, and a reduced-motion option. Default Studio theme is sand, charcoal and copper. Daily habits, local expense tracking, weekly progress, coach preview and an embedded n8n chat widget configuration are provided.

## Run on Windows
Open this folder in VS Code. In its terminal:

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501. Use the theme selector in the sidebar. Switch off Live colour animation if desired. If `py` is unavailable, use `python` to create the environment.

## Demo vs live
All dashboard records are example data / session-only local records. No dashboard operation writes to Google Sheets. Refreshing or restarting may clear the session. The local chat is a rule-based preview, not a language model. The missed-yesterday preview is not a proactive notification. Streaks use Singapore dates; today is not counted as a missed day before it ends. Each habit is assumed daily and can be marked once per date (toggle to undo).

## Integration handoff to n8n teammate
- Use the existing single Hub from Lessons 9–13 and add S3 as its seventh tool (action-based). Preserve finance tools and spreadsheet tabs. Add `habits` and a once-daily scheduled workflow which computes broken streaks in code, sends a real nudge through the chosen channel, and obtains spending from Analyst if included.
- Publish the Hub Chat Trigger in embedded mode. Set Allowed Origins to the exact served origin (for local test `http://localhost:8501`, or the deployed HTTPS origin). Do not use `*`. CORS is not authentication: use test data and configure appropriate access protection before exposing real data.
- Paste the HTTPS production Chat Trigger URL in Settings. The AI coach page embeds the official `@n8n/chat` widget from its CDN in a Streamlit component. Internet access is required. Confirm the iframe sends the expected Origin and test the actual workflow; never broaden CORS just to bypass a failure. Widget docs: https://www.npmjs.com/package/@n8n/chat.
- Later replace local habit/finance data with agreed authenticated n8n data endpoints (or keep dashboard demo-only). Do not show local counts as live sheet counts. Do not put Google credentials or model keys in the frontend.
- Test before and after the extension, including baseline finance, a combined habit + spending request, five Lesson 12 failure cases, cold/warm response time, actual sheet writes, once-daily proactive nudge and confirmation before deletion.

## Local verification
`python -m unittest -v test_logic.py` tests deterministic date/streak, weekly totals, spending and URL validation; `python -m py_compile app.py logic.py` validates syntax. Rendered Streamlit/browser and live n8n tests still need to be done on your computer.

## Studio UI update

Replace `app.py`, `style.css` and `.streamlit/config.toml` together; back up your current files first if you changed them. The updated frontend uses `st.html()` for complete custom markup instead of parsing it as Markdown. Theme tokens are generated in Python from the selected palette and apply to native buttons, cards, fields, chart and the embedded chat's supplied theme variables. Live animation can be disabled and OS reduced-motion preferences are respected. Fonts are downloaded from Google Fonts if available, with system fallbacks.

Run from the project folder:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

QA: Python compilation and all five existing logic tests passed. CSS declarations were parsed with tinycss2; the five palettes passed checks for main foreground/background, muted text, primary button text and banner text contrast. A Chromium HTML/CSS fixture using the actual overview markup tested seven chart columns, theme-dependent primary button colours, hover transform and mobile overflow. This fixture is a visual preview, not the actual Streamlit app. Streamlit was not installed in the test environment and its installation was unavailable. Verify all five pages, controls and the embedded chat in your own running Streamlit environment. No Google Sheets sync or n8n daily job has been added; your teammate's workflow is unchanged.
