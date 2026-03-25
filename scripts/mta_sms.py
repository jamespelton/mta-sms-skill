#!/usr/bin/env python3
"""
MTA SMS — Send texts from Claude Code via Mobile Text Alerts API.

A portable CLI + library for sending SMS, checking replies, and managing
contacts through the MTA API v3.

Setup:
    1. Sign up at https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off
    2. Get your API key from Dashboard > Settings > API
    3. export MTA_API_KEY="your-key-here"

Usage (CLI):
    python mta_sms.py send "4025551234" "Hello from Claude Code!"
    python mta_sms.py bulk contacts.csv "Your appointment is tomorrow"
    python mta_sms.py replies
    python mta_sms.py contacts
    python mta_sms.py add-contact "4025551234" --first "John" --last "Smith"
    python mta_sms.py status
    python mta_sms.py thread 12345

Usage (library):
    from mta_sms import send_sms, check_replies, format_phone
    send_sms("(402) 555-1234", "Hello!")
"""

import argparse
import csv
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import requests
except ImportError:
    print("ERROR: 'requests' package is required.")
    print("Install it: pip install requests")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MTA_API_KEY = os.environ.get("MTA_API_KEY", "")
MTA_BASE_URL = "https://api.mobile-text-alerts.com/v3"
HISTORY_PATH = Path.home() / ".mta-sms-history.json"
SMS_MAX_LENGTH = 160
RATE_LIMIT_DELAY = 0.7  # seconds between sends (25 req / 15 sec = 0.6s min)


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

def _headers():
    """Return auth headers for MTA API."""
    if not MTA_API_KEY:
        print("ERROR: MTA_API_KEY environment variable not set.")
        print()
        print("To get started:")
        print("  1. Sign up at https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off")
        print("  2. Get your API key: Dashboard > Settings > API")
        print("  3. Set it: export MTA_API_KEY=\"your-key-here\"")
        print()
        print("To make it permanent, add to ~/.zshrc or ~/.bashrc:")
        print('  echo \'export MTA_API_KEY="your-key-here"\' >> ~/.zshrc')
        sys.exit(1)
    return {
        "Authorization": f"Bearer {MTA_API_KEY}",
        "Content-Type": "application/json",
    }


# ---------------------------------------------------------------------------
# Phone formatting
# ---------------------------------------------------------------------------

def format_phone(phone_str):
    """Normalize phone string to 11-digit integer for MTA API.

    Accepts any common format:
        "(402) 805-1228" -> 14028051228
        "402-350-9683"   -> 14023509683
        "531.301.7484"   -> 15313017484
        "+14028051228"   -> 14028051228
        "4028051228"     -> 14028051228

    Returns:
        int: 11-digit phone number with leading 1

    Raises:
        ValueError: if the number can't be parsed as a US phone number
    """
    digits = re.sub(r"\D", "", str(phone_str))
    if len(digits) == 10:
        digits = "1" + digits
    if len(digits) != 11 or not digits.startswith("1"):
        raise ValueError(f"Invalid US phone number: {phone_str} -> {digits}")
    return int(digits)


# ---------------------------------------------------------------------------
# Core API operations
# ---------------------------------------------------------------------------

def send_sms(phone, message):
    """Send a single SMS via MTA API.

    Args:
        phone: Phone number (any format — will be normalized)
        message: Text message body

    Returns:
        dict with API response on success, None on failure
    """
    phone_int = format_phone(phone)

    if len(message) > SMS_MAX_LENGTH:
        print(f"  Note: Message is {len(message)} chars ({len(message) - SMS_MAX_LENGTH} over 160-char single segment)")

    payload = {
        "subscribers": [phone_int],
        "message": message,
    }

    try:
        resp = requests.post(
            f"{MTA_BASE_URL}/send",
            headers=_headers(),
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(f"  MTA API error: {e}")
        if resp is not None:
            print(f"  Response: {resp.text[:300]}")
        return None
    except Exception as e:
        print(f"  Send error: {e}")
        return None


def send_bulk(recipients, message, delay=RATE_LIMIT_DELAY):
    """Send SMS to multiple recipients with rate limiting.

    Args:
        recipients: list of phone numbers (any format) or path to CSV file
        message: Text message body
        delay: Seconds between sends (default 0.7s for rate limit safety)

    Returns:
        list of (phone, success, response) tuples
    """
    results = []
    total = len(recipients)

    for i, phone in enumerate(recipients, 1):
        phone = str(phone).strip()
        if not phone:
            continue

        print(f"  [{i}/{total}] Sending to {phone}...", end=" ")
        result = send_sms(phone, message)
        success = result is not None
        results.append((phone, success, result))
        print("OK" if success else "FAILED")

        if i < total:
            time.sleep(delay)

    sent = sum(1 for _, s, _ in results if s)
    print(f"\nDone: {sent}/{total} sent successfully")
    return results


def check_replies(max_pages=10):
    """Poll MTA threads API for inbound replies.

    Scans threads for ones where the latest message is NOT from you
    (i.e., doesn't start with "You:").

    Args:
        max_pages: Maximum pages to scan (50 threads per page)

    Returns:
        list of dicts: {thread_id, name, latest_message, timestamp, unread}
    """
    inbound = []

    for page in range(1, max_pages + 1):
        try:
            resp = requests.get(
                f"{MTA_BASE_URL}/threads",
                headers=_headers(),
                params={"page": page, "pageSize": 50},
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.HTTPError as e:
            print(f"  MTA threads API error (page {page}): {e}")
            break
        except Exception as e:
            print(f"  Threads check error: {e}")
            break

        rows = data.get("data", {}).get("rows", [])
        if not rows:
            break

        for t in rows:
            if not isinstance(t, dict):
                continue
            latest = t.get("latestMessage", {})
            msg_text = latest.get("message", "") if isinstance(latest, dict) else str(latest)
            if msg_text and not msg_text.startswith("You:"):
                inbound.append({
                    "thread_id": t.get("id"),
                    "name": t.get("name", "Unknown"),
                    "latest_message": msg_text,
                    "timestamp": latest.get("timestamp", "") if isinstance(latest, dict) else "",
                    "unread": t.get("unread", False),
                })

    return inbound


def get_thread(thread_id):
    """Get messages from a specific thread.

    Args:
        thread_id: The thread ID to retrieve

    Returns:
        dict with thread data, or None on failure
    """
    try:
        resp = requests.get(
            f"{MTA_BASE_URL}/threads/{thread_id}",
            headers=_headers(),
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  Thread fetch error: {e}")
        return None


def get_subscribers(page=1, page_size=50):
    """List subscribers/contacts.

    Args:
        page: Page number (starts at 1)
        page_size: Results per page (max 50)

    Returns:
        dict with subscriber data, or None on failure
    """
    try:
        resp = requests.get(
            f"{MTA_BASE_URL}/subscribers",
            headers=_headers(),
            params={"page": page, "pageSize": page_size},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  Subscribers fetch error: {e}")
        return None


def add_subscriber(phone, first_name=None, last_name=None):
    """Add a new subscriber/contact.

    Args:
        phone: Phone number (any format)
        first_name: Optional first name
        last_name: Optional last name

    Returns:
        dict with API response, or None on failure
    """
    phone_int = format_phone(phone)
    payload = {"number": phone_int}
    if first_name:
        payload["firstName"] = first_name
    if last_name:
        payload["lastName"] = last_name

    try:
        resp = requests.post(
            f"{MTA_BASE_URL}/subscribers",
            headers=_headers(),
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(f"  Add subscriber error: {e}")
        if resp is not None:
            print(f"  Response: {resp.text[:300]}")
        return None
    except Exception as e:
        print(f"  Add subscriber error: {e}")
        return None


def get_account_info():
    """Validate API key by fetching first page of threads.

    Returns:
        dict with validation info, or None on failure
    """
    try:
        resp = requests.get(
            f"{MTA_BASE_URL}/threads",
            headers=_headers(),
            params={"page": 1, "pageSize": 1},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        total = data.get("data", {}).get("total", 0)
        return {"valid": True, "total_threads": total}
    except requests.exceptions.HTTPError as e:
        if "401" in str(e):
            print("  API key is invalid or expired.")
        else:
            print(f"  API error: {e}")
        return None
    except Exception as e:
        print(f"  Validation error: {e}")
        return None


# ---------------------------------------------------------------------------
# Send history (optional, local tracking)
# ---------------------------------------------------------------------------

def log_send(phone, message, success):
    """Log a sent message to local history file."""
    history = _load_history()
    history["sent"].append({
        "phone": str(format_phone(phone)),
        "message": message[:50],
        "timestamp": datetime.now().isoformat(),
        "success": success,
    })
    _save_history(history)


def get_send_history(limit=50):
    """Get recent send history."""
    history = _load_history()
    return history["sent"][-limit:]


def _load_history():
    if not HISTORY_PATH.exists():
        return {"sent": []}
    try:
        with open(HISTORY_PATH) as f:
            return json.load(f)
    except (json.JSONDecodeError, Exception):
        return {"sent": []}


def _save_history(history):
    with open(HISTORY_PATH, "w") as f:
        json.dump(history, f, indent=2)


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def check_sms_length(message):
    """Check message length against 160-char single segment limit.

    Returns:
        dict with length info
    """
    length = len(message)
    segments = (length + 159) // 160
    return {
        "length": length,
        "segments": segments,
        "over_limit": length > SMS_MAX_LENGTH,
        "chars_over": max(0, length - SMS_MAX_LENGTH),
    }


def load_recipients_csv(csv_path):
    """Load phone numbers from a CSV file.

    Expects a column named 'phone', 'number', or 'mobile'.
    Falls back to the first column if no matching header found.

    Returns:
        list of phone number strings
    """
    phones = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        headers = [h.lower().strip() for h in (reader.fieldnames or [])]

        phone_col = None
        for candidate in ["phone", "number", "mobile", "cell", "telephone"]:
            if candidate in headers:
                phone_col = reader.fieldnames[headers.index(candidate)]
                break

        if phone_col is None and reader.fieldnames:
            phone_col = reader.fieldnames[0]

        if phone_col is None:
            print("ERROR: CSV has no columns")
            return []

        for row in reader:
            val = row.get(phone_col, "").strip()
            if val:
                phones.append(val)

    return phones


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="MTA SMS — Send texts via Mobile Text Alerts API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s send "4025551234" "Hello from Claude Code!"
  %(prog)s bulk contacts.csv "Your appointment is tomorrow at 3pm"
  %(prog)s replies
  %(prog)s contacts
  %(prog)s add-contact "4025551234" --first "John" --last "Smith"
  %(prog)s thread 12345
  %(prog)s status
  %(prog)s history

Get started:
  1. Sign up at https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off
  2. Get your API key: Dashboard > Settings > API
  3. export MTA_API_KEY="your-key-here"
""",
    )
    sub = parser.add_subparsers(dest="command")

    # send
    p_send = sub.add_parser("send", help="Send a single SMS")
    p_send.add_argument("phone", help="Recipient phone number")
    p_send.add_argument("message", help="Message text")

    # bulk
    p_bulk = sub.add_parser("bulk", help="Send SMS to multiple recipients from a CSV")
    p_bulk.add_argument("csv_file", help="CSV file with phone numbers")
    p_bulk.add_argument("message", help="Message text")
    p_bulk.add_argument("--delay", type=float, default=RATE_LIMIT_DELAY, help="Seconds between sends (default: 0.7)")

    # replies
    p_replies = sub.add_parser("replies", help="Check for inbound SMS replies")
    p_replies.add_argument("--pages", type=int, default=10, help="Max pages to scan (default: 10)")

    # thread
    p_thread = sub.add_parser("thread", help="View messages in a specific thread")
    p_thread.add_argument("thread_id", help="Thread ID to view")

    # contacts
    sub.add_parser("contacts", help="List subscribers/contacts")

    # add-contact
    p_add = sub.add_parser("add-contact", help="Add a new contact")
    p_add.add_argument("phone", help="Phone number")
    p_add.add_argument("--first", help="First name")
    p_add.add_argument("--last", help="Last name")

    # status
    sub.add_parser("status", help="Validate API key and show account info")

    # history
    p_hist = sub.add_parser("history", help="Show local send history")
    p_hist.add_argument("--limit", type=int, default=20, help="Number of entries (default: 20)")

    # length
    p_len = sub.add_parser("length", help="Check message character count")
    p_len.add_argument("message", help="Message to check")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    if args.command == "send":
        print(f"Sending to {args.phone}...")
        result = send_sms(args.phone, args.message)
        if result:
            print(f"  Sent! Response: {json.dumps(result, indent=2)}")
            log_send(args.phone, args.message, True)
        else:
            print("  Failed to send.")
            log_send(args.phone, args.message, False)

    elif args.command == "bulk":
        phones = load_recipients_csv(args.csv_file)
        if not phones:
            print("No phone numbers found in CSV.")
            return
        print(f"Sending to {len(phones)} recipients...")
        send_bulk(phones, args.message, delay=args.delay)

    elif args.command == "replies":
        print("Checking for replies...")
        replies = check_replies(max_pages=args.pages)
        if replies:
            print(f"\n{len(replies)} thread(s) with inbound messages:\n")
            for r in replies:
                status = " [UNREAD]" if r["unread"] else ""
                print(f"  Thread {r['thread_id']}: {r['name']}{status}")
                print(f"    Latest: {r['latest_message'][:100]}")
                if r["timestamp"]:
                    print(f"    Time: {r['timestamp']}")
                print()
        else:
            print("No inbound replies found.")

    elif args.command == "thread":
        data = get_thread(args.thread_id)
        if data:
            print(json.dumps(data, indent=2))
        else:
            print("Failed to fetch thread.")

    elif args.command == "contacts":
        data = get_subscribers()
        if data:
            rows = data.get("data", {}).get("rows", [])
            total = data.get("data", {}).get("total", 0)
            print(f"Contacts ({len(rows)} of {total}):\n")
            for s in rows:
                name = f"{s.get('firstName', '')} {s.get('lastName', '')}".strip() or "—"
                print(f"  {s.get('number', 'N/A'):>12}  {name}")
            if total > len(rows):
                print(f"\n  ... and {total - len(rows)} more. Use API pagination for full list.")
        else:
            print("Failed to fetch contacts.")

    elif args.command == "add-contact":
        print(f"Adding contact {args.phone}...")
        result = add_subscriber(args.phone, first_name=args.first, last_name=args.last)
        if result:
            print(f"  Added! Response: {json.dumps(result, indent=2)}")
        else:
            print("  Failed to add contact.")

    elif args.command == "status":
        print("Validating API key...")
        info = get_account_info()
        if info:
            print(f"  API key is valid!")
            print(f"  Total conversation threads: {info.get('total_threads', 'unknown')}")
        else:
            print("  Failed to validate. Check your MTA_API_KEY.")

    elif args.command == "history":
        entries = get_send_history(limit=args.limit)
        if entries:
            print(f"Last {len(entries)} sends:\n")
            for e in entries:
                status = "OK" if e.get("success") else "FAIL"
                print(f"  [{status}] {e.get('timestamp', '?')} -> {e.get('phone', '?')}: {e.get('message', '?')}")
        else:
            print("No send history yet.")

    elif args.command == "length":
        info = check_sms_length(args.message)
        print(f"  Length: {info['length']} chars")
        print(f"  Segments: {info['segments']}")
        if info["over_limit"]:
            print(f"  Over 160 by {info['chars_over']} chars (will send as {info['segments']} segments)")
        else:
            print(f"  Within single segment limit ({SMS_MAX_LENGTH - info['length']} chars remaining)")


if __name__ == "__main__":
    main()
