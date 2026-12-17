## The problem
I have a personal organiser (tasks, calendar, shopping, deadlines). I wanted to ask an AI agent "what's on today?" or "add milk to the shopping list" without opening my whole database to it or letting it delete everything.

## What it does
A Python **MCP server** (Model Context Protocol) that exposes the organiser to an agent:

- **reads**: today's summary, upcoming tasks, calendar, deadlines, notes, weather;
- only a few **writes**: add a task or a shopping item, complete a task, jot down an idea;
- **no deletes**, by design.

```text
Me    : what's on today?
Agent : → resume_du_jour
        Calendar: 08:00 work
        Tasks: book the garage …
```

## How
- **Confirmation inside the chat**: a write first returns a question and a code bound to its parameters (HMAC); it only happens on the second call, after my "yes". The standard confirmation dialog appeared on the PC, not on the phone, and the session got stuck.
- **Audit log**: every write attempt, accepted or not, is recorded.
- **GDPR masking** on every answer: IBANs, e-mails, phone numbers, national ID numbers, cards.
- Dates and recurrences are computed by the organiser's own code (Node bridge), not re-implemented.
- Tool descriptions are the agent's real prompt: they are written and reviewed like code.

## What I learned
- An agent tool that writes = narrow scope + audit + confirmation where the user actually is.
- 57 tests against a fake server; no real calls during tests.
