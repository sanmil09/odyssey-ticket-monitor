import os
import requests
from datetime import datetime
from playwright.sync_api import sync_playwright


TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

MOVIE = "The Odyssey"
THEATER = "Cinemark Dallas XD and IMAX"
DATE = "07/25"


def send_telegram(message):
    url = (
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    requests.post(url, json=payload)


def check_tickets():

    found = False
    available_times = []

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=True
        )

        page = browser.new_page()

        try:
            # Cinemark main site
            page.goto(
                "https://www.cinemark.com",
                timeout=60000
            )

            page.wait_for_timeout(5000)

            # Search movie
            page.get_by_text(
                MOVIE,
                exact=False
            ).first.click(timeout=10000)

            page.wait_for_timeout(5000)

            content = page.content()

            # Basic availability detection
            # We will refine selectors after first run

            if "Sold Out" not in content:
                found = True
                available_times.append(
                    "Possible availability detected"
                )

        except Exception as e:
            print(
                "Error:",
                e
            )

        finally:
            browser.close()


    if found:

        message = f"""
🎬 Ticket Alert!

Movie:
{MOVIE}

Theater:
{THEATER}

Date:
Saturday July 25

Status:
{', '.join(available_times)}

Checked:
{datetime.now()}
"""

        send_telegram(message)

    else:
        print(
            f"{datetime.now()} - No tickets found"
        )


if __name__ == "__main__":
    check_tickets()
