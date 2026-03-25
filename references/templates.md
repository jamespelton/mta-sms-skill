# SMS Templates

Ready-to-use templates for common SMS use cases. All templates are under 160 characters unless noted.

## Appointment Reminders

**Basic reminder** (89 chars):
```
Hi [name], reminder: your [service] appt is tomorrow at [time]. Reply C to confirm.
```

**Same-day reminder** (76 chars):
```
Hi [name], your [service] appointment is today at [time]. See you soon!
```

**Reschedule offer** (119 chars):
```
Hi [name], your [service] appt is [date] at [time]. Need to reschedule? Reply R or call [phone].
```

## Order Notifications

**Order confirmation** (97 chars):
```
Your order #[id] is confirmed! Estimated delivery: [date]. Track here: [url]
```

**Shipping update** (82 chars):
```
Your order #[id] has shipped! Track your delivery: [url]
```

**Delivery confirmation** (65 chars):
```
Your order #[id] was delivered. Enjoy! Questions? Reply here.
```

## Meeting Reminders

**Quick reminder** (69 chars):
```
Reminder: [meeting name] starts in [time]. Join: [link]
```

**With agenda** (112 chars):
```
[meeting name] starts in 30min. Agenda: [topic]. Join: [link]. Reply if you need to reschedule.
```

## Payment Reminders

**Friendly first notice** (104 chars):
```
Hi [name], invoice #[id] for $[amount] is due [date]. Pay here: [url]. Questions? Just reply.
```

**Past due** (98 chars):
```
Hi [name], your $[amount] payment (invoice #[id]) is past due. Please pay here: [url]
```

## Welcome Messages

**New subscriber** (91 chars):
```
Welcome to [company]! You'll get [frequency] updates about [topic]. Reply STOP to opt out.
```

**After signup** (88 chars):
```
Thanks for signing up, [name]! Here's your [thing]: [url]. Reply HELP for more info.
```

## Follow-ups

**After meeting** (89 chars):
```
Hey [name], great chatting today! Here's what we discussed: [url]. Let me know if questions.
```

**Check-in** (71 chars):
```
Hey [name], just checking in on [topic]. Any updates or questions?
```

**Post-purchase** (93 chars):
```
Hi [name], how's [product] working out? We'd love your feedback: [url]. Reply with thoughts!
```

## Alert Notifications

**System alert** (85 chars):
```
ALERT: [system] is [status]. Action needed: [brief action]. Details: [url]
```

**Urgent alert** (67 chars):
```
URGENT: [description]. Respond ASAP. Details: [url]
```

**Status update** (72 chars):
```
Update: [issue] has been resolved. All systems normal. Details: [url]
```

## Verification / OTP

**Verification code** (55 chars):
```
Your verification code is [code]. Expires in 10 minutes.
```

**Login confirmation** (68 chars):
```
New login detected from [device/location]. Not you? Reply LOCK.
```

## Promotional

**Event invite** (108 chars):
```
You're invited! [event name] on [date] at [time]. [1-line hook]. RSVP: [url]. Reply STOP to opt out.
```

**Limited offer** (95 chars):
```
[Name], [offer description] ends [date]. Claim yours: [url]. Reply STOP to opt out.
```

## Tips for Customization

1. **Keep it under 160 chars** — saves money and delivers as a single message
2. **Personalize with [name]** — even first name boosts response rates
3. **Include a clear CTA** — what should they do? (reply, click, call)
4. **Add opt-out** for marketing messages — "Reply STOP to opt out" (required by TCPA)
5. **Use reply keywords** — "Reply C to confirm" is actionable and trackable
6. **Test the length** — run `python mta_sms.py length "your message"` to check
