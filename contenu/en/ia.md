In December 2026 I built one project a day with a coding agent (Claude Code), mostly driving it from my phone. Every practice below was tried on a real project before I kept it.

## Starting
- **Plan first**, in verifiable steps, corrected before any code. Fixing a plan takes 30 seconds; redoing code takes 20 minutes.
- **A `CLAUDE.md` per project** from day one: commands, short architecture, pitfalls, and a verifiable **definition of done**.

## Building
- **TDD: failing tests are committed before the code.** They are the contract; the agent never edits them to make its code pass.
- **Subjective choice → three versions, not a debate**: three sub-agents in three git worktrees, then a page comparing them.
- **Split, delegate, integrate**: a written contract, parallel sub-agents that only touch their own files.

## Verifying
- **Every AI output is validated by code** before use: JSON schema, then deterministic rules (sums, dates, mod 97).
- **A prompt is measured** on a test bench with expected answers, not guessed.
- **Guardrails are hooks, not promises**: what the agent must never do is technically blocked, and tested.
- **Check at 390 px**, light and dark, and look at the screenshots: green tests have never seen a page.
- **Generate data with a known answer**, then property-based tests: four bugs found that my hand-written tests missed.
- **An optimising agent works against a frozen benchmark** it cannot modify; every attempt is logged and kept only if it beats the measured noise.
- **Automated review before every merge**, then triage: real finding (failing test, then fix), false, or debatable.

## Shipping and automating
- **One branch per version**, merged only after a real test on a phone.
- **Every repository has CI** running the tests; a red branch is not merged, a red push is not deployed. This site is the example.
- **Any process done twice becomes a versioned skill**; tooling (skills, hooks) lives in a plugin tested like any other project.
- **Usable without AI first**: the tool works on its own, AI is only an accelerator.
