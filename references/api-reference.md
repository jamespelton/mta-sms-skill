# MTA API v3 Reference

Base URL: `https://api.mobile-text-alerts.com/v3`

## Authentication

All requests require a Bearer token in the Authorization header:

```
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

Sign up at https://mobile-text-alerts.com/signup?a=1197057&monthly=1&promo=50off then get your API key from: Dashboard > Settings > API

## Rate Limits

- **25 requests per 15 seconds**
- For bulk operations, add a 0.7-second delay between requests
- Exceeding the limit returns HTTP 429

## Phone Number Format

The API requires **11-digit integers with a leading 1** (US numbers):

| Input | Formatted |
|-------|-----------|
| `(402) 555-1234` | `14025551234` |
| `402-555-1234` | `14025551234` |
| `+14025551234` | `14025551234` |
| `4025551234` | `14025551234` |

## Endpoints

### POST /send

Send an SMS message to one or more subscribers.

**Request:**
```json
{
  "subscribers": [14025551234],
  "message": "Your appointment is tomorrow at 3pm."
}
```

- `subscribers`: Array of 11-digit phone integers
- `message`: Text string (160 chars = 1 segment, longer messages split into multiple segments)

**Response:** `200 OK` with confirmation object.

**Errors:**
- `401`: Invalid API key
- `429`: Rate limit exceeded
- `400`: Invalid phone number or empty message

### GET /threads

List conversation threads (paginated).

**Parameters:**
- `page` (int): Page number, starting at 1
- `pageSize` (int): Results per page, max 50

**Response:**
```json
{
  "data": {
    "rows": [
      {
        "id": 12345,
        "name": "John Smith",
        "latestMessage": {
          "message": "Thanks, confirmed!",
          "timestamp": "2026-03-25T10:30:00Z"
        },
        "unread": true
      }
    ],
    "total": 150
  }
}
```

**Notes:**
- Threads are sorted by creation date, NOT recent activity
- Outbound messages start with "You:" — inbound messages do not
- To detect replies, check if `latestMessage.message` does NOT start with "You:"

### GET /threads/{id}

Get messages from a specific conversation thread.

**Response:** Thread object with message history.

### GET /subscribers

List all subscribers/contacts (paginated).

**Parameters:**
- `page` (int): Page number
- `pageSize` (int): Results per page, max 50

**Response:**
```json
{
  "data": {
    "rows": [
      {
        "number": 14025551234,
        "firstName": "John",
        "lastName": "Smith"
      }
    ],
    "total": 25
  }
}
```

### POST /subscribers

Add a new subscriber/contact.

**Request:**
```json
{
  "number": 14025551234,
  "firstName": "John",
  "lastName": "Smith"
}
```

- `number` (required): 11-digit phone integer
- `firstName` (optional): First name
- `lastName` (optional): Last name

### GET /account

Get account information (useful for validating API key).

**Response:** Account details including plan info.

## Message Segments

| Chars | Segments | Cost |
|-------|----------|------|
| 1-160 | 1 | 1 credit |
| 161-320 | 2 | 2 credits |
| 321-480 | 3 | 3 credits |

Keep messages under 160 characters when possible for cost efficiency.

## Error Handling

| HTTP Code | Meaning | Action |
|-----------|---------|--------|
| 200 | Success | — |
| 400 | Bad request | Check phone format and message body |
| 401 | Unauthorized | Check API key |
| 403 | Forbidden | Account may be suspended |
| 429 | Rate limited | Wait and retry with longer delay |
| 500 | Server error | Retry after a few seconds |
