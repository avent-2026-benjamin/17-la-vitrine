## The problem
Receipts and invoices pile up. Typing them into a budget is tedious; handing them to an AI is fast, but an AI can confidently invent an amount.

## What it does
- Take a photo of a receipt (or drop a PDF invoice) from a phone.
- The AI (Claude, command line) extracts shop, date, lines, VAT and total into a **strict JSON schema**.
- **Deterministic guards** check everything before use. Each receipt ends up "validated" or "to check", with the reason.
- Validated receipts go to the budget or to CSV; per-line categories, price history.

![Sample receipt whose total does not match its lines](../../images/tickets-exemple.webp)

This sample receipt is wrong on purpose: its lines do not add up to the total. It must end up "to check".

## How
- Pure, tested rules: lines add up to the total, quantity × unit price, Belgian VAT rates, base + VAT, plausible dates, positive amounts.
- Invoices: structured payment reference and IBAN checked with **mod 97**.
- On failure, one retry with the error, then "to check". **An amount is never corrected on the user's behalf.**
- A test set and a per-field score measure the AI; tests never call the real AI (recorded answers).

## What I learned
- **AI reads, code decides.** Every AI output is validated by code before it is used.
- On real receipts: 6 out of 6 validated, and an off-topic photo rejected.
- 72 tests; a SHA-256 cache avoids paying twice for the same read.
