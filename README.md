<div align="center">

<img src="docs/brand/banners/khojlo-social-1200x630-cream.png" alt="Khojlo" width="640">

# Khojlo

**A discovery app that puts new and small local businesses first, and helps people trust what they find.**

Final Year Project, BS Software Engineering, COMSATS University Islamabad, Abbottabad Campus.

![Flutter](https://img.shields.io/badge/Flutter-3.47%2B-02569B?logo=flutter&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python%203.14-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-33%20tables-4169E1?logo=postgresql&logoColor=white)
![OpenStreetMap](https://img.shields.io/badge/Maps-OpenStreetMap-7EBC6F?logo=openstreetmap&logoColor=white)
![Tests](https://img.shields.io/badge/tests-820%20API%20%2B%20270%20app-1D6D5A)

### [Try the live demo](https://khojlo-app.vercel.app)

No sign-up needed: tap **Explore as a customer** or **Explore as an owner**. The demo data is reset every day.

<a href="https://khojlo-app.vercel.app/video/khojlo-intro.mp4"><img src="docs/video/khojlo-intro-preview.webp" alt="Khojlo intro video: finding a new place, asking Kai, checking in and the owner dashboard" width="320"></a>

[Watch the 45-second intro with sound](https://khojlo-app.vercel.app/video/khojlo-intro.mp4)

</div>

## The problem

Search for a café on a map app and you get the same famous names, because results are ordered by popularity and number of reviews.

- **New shops stay invisible.** A bakery that opened last week has no reviews, so nobody is shown it, so it never gets reviews.
- **Customers can't tell what to trust.** Fake reviews, copied listings and scams look just like the real thing.
- **Small owners have no fair way in.** Being seen usually means paying for ads.

## Our answer

Khojlo turns that around for local businesses in Pakistan.

- **A fair chance from day one.** One in every four "For you" places is kept for a new or less-known business.
- **Trust that is earned.** Businesses are verified by automatic checks, and a review counts for more when its writer has a track record.
- **Free tools for owners.** A listing, offers, campaigns, chat and simple analytics, at no cost.

## What it does

| For customers | For business owners | For admins |
|---|---|---|
| Home feed ranked for you, with the reason on every card | List a business with photos, hours, services and a map pin | Queues for reports, spam flags and referred businesses |
| Search, filters and side-by-side comparison | Verified badge, given automatically after four checks | Warn, suspend or ban, with an audit log of every action |
| Map with directions and "open now" | Offers and campaigns that start and end by themselves | Groups of accounts that boost each other, found automatically |
| **Kai**, an AI assistant that answers only from real listings | Reply to reviews and chat with customers | Trust and feed statistics |
| Reviews, "I'm here" check-ins, saved lists, live chat | Views, saves and messages at a glance | |

## Screenshots

<table>
<tr>
<td align="center"><img src="docs/screenshots/home.webp" alt="Home feed" width="240"><br><sub>Home feed</sub></td>
<td align="center"><img src="docs/screenshots/explore.webp" alt="Explore" width="240"><br><sub>Explore</sub></td>
<td align="center"><img src="docs/screenshots/map.webp" alt="Map" width="240"><br><sub>Map</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/screenshots/place.webp" alt="A place" width="240"><br><sub>A place</sub></td>
<td align="center"><img src="docs/screenshots/kai.webp" alt="Kai, the AI assistant" width="240"><br><sub>Kai, the AI assistant</sub></td>
<td align="center"><img src="docs/screenshots/conversation.webp" alt="Chat with a business" width="240"><br><sub>Chat with a business</sub></td>
</tr>
<tr>
<td align="center"><img src="docs/screenshots/dashboard.webp" alt="Owner dashboard" width="240"><br><sub>Owner dashboard</sub></td>
<td align="center"><img src="docs/screenshots/admin.webp" alt="Admin and moderation" width="240"><br><sub>Admin and moderation</sub></td>
</tr>
</table>

All businesses, people and reviews shown are demo data. Photo credits are in [CREDITS.md](backend/app/db/demo_photos/CREDITS.md).

## What makes it interesting

**Kai can't make up a business.** The language model never answers from memory. It calls a search tool, our own engine returns real rows from the database, and the server checks the reply: any business, link or phone number that wasn't in those rows is rejected.

**The feed explains itself.** There were too few real users to train a model honestly, so each place gets a weighted score from nine signals such as taste, distance and freshness. "Why am I seeing this?" shows every part of it.

**Fake reviews lose their weight.** Five brand-new accounts count about as much as one established reviewer. A review written after checking in at the shop counts 1.5 times, and the coordinates used for the check are never stored.

**AI never removes content.** Rules in English, Roman Urdu and Urdu flag spam and scams, and a person decides. Private chats are never scanned.

[How Khojlo works](docs/how-it-works.md) covers each of these in detail.

## Results

| What we measured | Result |
|---|---|
| Automated tests | 820 for the API and 270 for the app, all passing |
| Kai on 43 fixed questions | Every answer grounded in real listings; 90% of answers within 2 to 2.8 s on the fastest provider |
| Small businesses in the feed's top ten | 44.9%, against 16.6% when ranking by interests alone |
| Places people go on to save (recall@10) | 0.719, against 0.690 for interests alone, at a small cost in ordering (nDCG@10 of 0.460 against 0.489) |
| Search | 95% of requests within 150 ms on a local database |
| Moderation rules on wording they had never seen | Catch 36%, with no honest text flagged |

The feed was measured on simulated users, and Kai's questions were adjusted while we fixed errors. The 36% is why a person makes every moderation decision.

## How it is built

```mermaid
flowchart LR
    App["Flutter app<br/>Android and web"] -- "HTTPS + JSON" --> API["FastAPI<br/>routes, services, models"]
    App <-- "WebSocket: live chat" --> API
    API --> DB[("PostgreSQL")]
    API --> FCM["Firebase<br/>push notifications"]
    API --> LLM["Free LLM providers<br/>in a fallback chain"]
    API --> OSM["OpenStreetMap services<br/>addresses and routes"]
```

| Layer | Technology |
|---|---|
| App | Flutter, Riverpod, go_router, MapLibre |
| API | FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| Data | PostgreSQL: 33 tables, 20 migrations |
| AI | Groq, Cerebras, Gemini and others, tried in order. No embeddings or vector database |
| Security | bcrypt, short-lived JWTs, throttled sign-in, hashed one-time codes, role checks |
| Quality | pytest, flutter test, three evaluation suites, GitHub Actions |

```text
api/          Vercel entry point for the API
backend/      FastAPI app: api/ (routes), services/ (rules), models/ (tables), tests, evals
frontend/     Flutter app: lib/core (design system, network) and lib/features/<area>
docs/         how it works, requirements (SRS), diagrams, design, brand, intro video
```

## Run it locally

You need Python 3.14, Flutter 3.47 or later, and PostgreSQL (or Docker).

**1. API**, on http://localhost:8000 with its docs at `/docs`:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env
docker compose up -d               # or set DATABASE_URL in .env to your own PostgreSQL
alembic upgrade head
python -m app.db.seed              # demo businesses, reviews and accounts
uvicorn app.main:app --reload
```

**2. App**, in a second terminal:

```bash
cd frontend
flutter pub get
flutter run -d chrome              # or an Android device
```

On a real phone, run `adb reverse tcp:8000 tcp:8000`, then add `--dart-define=KHOJLO_API=http://127.0.0.1:8000/api/v1`.

**Demo accounts** (password `password123`): `customer@khojlo.app`, `owner@khojlo.app` and `admin@khojlo.app`. Sign in as `maryam@khojlo.app` (cafés) and `danish@khojlo.app` (tailors) to see the same businesses ranked differently.

Kai, push notifications, emails and in-app routes need free keys, listed in [`backend/.env.example`](backend/.env.example). Everything else works without them.

**Tests**

```bash
cd backend && pytest
cd frontend && flutter analyze && flutter test
```

## Deploy to Vercel

The web app and the API deploy as one project: [`vercel.json`](vercel.json) builds the Flutter app and serves the API under `/api`.

1. Import the repository in Vercel and add a **Neon** Postgres database from the project's **Storage** tab. That sets `DATABASE_URL`.
2. Add `SECRET_KEY` (32 characters or more). For a public demo, also add `CRON_SECRET` and `DEMO_MODE=true`.
3. Deploy, then create the tables and demo data once:
   ```bash
   curl -H "Authorization: Bearer <CRON_SECRET>" https://<your-app>.vercel.app/api/v1/cron/reset-demo
   ```

> [!WARNING]
> `DEMO_MODE` lets that address **erase the whole database** and seed it again, which Vercel does every day. Use it only with a database made for the demo.

The demo differs from the full app in three ways: Kai is switched off until a provider key is added, an open chat checks for new messages every 8 seconds instead of using a WebSocket, and the admin account isn't public.

## Limits and what's next

- Check-ins work on Android only, and push notifications reach Android and web only.
- Live chat connections and rate limits are kept in memory, so the full app runs as one server process.
- Next: detecting check-in cheating, strikes with appeals, and the interface in Urdu.

## Team

| Member | Worked on |
|---|---|
| **Sayyam Tahir** ([@sayyam1864](https://github.com/sayyam1864)) | Search, filters and comparison, reviews and ratings, offers and campaigns, admin and moderation (including automatic business verification), business photos and profiles, diagrams and thesis |
| **Nouman Khan** ([@iNoumanMalik](https://github.com/iNoumanMalik)) | Project foundation, accounts and sign-in, maps and directions, live chat and push notifications, Kai, personalised feed, trust and safety, privacy and brand |
| **Kazim Shaukat** | Supported the team across the project |

**Supervisor:** Muhammad Tariq Baloch

This is a showcase copy of our project. Development happens in the team repository, [iNoumanMalik/khojlo](https://github.com/iNoumanMalik/khojlo).
