# MTA SMS — Claude Code Skill

Send SMS messages, check replies, and manage contacts from Claude Code using the [Mobile Text Alerts](https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off) API.

## What You Can Do

- **Send texts** — "Send a text to 555-1234 saying your order shipped"
- **Bulk SMS** — Send to a CSV of phone numbers in one command
- **Check replies** — See who replied to your messages
- **Manage contacts** — Add and list subscribers
- **Templates** — Ready-to-use templates for reminders, alerts, follow-ups, and more

## Quick Start

### 1. Install the skill

```bash
# Copy to your project
cp -r mta-sms .claude/skills/

# Or install globally
cp -r mta-sms ~/.agents/skills/
```

### 2. Get your API key

1. Sign up at [mobile-text-alerts.com](https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off)
2. Go to Dashboard > Settings > API
3. Copy your API key

### 3. Set your API key

```bash
export MTA_API_KEY="your-key-here"

# Make it permanent:
echo 'export MTA_API_KEY="your-key-here"' >> ~/.zshrc
```

### 4. Use it

Open Claude Code and say:

> "Send a text to 4025551234 saying Hello from Claude Code!"

Or use the CLI directly:

```bash
python .claude/skills/mta-sms/scripts/mta_sms.py send "4025551234" "Hello!"
```

## CLI Commands

| Command | Description |
|---------|-------------|
| `send PHONE MESSAGE` | Send a single text |
| `bulk FILE.csv MESSAGE` | Send to all numbers in a CSV |
| `replies` | Check for inbound replies |
| `thread ID` | View a conversation |
| `contacts` | List all contacts |
| `add-contact PHONE` | Add a contact |
| `status` | Validate your API key |
| `history` | View local send history |
| `length MESSAGE` | Check character count |

## Requirements

- Python 3.7+
- `requests` library (`pip install requests`)
- MTA API key (sign up at [mobile-text-alerts.com](https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off))

## Included Resources

- **API Reference** — Full MTA API v3 endpoint docs
- **SMS Templates** — 20+ templates for common use cases
- **Best Practices** — TCPA compliance, timing, deliverability tips

## License

MIT
