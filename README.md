# Smart-Treasure-Hunt-and-Event-Platform

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/Django-6.1-green.svg)](https://djangoproject.com)
[![PostgreSQL](https://img.shields.io/badge/Database-Supabase%20PostgreSQL%2017-336791.svg)](https://supabase.com)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

An advanced, cloud-native event management, ticketing, and interactive GPS-geofenced treasure hunt platform built with Python 3.13, Django 6.1, Supabase Cloud (PostgreSQL 17), Apple-inspired glassmorphism UI, Razorpay payment gateway, and automated QR ticket dispatching via Gmail SMTP.

---

## Final Year Project Highlights

- **Project Title:** Smart-Treasure-Hunt-and-Event-Platform: Cloud-Native Event Management and Autonomous Geofenced Treasure Hunt Engine
- **Core Domain:** Full-Stack Web Architecture, Spatial Computing & Geofencing, Cryptographic Verification, Role-Based Access Control (RBAC).

---

## Key Features

1. **Role-Based Access Control (RBAC):**
   - **Participant / Hunter:** Browse events, book passes, verify email, pay via Razorpay / Card / UPI, solve checkpoints in geofenced hunt arenas, and compete on live leaderboards.
   - **Event Organizer:** Create, price (Free or Paid), and manage events; inspect attendee rosters; scan gate tickets.
   - **Admin / Superuser:** Central Control Room (`/admin-portal/`), cross-organizer event management, financial analytics, and full Django Admin access (`/admin/`).

2. **Smart Treasure Hunt Engine:**
   - **GPS Geofencing:** Mathematical Haversine verification ensures hunters are within 50 meters of the physical checkpoint.
   - **Live QR Scanning:** Camera-based QR scanner validates physical clue tokens on site.
   - **Dynamic Clue Unlocking:** Sequential progression with hint penalty deduction and competitive real-time leaderboard ranking.

3. **Gatekeeper Admission Scanner:**
   - Real-time admission desk QR scanner (`/checkin/`) with camera feed and photo upload decoding.
   - Instant ticket validation, check-in timestamps, and duplicate admission rejection.

4. **Payments & Session Security:**
   - **Razorpay Integration:** UPI, QR, NetBanking, Cards, and Instant Demo Gateway.
   - **25-Minute Reservation Window:** Live countdown clock with automatic session expiration to prevent double-charging and release seats.

5. **Email System & Live Mail Server Validation:**
   - **Real-Time DNS/MX Validation:** Rejects non-existent domains and temporary disposable inboxes.
   - **6-Digit OTP Email Verification:** One-time code verification to ensure only active, reachable emails can book passes.
   - **Automated QR Ticket Dispatch:** Instant high-res QR code delivery to attendee email via Gmail SMTP.

6. **Apple / Responsive UI:**
   - Mobile slide-out drawer sidebar (left-side navigation).
   - Tablet-optimized adaptive 2-column layout.
   - Apple SF Pro aesthetics with glassmorphic backdrop filters and native iOS safe-area margins.

---

## Project Structure

```text
event_treasure_hunt/
├── accounts/         # Authentication, UserProfile, Role management & Email validation
├── core/             # Django settings, WSGI/ASGI, base URLs
├── events/           # Event catalog, ticket generation, QR gate scanner & email service
├── hunt/             # Treasure Hunt engine, geofencing, QR checkpoint verification & leaderboard
├── payments/         # Razorpay checkout, 25-min session timer & transaction logs
├── static/           # CSS (Apple glassmorphism, responsive styles) and Vanilla JS
├── templates/        # HTML5 templates (Base, Events, Hunt, Payments, Accounts)
├── manage.py
├── requirements.txt
└── .env.example
```

---

## Quick Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Jainamsheth06/Smart-Treasure-Hunt-and-Event-Platform.git
cd Smart-Treasure-Hunt-and-Event-Platform
```

### 2. Set Up Virtual Environment & Dependencies
```bash
python -m venv .env
# Windows:
.env\Scripts\activate
# Linux/macOS:
source .env/bin/activate

pip install -r requirements.txt
```

### 3. Environment Variables
Copy `.env.example` to `.env.local`:
```bash
cp .env.example .env.local
```
Update your database URL (Supabase / PostgreSQL / MySQL) and SMTP credentials in `.env.local`.

### 4. Run Migrations & Start Server
```bash
python manage.py migrate
python manage.py runserver 8080
```
Open [http://127.0.0.1:8080/](http://127.0.0.1:8080/) in your browser.

---

## Seed Accounts (Demo)

| Role | Username | Password |
|---|---|---|
| **Admin** | `admin` | `admin123` |
| **Organizer** | `organizer1` | `organizer123` |
| **Hunter 1** | `hunter1` | `hunter123` |
| **Hunter 2** | `phoenix` | `phoenix123` |

---

## Author
Developed by **[Jainam Sheth](https://github.com/Jainamsheth06)**
