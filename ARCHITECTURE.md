# Krikbuzz Live — Architecture

## System diagram

```mermaid
flowchart TD
 B[Browser UI / PWA] -->|REST JSON| A[FastAPI / Uvicorn]
 A -->|WebSocket events and sequence replay| B
 A --> E[Cricket simulation engine]
 A --> N[Analytics and verified answer candidates]
 E --> D[(SQLite WAL database)]
 A --> D
 N --> G[Optional Gemini candidate selection]
 A <-->|Optional event wake-up| R[Redis Pub/Sub]
 B --> V[Browser speech recognition and synthesis]
 B --> C[Service worker and local score cache]
```

The application simulates cricket; it does not consume a real live-score feed. `app.py` owns API routes, authentication, persistence and event delivery; `engine.py` owns match rules; `analytics.py`, `v4.py` and `v41.py` provide estimates, tracking and reports. `static/app.js`, `v4-ui.js`, `v41-ui.js` and `final-update.js` implement the interface. Two independent channels (`demo`, `arena-2`) maintain their own match and delivery sequences.

## Data model

| Table | Key / relationship | Purpose |
|---|---|---|
| users | id; unique email | Fan/admin identity and password hash |
| tokens | token_hash; uid references user logically | Expiring bearer sessions |
| state | mid | Current match JSON and last tick |
| balls | mid, seq; match_no | Durable delivery snapshots and replay |
| delivery_index | mid, seq | Searchable batter, bowler, format and delivery facts |
| history | mid, match_no | Completed fixture snapshots |
| commentary | mid, seq | Enriched commentary |
| events | id | Durable event outbox |
| predictions | mid, uid, match_no, innings, over | Fan picks and settled points |
| chats / chat_attempts | id / uid, ts | Messages and rate limiting |
| controls / schedule | mid / id | Simulator controls and queued fixtures |
| fantasy / polls | mid, uid, match_no | Virtual selections and votes |
| favourites | uid | User preferences |
| push / push_owner | endpoint | Notification subscription and owner |
| brackets / app_meta | mid, name / key | Tournament brackets and metadata |

Relationships above are logical; not all are enforced by foreign-key constraints. Player and team definitions are supplied by the engine; innings, batting and bowling figures are nested in match JSON.

## Delivery and recovery

A SQLite immediate write transaction serializes simulator updates across processes sharing the database. The engine applies legal deliveries, extras, wickets, strike rotation, bowling limits and format-specific rules. State, delivery records and events are persisted; WebSocket clients receive ordered events. On reconnect, `since` requests missed deliveries. The server registers the client queue before reading its replay snapshot and suppresses already-covered events; the browser ignores duplicate sequence numbers. Optional Redis Pub/Sub wakes other processes; the database remains the source of truth. All Overs fetches compact delivery records for the current fixture and merges live events by sequence, including extras and wickets. Offline PWA retains the latest score snapshot, not a full offline simulator or guaranteed full over history.

## AI and voice

The existing ask endpoint returns verified simulator facts; optional Gemini selects from bounded candidates rather than inventing scores. English and limited Telugu questions are supported. Browser speech recognition submits a final transcript once recognition ends; voice-origin answers are read aloud with speech synthesis, and typed answers can opt in. Browser permissions, language voices and recognition availability vary. Audio is handled by browser speech services, which may use remote processing. Backend lexical moderation covers common English, Telugu and Hindi abuse in questions, answers and chat; optional Gemini moderation remains on fan chat. This is best-effort filtering, not a guarantee against every spelling or context.

## Security and deployment

Passwords are hashed, sessions use hashed bearer tokens with expiry, admin routes check role, and chat is rate limited. Keep `.env`, API keys, admin passwords, private push keys and local databases out of Git. Render runs `uvicorn app:app --host 0.0.0.0 --port $PORT`; HTTPS is provided by the host. Free hosting can sleep and lose SQLite data on restart/redeploy. Redis and push are optional and require separate configuration. Use a disposable fan account for evaluation; never publish admin credentials.

## Trade-offs and scaling

SQLite simplifies local installation and transactional consistency but full JSON delivery snapshots and unbounded replay grow with usage. Redis alone does not make separate host-local SQLite files consistent. For a target of 100,000 concurrent fans (design target, not measured capacity), migrate durable state to PostgreSQL, partition by match, use a single elected writer per match, bounded replay and retention, compact events, horizontally scaled WebSocket gateways, Redis or a durable broker, CDN static assets, backpressure, observability and staged load tests. Grounded AI reduces hallucinations at the cost of limited question coverage. Simulation probabilities, DRS and tracking are synthetic, not official measurements. Browser speech avoids a mandatory paid voice API but has variable support. Existing API contracts are retained; the overs endpoint is additive.

## Validation

Existing API, engine and frontend regression tests are in `tests/`. See `TEST_RESULTS.md` for historical results and the update notes. Hosted capacity, microphone permissions, real speech playback and live Gemini credentials require separate deployment/browser validation.
