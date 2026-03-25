# SMS Best Practices

## Compliance (TCPA)

**Required for all SMS programs in the US:**

1. **Get consent first** — You must have explicit opt-in before sending. Buying phone lists and texting cold is illegal under TCPA.
2. **Honor STOP** — If someone replies STOP, UNSUBSCRIBE, QUIT, END, or CANCEL, remove them immediately. MTA handles this automatically.
3. **Identify yourself** — Include your business name or the recipient should know who you are from context.
4. **Include opt-out** — Marketing messages must include "Reply STOP to opt out" or similar.
5. **Keep records** — Document how and when each contact opted in.

**Exemptions:**
- Transactional messages (order confirmations, appointment reminders, security alerts) have looser rules but still need prior consent.
- Existing business relationships allow follow-up but not cold marketing.

## Character Limits

| Length | Segments | Cost |
|--------|----------|------|
| 1-160 chars | 1 segment | 1 credit |
| 161-320 chars | 2 segments | 2 credits |
| 321-480 chars | 3 segments | 3 credits |

**Tips to stay under 160:**
- Use abbreviations sparingly (appt, info, mins)
- Skip unnecessary words ("Hi" vs "Hi there")
- Use short URLs (bit.ly or similar)
- Test with `python mta_sms.py length "your message"`
- If over 160, consider splitting into two intentional messages

**Special characters** (emojis, non-ASCII) switch encoding from GSM-7 to UCS-2, reducing the limit from 160 to 70 chars per segment. Avoid emojis in business SMS unless intentional.

## Timing

**Best send times (US):**

| Use Case | Best Time | Avoid |
|----------|-----------|-------|
| Appointment reminders | 24h before, then 2h before | Before 8am or after 9pm |
| Marketing/promos | Tue-Thu 10am-12pm or 2-4pm | Weekends, holidays, late night |
| Transactional (orders) | Immediately | Never delay order confirmations |
| Alerts/urgent | Immediately | — |
| Follow-ups | Business hours, 1-3 days after | Same day (feels pushy) |

**Never send between 9pm and 8am** local time unless it's truly urgent. Some states have specific quiet hours laws.

## Deliverability

**Do:**
- Keep messages short and clear
- Include a clear call to action
- Use the recipient's name when possible
- Send from a consistent number
- Space out bulk sends (use the `--delay` flag)

**Don't:**
- Use ALL CAPS (looks like spam)
- Include multiple URLs in one message
- Use URL shorteners excessively (carriers flag them)
- Send identical messages to large lists rapidly
- Use spam trigger phrases: "FREE!!!", "Act now!", "Limited time!"

## Rate Limiting

The MTA API allows **25 requests per 15 seconds**.

- The `mta_sms.py` script uses a 0.7-second delay between bulk sends by default
- For extra safety, increase with `--delay 1.0`
- If you hit 429 errors, increase the delay
- For very large lists (1000+), consider splitting into batches with longer pauses between batches

## Conversations vs. Broadcasts

**Conversational SMS** (1:1):
- Appointment reminders, follow-ups, customer service
- Check replies regularly with `mta_sms.py replies`
- Respond promptly — SMS has a high expectation of quick response

**Broadcast SMS** (1:many):
- Announcements, alerts, marketing campaigns
- Always include opt-out language
- Monitor reply rate and unsubscribes

## Measuring Success

| Metric | Good | Great |
|--------|------|-------|
| Delivery rate | >95% | >98% |
| Open rate | SMS is ~98% open | — |
| Reply rate (conversational) | >10% | >25% |
| Opt-out rate | <3% per campaign | <1% |
| Click-through (if URL) | >5% | >15% |

Track sends with `mta_sms.py history` and replies with `mta_sms.py replies`.
