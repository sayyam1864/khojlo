# How Khojlo works

What each feature does, how it is built and why. For the short version, see the [README](../README.md).

## 1. How the main features work

### 1.1 Sign-up, sign-in and sessions
- **Sign-up with email:** the user agrees to the privacy policy (a box that is never pre-ticked), we create the account, then email a **6-digit code (OTP)** to verify the address. Google sign-in is also supported.
- **Sessions:** after sign-in the backend gives two **JWT tokens**: an **access token** (30 minutes) and a **refresh token** (14 days). The app keeps them in the phone's secure storage and refreshes quietly, so users aren't asked to sign in again every half hour.
- **Forgot password:** email a code, check it, then a short-lived (10 minute) reset token lets the user set a new password.
- **Delete account:** the user re-enters the password and everything is removed at once, including profile, photos, reviews, chats and businesses.

### 1.2 Listings and the Verified badge
An owner fills in category, description, address, map pin, phone, photos, hours and services. A business is listed immediately, but the **Verified badge is given automatically** when all four checks pass:
1. The owner's email is verified.
2. The profile is complete.
3. The owner took a **storefront photo in the app** (a sign or shop front).
4. There are no open reports or flags.

If checks 1 to 3 pass but check 4 fails, an admin is asked to look. Changing the name or location removes the badge until a new storefront photo is taken. So no admin has to approve each business by hand.

### 1.3 Photos
Every uploaded photo is **re-encoded** on the server. This straightens it, **strips hidden metadata including GPS location**, makes a large and a small version, and finds the focal point so cards crop nicely. Files that aren't real images are rejected.

### 1.4 Search, filters and compare
Search turns the typed words into matches against name, category, services, tagline, address and description. Each place scores **points by where it matched** (an exact name match scores far higher than a mention in the description). Ties go to newer businesses, then to the kind of place the user likes, then to nearer and better-rated ones. A popular place never outranks a better text match. Filters cover category, price, open now, offers, rating and distance. Compare shows several businesses side by side.

### 1.5 Maps and "open now"
The map uses OpenStreetMap tiles. Distance is worked out with the haversine formula. "Open now" uses the business's opening hours in Pakistan time (Asia/Karachi). Addresses are turned into map points by free geocoding services.

### 1.6 Reviews and ratings
- A review needs a **verified email**, an account older than 24 hours, and is limited to 5 a day.
- Ratings are **trust-weighted**: a brand-new account counts for less than an established one, so five fake new accounts weigh about the same as one real reviewer.
- A small-count prior pulls ratings toward the average, so one 5-star review can't make a place look perfect.
- Owners can reply, readers can vote "helpful", and anyone can report a review.
- A **"Visited" review** (written after an "I'm here" check-in) counts 1.5 times.

### 1.7 Offers and campaigns
Owners create **offers** (a deal) and **campaigns** (a promotion that highlights offers for a period). We don't store a status; the **dates decide** whether an offer is scheduled, active or expired, so nothing needs to run at midnight.

### 1.8 Chat and notifications
- Messages are saved through normal REST calls. If the other person has the app open, a **WebSocket** announces the message instantly; if not, **Firebase push** wakes their device.
- Messages appear straight away as "Sending…" and become sent when the server confirms. A random client id means a retry never duplicates a message.
- The **notifications list** (bell) shows offers, trending places, and new reviews and replies.
- Private chat text is **never scanned** by our moderation. We only detect mass-messaging patterns.

### 1.9 Kai, the AI assistant
Kai answers questions like "a quiet café open now near F-7". It uses **RAG without embeddings**:
1. The model doesn't answer from memory. It calls a **tool** such as `search_businesses(category=cafe, open_now=true, near=F-7)`.
2. The backend runs the request through our own search engine and returns **real rows** from the database.
3. The model writes a short answer from those rows only, naming places by id.
4. The server **checks the answer**: any id, link, email or phone it didn't retrieve is rejected. One retry, then a fixed honest fallback.

So Kai **can't invent a business or a phone number**, and it is **read-only** (it can't change anything). It works in three scopes: the general assistant, "Ask Kai about this place" on a business page, and **owner notes** (short public text, such as delivery areas, that Kai may read). Limits: 500 characters per message, 20 messages an hour, 60 a day, 20 seconds per turn, chats kept 30 days. We only send the typed message and public business data to the AI provider, never names, emails, phones, locations or private chats. If one free provider is down, the next in the chain is used. We chose English-only so quality stays high.

### 1.10 The "For you" feed (personalization)
This is **not machine learning**. It is a **weighted, explainable score** between 0 and 1 for each business:

`match 38% + similar 15% + near 10% + quality 10% + fresh/trust 7% + trending 6% + small 5% + open-now 5% + time-of-day 4%`

Minus a penalty for tiredness (seeing the same thing too often) and for "show fewer like this". The biggest part of the score becomes the **reason shown on the card** ("Because you saved cafés"), and **"Why am I seeing this?"** shows the details. "Similar" comes from **co-visitation** (people who viewed this also viewed that). **1 in 4 slots** is kept for new or less-seen businesses, so small shops get exposure. Weights are set by hand because we have too little real activity to train a model, and each one can be defended. We measure changes with an offline test (`python -m evals.recs.run`). Users can switch personalization off and clear their activity. Activity is kept 90 days and only for signed-in users.

## 2. Trust, safety and moderation (Module 8)

The idea: **anyone can post, but only trusted content spreads.** Three layers work together.

1. **Automatic rules** read reviews, replies, listings and offers. They catch abuse words, leaked personal details, bursts of 5-star reviews from new accounts, duplicate listings, and look-alikes of famous brands. The text cleaner defeats common tricks such as `b h e n`, `k4njar`, invisible characters and Urdu digits. The rules cover English, Roman Urdu and Urdu script. A flag usually hides nothing; an admin decides. Only the worst categories (hate, leaked personal details, brand look-alikes) are **held** until an admin reviews them.
2. **Hidden trust scores** (never shown as a number). Account trust decides how much a review counts. Business trust decides who gets the spotlight for new places and who may send pushes.
3. **Admin tools:** an admin dashboard with reports, flags, a trust card and a "Home feed" card. **AI never removes content.** A human always decides.

**Anti-cheating:**
- **"I'm here" check-ins** (Android) compare the phone's position with the shop's pin (within 150 m). **The coordinates are thrown away and never stored.** It makes a fake visit take effort, though not impossible, which is why a Visited review counts 1.5 times and not ten.
- One account per mailbox (`ali.raza+2@gmail.com` and `aliraza@gmail.com` are the same inbox).
- A review needs a verified email, plus the 24-hour account age and daily limits.
- **Review rings** (groups of accounts boosting each other) are detected.
- Reserved names block fake "official" listings, and removed listings are kept as records for one year, so a banned shop can't simply return.
- **Honesty about results:** we measure our moderation on a **fresh test set (36%)**, not the set we tuned on (100%).

## 3. Security: what protects users

| Area | What we do |
|---|---|
| **Passwords** | Hashed with **bcrypt** (salted, slow on purpose). We never store or log the real password. |
| **Sessions** | Signed **JWT** tokens, short-lived (30 min), refreshed with a 14-day token. The app keeps them in the platform's **secure storage**. |
| **Brute force** | Sign-in is **throttled** (5 failures per account, 30 per IP, in 15 minutes). OTP codes expire in 10 minutes, allow 5 tries, 5 per day and a 45-second resend gap. |
| **OTP codes** | Stored only as an **HMAC-SHA256 hash**, so a leaked database doesn't reveal codes. |
| **Secrets** | Keys live in a private `.env` file that is **never in Git** (the repo is public). In production the server **refuses to start with a weak `SECRET_KEY`** and hides the API docs page. |
| **Access control** | Every request is checked by role (customer, owner, admin). Owners can only edit their own business. |
| **Input safety** | FastAPI and Pydantic validate every input. SQLAlchemy uses parameterised queries, which protects against SQL injection. |
| **WebSocket** | The token is sent in the first message, **not in the URL**, because URLs are logged. |
| **Photos** | Re-encoded, metadata and GPS stripped, non-images rejected. |
| **Privacy** | Consent is recorded by version, and a policy change asks everyone again. Full **account deletion**. Location is never stored. Chat is never scanned. Activity is kept 90 days, Kai chats 30 days. |
| **AI safety** | Kai is read-only, answers only from database rows, and checks its own output. It treats reviews and listings as untrusted text. Personal data never goes to AI providers. |
| **Abuse limits** | Rate limits on sign-in, OTP, reviews, Kai and mass messaging. |
| **Throwaway emails** | Disposable email domains are blocked at sign-up. |

**Known limits:** the rate limiters and live-chat connections live in memory, so the full version runs as one server worker; check-ins can be faked by a modified app, which is why they only raise a review's weight; and free AI tiers have quotas.

## 4. The data (PostgreSQL, 33 tables)

Main groups: **users** (one table with a role column), **businesses** (profile, services, hours, photos, offers, campaigns), **reviews** (reviews, votes, reports, owner replies), **chat** (conversations, messages, reports), **notifications** (and push tokens), **Kai** (conversations, messages), **activity** (views, saves, searches, user events), **moderation** (flags, reports, actions, holds, tombstones) and **check-ins**.

Rules that live in the database: foreign keys with `ON DELETE CASCADE` (deleting a user cleans up everything), unique constraints (one review per user per business) and indexes for fast search. **Alembic migrations** record every change, so every copy of the database stays in step.

Speed note: with a hosted database every query costs a network round trip, so we **load in bulk, never one query per business**. A test (`test_feed_speed.py`) enforces this. A 60-second cache holds numbers shared by everyone.

## 5. The app (Flutter)

- **Five-tab dock:** Home, Explore, Map, Chat, Business.
- **Folders:** `frontend/lib/features/` holds one folder per feature (auth, discovery, search, maps, chat, kai, reviews, admin and others). `core/` holds the shared design system, networking and storage.
- **Riverpod** providers fetch data and keep screens updated. **Dio** makes the API calls and refreshes expired tokens. **go_router** handles navigation and sends signed-out users to sign-in.
- The design (colours, fonts, glass surfaces) follows `docs/design/Khojlo App.dc.html`. The app handles loading, error and offline states on every screen.

## 6. Testing and quality

- **Backend:** 820 pytest tests, using an in-memory database and a **fake AI** (`FakeKai`), so no real key or network is needed. This includes tests for security, deletion, trust and speed.
- **App:** 268 Flutter tests and 0 `flutter analyze` issues.
- **Evaluations (not just unit tests):** a moderation eval (36% on fresh data, our honest number), a recommendation eval (better recall than the older simple method), and a Kai eval of 43 questions. We never tune rules to the test sets.
- **Device testing:** seven manual cases (D-1 to D-7) were run on a real phone and passed.
- **Speed:** the SRS target is a Kai reply within 5 seconds for 90% of requests, and a test caps the number of queries Home may use. The measured response times are in the thesis (Chapter 6).

## 7. Why we made these choices

- **Why not a trained ML recommender?** There isn't enough real user activity to train one, and an explainable score can be defended weight by weight and shows users a real reason.
- **Why no embeddings or vector database for Kai?** Our data is structured (category, price, hours, distance), so exact search is more accurate than similarity search, and it needs no new infrastructure.
- **Why free AI providers?** The project has no budget, and a fallback chain keeps it working. Claude or another paid model can be added by adding one API key.
- **Why automatic verification?** It scales without admins approving every shop, and it is hard to fake because the storefront photo is taken inside the app.
- **Why does AI never remove content?** A wrong automated removal harms a real business. Humans make the final call.
- **Why one table for all users?** One account system with a role is simpler, and a customer can later become an owner.
- **Why OpenStreetMap?** It is free and needs no payment details.
