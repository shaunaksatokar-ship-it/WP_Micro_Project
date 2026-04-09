# 🎯 FocusGrid Pro – AI Productivity Heatmap System

A production-ready SaaS-style Django web application that tracks productivity with a GitHub-style heatmap, AI insights, Pomodoro timer, habit tracker, and analytics dashboard.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run migrations
```bash
python manage.py migrate
```

### 3. Seed demo data (optional but recommended)
```bash
python manage.py seed_data --username=demo --days=120
```

### 4. Start the server
```bash
python manage.py runserver
```

### 5. Open in browser
```
http://127.0.0.1:8000/
```

---

## 🔐 Test Credentials

| Role | Username | Password |
|------|----------|----------|
| Demo User | `demo` | `demo1234` |
| Admin | `admin` | `admin1234` |

- **Admin panel:** `http://127.0.0.1:8000/admin/`
- **Login:** `http://127.0.0.1:8000/accounts/login/`
- **Dashboard:** `http://127.0.0.1:8000/dashboard/`

---

## 🏗️ Project Structure

```
focusgrid_pro/
├── focusgrid/               # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/                # Auth app
│   ├── views.py             # Register, login, logout, profile
│   └── urls.py
├── tracker/                 # Core productivity app
│   ├── models.py            # ProductivityLog, Habit, Streak, etc.
│   ├── views.py             # All tracker + API views
│   ├── urls.py
│   ├── admin.py
│   └── management/commands/seed_data.py
├── dashboard/               # Dashboard app
│   ├── views.py             # Main dashboard + history
│   └── urls.py
├── templates/
│   ├── base.html            # Dark glass theme base
│   ├── landing.html         # Public landing page
│   ├── accounts/
│   │   ├── login.html
│   │   ├── register.html
│   │   └── profile.html
│   ├── tracker/
│   │   ├── log.html         # Productivity log form
│   │   └── heatmap.html     # Cal-Heatmap visualization
│   └── dashboard/
│       ├── dashboard.html   # Main dashboard
│       └── history.html     # Full history table
├── static/
├── requirements.txt
└── README.md
```

---

## 📦 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 6.x |
| Database | SQLite (PostgreSQL-ready) |
| Frontend | HTML + Tailwind CSS (CDN) |
| Animations | GSAP 3.x |
| Charts | Chart.js 4.x |
| Heatmap | Cal-Heatmap 4.x |
| Icons | Lucide Icons |

---

## ⚙️ Features

### 🔐 Authentication
- User registration with validation
- Login / Logout with session management
- CSRF protection on all forms

### 📊 Productivity Tracking
- Log daily hours worked + tasks completed
- **Score formula:** `score = (hours × 2) + (tasks × 3)`
- Interactive range sliders with live score preview
- Quick-fill presets (Light/Normal/Power day)
- Notes support per entry

### 🔥 Heatmap
- GitHub-style Cal-Heatmap for the past 12 months
- Color intensity based on productivity score
- Score distribution doughnut chart
- Monthly totals bar chart
- Animated stat counters

### 📈 Analytics Dashboard
- Weekly bar chart (Hours / Tasks / Score toggle)
- 30-day trend area chart
- All-time stats: total hours, tasks, score, days

### 🧠 AI Insights
- Rule-based analysis engine (no external API needed)
- Analyzes avg hours, tasks, streak, efficiency
- Animated typing text reveal
- Priority-ranked suggestions (High / Medium / Low)
- Auto-refreshable

### ⏱️ Pomodoro Timer
- 25 / 50 / 90 minute modes
- SVG ring progress animation
- Auto-logs session when complete (+hours to today)
- Session count shown on dashboard

### 🔥 Streak System
- Tracks consecutive active days
- Resets if a day is missed
- Longest streak record kept

### 🎯 Goal System
- Set daily hours & tasks goals
- Weekly hours goal
- Live progress bars on dashboard
- Edit via modal (no page reload)

### 🧩 Habit Tracker
- Up to 10 custom habits with emoji icons
- Toggle completion state per day
- Add/delete habits dynamically
- Completion count shown

---

## 🎨 UI/UX Design

- **Theme:** Dark (#0f172a background)
- **Accent:** Neon green (#22c55e)
- **Cards:** Glassmorphism with blur + border glow on hover
- **Fonts:** Inter (Google Fonts) + JetBrains Mono
- **Animations:** GSAP page load, card stagger, counter animations
- **Responsive:** Mobile-first, works on all screen sizes
- **Micro-interactions:** Hover lifts, progress bars, toast notifications

---

## 🔧 Configuration

### Switch to PostgreSQL
In `focusgrid/settings.py`, uncomment the PostgreSQL block and set:
```bash
export DB_NAME=focusgrid
export DB_USER=postgres
export DB_PASSWORD=yourpassword
export DB_HOST=localhost
```

### Environment Variables
```bash
SECRET_KEY=your-secret-key-here
DEBUG=False
DB_NAME=focusgrid
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
```

---

## 🧪 Sample Data

Run the seed command to generate 120 days of realistic test data:
```bash
python manage.py seed_data --username=demo --days=120
```

Options:
- `--username` — Target user (creates if not exists)
- `--days` — How many days of history to generate

---

## 🔑 Key URLs

| URL | Description |
|-----|-------------|
| `/` | Landing page |
| `/accounts/login/` | Login |
| `/accounts/register/` | Register |
| `/dashboard/` | Main dashboard |
| `/tracker/log/` | Log today's work |
| `/tracker/heatmap/` | Productivity heatmap |
| `/dashboard/history/` | Full history |
| `/admin/` | Django admin |
| `/tracker/api/heatmap-data/` | Heatmap JSON API |
| `/tracker/api/ai-insights/` | AI insights JSON API |
| `/tracker/api/weekly-chart/` | Weekly chart data |
