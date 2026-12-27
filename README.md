# Krikbuzz Live V4.1 — Final International Edition

**AI-Powered Real-Time Cricket Simulation and Analytics Platform**  
Final-year / portfolio project. Independent simulated cricket match centre with a FastAPI backend, SQLite, native JavaScript, responsive CSS, canvas charts, WebSocket replay, optional Redis and Gemini. This is **not** a live external cricket data feed. All scores, tracking, abilities, team form, fantasy points and probability estimates are synthetic. National/team names are real; squads are illustrative historical selections and do not represent live official rosters. Flag credits are in static/flags/credits.json; West Indies has an original WI badge, not an official national flag.

## Final international-only edition

- **Two simultaneous live matches.** The two live cards have independent scores, fixtures, WebSocket streams, per-channel sequence replay, predictions, chat, poll, fantasy selection and admin controls. Click either card to switch; no page reload. Each channel has its own schedule. Home, results and upcoming views use the selected channel (both live scores remain visible). An independent demo can schedule the same squad on both channels; this is not a real-world roster-conflict scheduler.
- **Automatic milestone celebrations.** A batter crossing 50 or 100 triggers a compact gold 50 HALF CENTURY or 100 CENTURY display with the player's name in the existing centre ball-results area for 3 seconds. No click, no modal. Subsequent deliveries continue updating live score and stats; the newest delivery reappears after the timer. 150, 200 and hat-trick use the same mechanism. Fresh events only, no old replay celebrations; simultaneous celebrations queue. Reduced motion turns off animation.
- **Expanded cricket rules:** LBW Umpire's Call and third-umpire style review, simulated retired hurt and reserve fielder (not a full concussion-substitution rule), day/night effect, Test follow-on, declarations and accelerated session breaks; synthetic ball speed, shot type and shot breakdown. Rule models are educational approximations, not official adjudication.
- **International teams only:** India, Australia, England, New Zealand, South Africa, Pakistan, Sri Lanka, Afghanistan, Bangladesh and West Indies. Each has an illustrative historical 11-player selection (110 real player names, not current official lineups). The built-in league is 45 matches, a nine-round round robin with each team meeting every other team once. Season 2 begins at match 46. Both channels have independent standings. The main points table has P, W, L, T, NRR and PTS (2 for a win, 1 for tie/draw), plus Orange/Purple Cap and records as before. NRR excludes Test and Super Over innings. No domestic teams, bracket panel or qualification odds in the dashboard. Custom series points tables appear only when a custom series is scheduled. The legacy knockout API remains callable for backwards compatibility using international teams only; it is not exposed in the standard dashboard. Rankings, recent form, venue performance and virtual fantasy suggestions use simulator history.
- **Fan experience:** global search for teams, players, live and archived matches; match-specific assistant/history; pin score, full-screen score, notification inbox, profile achievements, scorecard PDF for live or archived match. Offline snapshots remain channel-scoped.
- **AI assistance:** strategy suggestions from current state, XI order recommendation and virtual fantasy picks are deterministic/grounded suggestions; Gemini optionally selects verified responses. Not an independent predictive ML model.

## 1. Windows CMD (recommended)

1. Stop the previous version (Ctrl+C). Extract this ZIP into a **new folder**. Do not run from inside the ZIP.
2. Open the extracted Krikbuzz_Live_Final folder in File Explorer; type `cmd` in the address bar and press Enter.
3. Ensure Python 3.11+ is installed and on PATH.

```cmd
start.bat
```

The script creates .venv, installs required packages, and starts Uvicorn on localhost. Open **http://127.0.0.1:8000/**. Keep CMD open. Stop with Ctrl+C. The **/docs** route is developer Swagger documentation, not the dashboard. If cache shows old styling, press Ctrl+F5.

The Final edition uses a new krikbuzz_final.db database and new browser cache namespace. Previous V2/V3/V4/V4.1 data is not automatically migrated; keep your previous project and database as a backup. Create a new fan account in Final. Do not copy old databases into this version. Old backups are rejected to avoid reintroducing incompatible club records. If another server is listening on port 8000, stop it first.

### Enable Gemini and an administrator (optional)

Before starting, in CMD (choose your own strong password; substitute your actual key):

```cmd
set GEMINI_API_KEY=YOUR_ACTUAL_KEY
set ADMIN_EMAIL=admin@krikbuzz.local
set ADMIN_PASSWORD=YOUR_OWN_STRONG_PASSWORD
start.bat
```

Alternatively: `copy .env.example .env` then edit .env with Notepad; uncomment the parameters and replace placeholders. Do not share API keys/passwords. Gemini is optional: grounded built-in answers work without a key. Admin account is created on initial startup when ADMIN_PASSWORD is supplied; if the database already has that admin account, its existing password remains. Sign in with your admin email and password to reveal the Admin navigation.

### Manual startup (without batch)

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

For Linux/macOS: `bash start.sh`.

## 2. Feature walkthrough

- **Live match centre:** original V3.1 compact scoreboard, team flags, small CSS-illustrated player stickers (not exact likenesses), automatic centre delivery indicator, recent over inside scoreboard, strike/non-strike/current bowler stats, complete scorecard, commentary, light/dark theme, motion control, milestone celebrations, wickets, prediction, chat, stats and squad tabs. Centre result automatically changes from WebSocket events without clicks.
- **V4 match lab:** animated last-ball pitch diagram, pitch landing map, wagon wheel, filters for individual batter/bowler, Manhattan run-per-over chart, worm progression chart, highlights timeline (last 240 indexed deliveries), current impact ranking, preview and match analysis, score sharing, educational rain calculator. Tracking is generated by the engine, not measured real shots. Accessible score tables and explanatory labels accompany graphics.
- **Formats:** T20 (120 balls, 4-over bowling cap, 6-over initial powerplay); ODI (300 balls, 10-over bowling cap, 10-over initial powerplay); Test (four innings, aggregate chase, innings victory, tie/draw, no bowling over cap beyond innings duration, no free hit). Channel 1 defaults to T20 and channel 2 to ODI. Admin can queue any format on either channel.
- **Realism:** format-specific shot weights, synthetic batting/bowling/aggression ratings, current innings form, fatigue/fitness estimates, pitch/weather effects, legal strike rotation, wides/no-balls, realistic core dismissals, two reviews per team per innings (synthetic DRS, retains successful reviews and Umpire’s Call), bowling cap and non-consecutive overs, T20/ODI tie Super Overs. Test has no Super Over.
- **Rain and breaks:** Rain-weather limited-overs fixture triggers one short interruption early in first innings, with equal quotas reduced to 15 T20 or 40 ODI overs. Both teams use the same reduced quota. The rain what-if calculator uses proportional overs and ignores wickets/resources; explicitly **not official DLS**. Test format uses a shortened demo of 120 overs per innings and 450 overs overall, with automatic 200-run follow-on, optional engine-driven declarations, accelerated lunch/tea/stumps, and no Test rain reductions. Innings break and next fixture countdowns are accelerated.
- **AI:** optional Gemini chooses grounded verified answer/commentary variants; deterministic fallback never requires a key. Pre-match context, match analysis/report, player impact, common Telugu or English score questions, conversation history and supported browser speech recognition. The Telugu assistant uses a limited set of grounded question categories, not a general translator; Gemini live verification requires a key. Reports are derived from actual simulator state; no unconstrained AI scores.
- **Profiles and records:** simulated career aggregates, batting/bowling rankings, player comparison, head-to-head (filter format), team form and win streak, default season points/caps and custom tournament standings.
- **Fan hub:** signed-in fans vote once (may update vote), save favourite teams and players, receive filtered wicket alerts, select three players for the next match with one captain (virtual points only: 1/run, 24/wicket, 3/maiden, captain 2x), share scorecard via native share/clipboard or text download. No payments, cash or wagering. A saved fantasy selection locks the next fixture against changes until it begins.
- **Admin:** sign in as admin, pause/resume, change interval 0.25–30 seconds, generate one delivery manually even when paused, queue T20/ODI/Test with pitch/weather/venue, reorder supplied XI, optional synthetic rating override, schedule an international round robin (2–10 supplied teams), remove queued fixtures, download SQLite backup. The current match is allowed to finish; new fixtures queued FIFO. Team/player editing is limited to supplied 10 international teams and 110 illustrative historical players, per-fixture order and ability override rather than arbitrary user-created team or player databases. Named custom tournaments are grouped by name; use unique names for separate events.
- **PWA:** once opened online, static assets and latest local score snapshot are cached. Installable on supported browsers/localhost/HTTPS. Offline viewing only, not offline match simulation. Wicket notification support depends on browser permissions; optional VAPID background push needs configuration and network.

## 3. Architecture

```
Browser UI / PWA
  | REST (auth / match / fan / admin / analytics)
  | WebSocket (delivery stream + sequence replay)
FastAPI + SQLite (transactional match state + event outbox)
  | Cricket engine (rules, conditions, delivery telemetry)
  | Analytics (estimates, stats, reports)
  | Optional Gemini (selects verified text)
  | Optional Redis publish/subscribe (wake-up notifications)
```

One simulator write across local processes is elected via a shared SQLite write transaction. Durable sequence and event-log replay recover missed balls and suppress duplicates. V4 delivery_index stores compact searchable ball data apart from full delivery snapshots. Shared control and queue state is persisted. For real multi-host production use a shared server database such as PostgreSQL, TLS, scoped credentials, bounded replay pagination, rate limiting for every API, migrations, retention, logging and monitoring. SQLite+Redis demonstration is not a production distributed database.

## 4. Required API contracts (preserved)

Original match id demo remains supported; arena-2 is the second independently simulated channel. match_no distinguishes successive fixtures within each channel. Sequence numbers increase independently by channel across restarts. Use matchId=arena-2 for scoped V4 APIs and WebSocket connections. Original response keys and routes retained; fields extended for V4.1.

| Method | Endpoint | Request / result |
|---|---|---|
| GET | /api/health | status |
| POST | /api/auth/signup | email,password,name → token,user |
| POST | /api/auth/login | email,password → token,user |
| GET | /api/matches | matches, upcoming, completed |
| GET | /api/matches/demo/balls?since=0 | balls in seq order |
| WS | /ws?matchId=demo&since=0 | type=ball, seq, state and event messages |
| POST | /api/matches/demo/predictions | innings,over,bucket (0-5,6-10,11+) |
| GET | /api/matches/demo/leaderboard | leaderboard |
| POST | /api/matches/demo/chat | text; blocked abuse, 5 attempts/10s |
| POST | /api/matches/demo/ask | question, optional language=en/te → answer,ai,source |
| POST | /api/matches/demo/simulate | admin only; one delivery |

Original /recent, /predictions/me, GET /chat, /analysis, /api/teams, /api/players, /api/tournament, /api/photos (empty object, no photos), /api/auth/me, /api/auth/logout, /api/admin/status and push endpoints remain. Protected calls use Authorization: Bearer TOKEN. Predictions use the next open over and settle with 10 exact / 3 adjacent / 0 wrong; Super Over excluded. V4 extends legal prediction innings range to 1–4 and overs to 120 depending on current format. Unplayed predictions may remain pending. All details and schemas are in /docs.

### New API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/v4/config | Formats and conditions |
| GET | /api/v4/control | Shared playback state |
| GET | /api/v4/insights?match_no=... | Preview, report, impact, telemetry |
| GET | /api/v4/report?kind=preview&match_no=... | Verified preview/report with optional Gemini selection |
| GET | /api/v4/head-to-head?batter=...&bowler=...&format=all | Simulated pair aggregates |
| GET | /api/v4/team-form | Recent results / streaks |
| GET | /api/v4/series?name=... | Named tournament table |
| GET | /api/v4/rain-estimate?score=150&first_overs=20&chase_overs=15 | Educational what-if |
| GET/POST | /api/v4/poll | Poll count / signed-in vote |
| GET/POST | /api/v4/favourites | Signed-in preferences |
| GET/POST | /api/v4/fantasy | Next fixture and virtual squad |
| POST | /api/v4/admin/control | paused, interval (admin) |
| GET/POST | /api/v4/admin/queue | Custom fixture queue (admin) |
| DELETE | /api/v4/admin/queue/{id} | Remove queued fixture (admin) |
| POST | /api/v4/admin/series | International round-robin schedule (admin; legacy knockout parameter retained) |
| GET | /api/v4/admin/backup | Consistent private SQLite archive (admin) |

### V4.1 additions

| Method | Endpoint | Result |
|---|---|---|
| GET | /api/v41/live | Both live channel summaries |
| GET | /api/v41/search?q=... | Match/team/player search |
| GET | /api/v41/archive/{mid}/{n} | Match snapshot |
| GET | /api/v41/scorecard/{mid}/{n}.pdf | Download PDF |
| GET | /api/v41/profile | Signed-in fan achievements |
| GET | /api/v41/brackets?matchId=arena-2 | Legacy API (not shown in dashboard) |
| GET | /api/v41/records | Simulated rankings/venue records |
| GET | /api/v41/player-form?name=... | Recent match form |
| GET | /api/v41/fantasy-suggestion?matchId=arena-2 | Virtual squad recommendation |

## 5. Test instructions

```cmd
test.bat
```

Or run after standard startup dependencies are installed:

```cmd
.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe tests\load_test.py
.venv\Scripts\python.exe tests\two_instance_test.py
```

If Node.js is installed, run `python tests/frontend_events.py` to test the production receive handler and the V4/V4.1 extensions in a DOM harness. For graphical browser checks, install Playwright + Chromium separately: `pip install playwright`, `python -m playwright install chromium`, start a disposable server, and run `python tests/browser_smoke.py`. The browser script creates a test fan and message. Use CHROMIUM_PATH if Chromium is installed outside Playwright. See TEST_RESULTS.md for actual results, not just intended coverage.

## 6. Optional Redis & Docker deployment

Install Docker Desktop; open project CMD. Create .env (or copy .env.example), add optional credentials if needed.

```cmd
copy .env.example .env
docker compose up --build
```

Open http://127.0.0.1:8000 and http://127.0.0.1:8001. Both instances share the /data SQLite volume and optional Redis notification bus. Stop with `docker compose down`. The database volume persists. Docker/real Redis are optional; normal Windows CMD startup needs neither.

For hosting a private demo on a VM, build the included Dockerfile, mount a persistent data volume, provide environment variables, use an HTTPS reverse proxy that allows WebSocket upgrades, and firewall direct application port access. Do not publish this local demo without hardening, privacy review, credential management, backup policy and production load testing. No public cloud account or URL is created by this ZIP.

## 7. Backup and recovery

Admin dashboard → Download database backup. A consistent SQLite backup is created even while simulation is running. It contains password hashes, session records, chat and match data; **keep private**. For recovery, stop all app instances, store a copy safely and run:

```cmd
.venv\Scripts\python.exe restore_backup.py "C:\path\krikbuzz_final_backup.db" --confirm-stopped
```

For an alternate DB_PATH, pass `--target "C:\path\your_database.db"`. Script checks integrity and Final database identity, backs up current destination before replacement, and removes stale WAL/SHM files. Restart afterward.

## 8. Background notifications

For optional web push: install requirements-optional.txt and run generate_push_keys.py; copy generated VAPID settings to .env, set VAPID_SUBJECT, restart sign in, and enable notifications. Never disclose the private key. Browser local alerts require permission and an open site; background delivery also requires compatible browser/push network. Preferences filter notifications by matching fixture teams or delivery players.

## 9. Project structure

```
Krikbuzz_Live_Final/
  app.py                 FastAPI, auth, SQLite, WS, fan/admin APIs
  engine.py              Format-aware cricket state machine
  analytics.py           Derived statistics and estimates
  v4.py                  Format, tracking, rain and impact helpers
  static/                Responsive UI, V4 lab/fan/admin JS, flags, PWA
  tests/                 Original + V4 tests, 50-client and browser harness
  restore_backup.py      Offline V4 database recovery
  generate_push_keys.py  Optional VAPID keys
  start.bat / start.sh   Startup scripts
  test.bat               Windows automated tests
  Dockerfile / compose.yaml
  .env.example           Optional config template
  README.md
  TEST_RESULTS.md
```

Original small player stickers are procedural illustrations, not exact likenesses or copied provider art. Flag attribution is available in the footer. Real-world stats, official DLS, complete ICC Test playing conditions, a calibrated prediction model, true motion tracking, real cloud hosting and production security/scaling guarantees are intentionally outside this demo's scope.

## Final submission update

See [ARCHITECTURE.md](ARCHITECTURE.md) for the system diagram, data model and trade-offs. The All Overs tab shows current fixture innings, bowler, delivery symbols, over totals and dismissals, with expandable commentary. Voice questions auto-submit after final recognition and answers are spoken; typed questions can opt in to audio. Browser speech support varies. Moderation is best effort. The additive `GET /api/matches/{mid}/overs?match_no=1` returns compact delivery records.

### Evaluation login
Use Sign in → create account with a disposable email and a unique password to test fan features. Admin credentials are configured privately through environment variables; no public admin password is provided. If the evaluator requires a pre-created test login, create a dedicated fan account on the deployed service and supply it through the approved submission channel. Free-host database resets can invalidate accounts.

### AI usage log (development disclosure)
ChatGPT assisted with source generation, iterative UI and feature changes, architecture documentation and regression testing. Gemini is an optional runtime component for grounded answer selection and chat moderation. The developer must review the implementation, verify deployment and disclose AI assistance according to the assignment rules; this is not a claim of unaided authorship.
