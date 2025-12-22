ARGOS_VERSION = "1.0"

import json
import time
import yaml
import schedule
import logging
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from notifier import send_email
import random


# ================= CONFIG =================

STATE_FILE = "state.json"
LOGIN_URL = "https://prodweb.snu.in/psp/CSPROD/EMPLOYEE/HRMS/?cmd=login"

MAX_RETRIES = 5
BASE_BACKOFF = 2  # seconds

# ================= LOGGING =================

Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    filename="logs/watcher.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# ================= HELPERS =================

def small_delay(min_s=0.6, max_s=1.2):
    time.sleep(random.uniform(min_s, max_s))
    
def load_config():
    with open("config.yaml") as f:
        return yaml.safe_load(f)

def load_previous_state():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)
        
def print_status(new_courses, all_courses):
    print("\n================ ARGOS =================")
    print("Time:", time.strftime("%Y-%m-%d %H:%M:%S"))

    if new_courses:
        print("\nNew CCCs Available:")
        for c in new_courses:
            print(" +", c)

    print("\nAvailable CCCs:")
    for c in all_courses:
        print(" -", c)

    print("=======================================\n")


# ================= CORE =================

def fetch_courses(cfg):
    """
    Returns a dict:
    {
        "CCC     CCC704 - Environmental Studies": True,
        ...
    }
    Presence = availability
    """
    courses = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # ---------- LOGIN ----------
        page.goto(LOGIN_URL, timeout=30000)
        page.fill("input[name='userid']", cfg["login"]["username"])
        page.fill("input[name='pwd']", cfg["login"]["password"])
        page.click("input[type='submit']")
        page.wait_for_load_state("networkidle")
        small_delay(1.0, 1.5)

        # ---------- NAVIGATION ----------
        page.click("text=Self Service")
        small_delay()
        page.click("text=Class Search / Browse Catalog")
        small_delay()
        page.locator("a:has-text('Class Search')").nth(1).click()
        small_delay(1.0,1.6)

        # ---------- FIND SEARCH IFRAME ----------
        frame = None
        for _ in range(30):
            for f in page.frames:
                try:
                    if "Search for Classes" in f.content():
                        frame = f
                        break
                except Exception:
                    pass
            if frame:
                break
            time.sleep(1)

        if frame is None:
            raise RuntimeError("Search iframe not found")

        # ---------- SUBJECT ----------
        subject_sel = "select#SSR_CLSRCH_WRK_SUBJECT_SRCH\\$0"
        frame.wait_for_selector(subject_sel)
        small_delay()

        frame.wait_for_function(
            """() => {
                const s = document.querySelector(
                    'select#SSR_CLSRCH_WRK_SUBJECT_SRCH\\\\$0'
                );
                return s && s.options.length > 1;
            }"""
        )

        frame.select_option(subject_sel, label="Core Common Curriculum")
        small_delay(1.0,2.0)
        # ---------- SEARCH ----------
        frame.evaluate(
            """() => {
                submitAction_win0(
                    document.win0,
                    'CLASS_SRCH_WRK2_SSR_PB_CLASS_SRCH'
                );
            }"""
        )
        small_delay(1.5,2.1)
        # ---------- WAIT FOR RESULTS (HTML POLLING) ----------
        html = ""
        for _ in range(40):  # ~15 seconds max
            html = frame.content()
            if "Collapse section CCC" in html:
                break
            time.sleep(0.5)

        if "Collapse section CCC" not in html:
            raise RuntimeError("CCC course list never appeared")

        # ---------- PARSE COURSES (CANONICAL PEOPLE SOFT WAY) ----------
        soup = BeautifulSoup(html, "html.parser")

        for img in soup.find_all(
            "img",
            alt=lambda x: x and x.startswith("Collapse section CCC")
        ):
            course_name = (
                img["alt"]
                .replace("Collapse section", "")
                .strip()
            )
            courses[course_name] = True

        browser.close()

    return courses

# ================= RETRY =================

def fetch_courses_with_retry(cfg):
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            logging.info(f"Attempt {attempt} to fetch courses")
            return fetch_courses(cfg)
        except Exception as e:
            last_error = e
            wait = BASE_BACKOFF * attempt
            logging.error(f"Fetch failed: {e}. Retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError(last_error)

# ================= MAIN LOOP =================
'''
def check_courses():
    cfg = load_config()
    prev = load_previous_state()
    curr = fetch_courses_with_retry(cfg)

    prev_set = set(prev.keys())
    curr_set = set(curr.keys())

    new_courses = sorted(curr_set - prev_set)
    all_courses = sorted(curr_set)

    # ---------- EMAIL CONTENT ----------
    body_lines = []
    body_lines.append("Argos by Plutonium :P\n")

    if new_courses:
        body_lines.append("New CCCs Available:\n")
        for c in new_courses:
            body_lines.append(c)
        body_lines.append("\n")

    body_lines.append("Available CCCs:\n")
    for c in all_courses:
        body_lines.append(c)

    body = "\n".join(body_lines)

    subject = (
        "NEW CCC AVAILABLE"
        if new_courses
        else "CCC List"
    )

    send_email(cfg, subject, body)

    save_state(curr)
    logging.info("Check completed successfully")
'''

def local_check():
    cfg = load_config()
    prev = load_previous_state()
    curr = fetch_courses_with_retry(cfg)

    prev_set = set(prev.keys())
    curr_set = set(curr.keys())

    new_courses = sorted(curr_set - prev_set)
    all_courses = sorted(curr_set)

    # Local terminal output
    print_status(new_courses, all_courses)

    # Immediate email if NEW CCC appears
    if new_courses:
        logging.info(f"New CCCs detected: {len(new_courses)}")
        notify_new_ccc(new_courses, all_courses, cfg)

    save_state(curr)

def notify_new_ccc(new_courses, all_courses, cfg):
    body = (
        "Argos by Plutonium :P\n\n"
        "New CCCs Available:\n"
        + "\n".join(new_courses)
        + "\n\nAvailable CCCs:\n"
        + "\n".join(all_courses)
    )

    send_email(cfg, "NEW CCC AVAILABLE", body)

def hourly_email():
    cfg = load_config()
    curr = load_previous_state()

    if not curr:
        return

    all_courses = sorted(curr.keys())

    body = (
        "Argos by Plutonium :P\n\n"
        "Available CCCs:\n"
        + "\n".join(all_courses)
    )

    send_email(cfg, "CCC List", body)


# ================= ENTRY =================

if __name__ == "__main__":
    print(f"Argos running locally (v{ARGOS_VERSION})")

    # Fast local monitoring
    schedule.every(2).minutes.do(local_check)

    # Hourly email report
    schedule.every(60).minutes.do(hourly_email)

    # Initial run
    local_check()

    while True:
        schedule.run_pending()
        time.sleep(5)
