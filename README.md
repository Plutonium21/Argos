# Argos

*A Real-Time Course Availability Monitor for High-Traffic University Portals*

---

## 📌 Overview

**Argos** is a Python-based automation system designed to monitor university course registration portals (specifically PeopleSoft-based systems) and notify users when new CCC courses become available.

It solves a real-world problem where high traffic and limited seats make manual course tracking unreliable.

Argos continuously runs as a local service, detects newly available courses, and sends alerts in real time.

---

## ⚙️ Features

* 🔁 **Continuous Monitoring**

  * Polls course listings at configurable intervals

* ⚡ **Real-Time Alerts**

  * Sends immediate email notifications when new courses appear

* 📊 **Scheduled Summaries**

  * Hourly email reports with full course availability

* 🧠 **State-Based Detection**

  * Uses persistent storage (`state.json`) to detect changes

* 🛡️ **Robust Automation**

  * Handles dynamic PeopleSoft UI (iframes, delayed rendering)
  * Uses human-like delays to avoid UI race conditions

* 🖥️ **Local Monitoring Mode**

  * Prints live updates in terminal every few minutes

---

## 🧱 Tech Stack

* Python 3
* Playwright (browser automation)
* BeautifulSoup (HTML parsing)
* SMTP (email notifications)
* Schedule (task scheduling)

---

## 📂 Project Structure

```
Argos/
│
├── watcher.py              # Core monitoring logic
├── notifier.py             # Email notification module
├── config.example.yaml     # Sample configuration
├── requirements.txt        # Dependencies
├── README.md
├── .gitignore
```

---

## 🚀 Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/argos.git
cd argos
```

---

### 2. Create virtual environment

```bash
python -m venv venv
venv\Scripts\activate    # Windows
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

---

### 4. Configure the project

Create a file:

```bash
config.yaml
```

Use the template from `config.example.yaml`.

---

### 5. Run Argos

```bash
python watcher.py
```

---

## 📬 Email Notifications

Argos supports two types of alerts:

### 🔔 Instant Alerts

Triggered immediately when a new course appears.

### 🕒 Hourly Summary

Sends a complete list of currently available courses.

---

## 🖥️ Example Output

```
================ ARGOS =================
Time: 2026-01-07 20:15:44

New CCCs Available:
 + CCC704 - Environmental Studies

Available CCCs:
 - CCC704 - Environmental Studies
 - SWC102 - Understanding Design
=======================================
```

---

## ⚠️ Important Notes

* Do **NOT** commit your `config.yaml` (contains credentials)
* Use **App Passwords** for Gmail (not your actual password)
* Ensure your institution allows automated access

---

## 📈 Future Improvements

* Telegram / WhatsApp alerts
* Headless background service
* Web dashboard
* Database persistence (SQLite/PostgreSQL)

---

## 👤 Author

**Pranshu Upadhyay**

---

## 📜 License

MIT License
