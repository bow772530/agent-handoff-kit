# agent-handoff-kit

**Stop being the messenger between your AIs.**

You use ChatGPT for planning, Claude Code / Codex for building, Gemini for research.
Every new chat starts from zero. Every AI forgets what the others decided.
And you end up copy-pasting context between windows like a human clipboard.

agent-handoff-kit is a tiny, file-based protocol that fixes this — no server,
no database, no vendor lock-in. Just three plain Markdown files that every AI
reads and writes, plus two checker scripts that keep them honest.

> Born from daily real use: one person running three different AI assistants
> on the same projects, who got tired of re-explaining everything.

[中文说明](README.zh-CN.md)

## The three files

| File | Job | Analogy |
| --- | --- | --- |
| `handover.md` — **Current State** | Short-term progress: what we're doing, what's decided, what's blocked, what's next | The shift-handover sheet |
| `memory-ledger.md` — **Memory Ledger** | Long-term conclusions: preferences, decisions, lessons — each with evidence and a status | The company's institutional memory |
| `inbox/` — **Handoff Inbox** | Plans that need *your* decision, delivered by whichever AI wrote them | The boss's in-tray |

Rules that make it work:

1. **Read before work.** Every AI, at the start of a session, reads the
   Current State and the relevant ledger entries, then plays it back in one
   breath. If it's not in the files, the AI says "I don't know" — no inventing.
2. **Decisions get written down with evidence.** A ledger entry is one line:
   `- [2026-01-01] Conclusion | Source: where it was decided | Status: active`.
   When a decision is overturned, the old line is marked *superseded* with a
   pointer to its replacement — never silently deleted or overwritten.
3. **The human only decides.** An AI that produces a plan needing approval
   drops it into `inbox/` using a fixed evidence-backed format and replies
   "delivered". It never dumps the full text on you to forward to another AI.
4. **Checkers, not trust.** Two zero-dependency Python scripts validate the
   files: missing sections, malformed entries, duplicate conclusions,
   superseded entries without a successor, stale handovers. They only
   report — they never rewrite your conclusions.

## Quick start (5 minutes)

```bash
git clone https://github.com/<you>/agent-handoff-kit
cd your-project
cp ../agent-handoff-kit/templates/handover.md .
cp ../agent-handoff-kit/templates/memory-ledger.md .
cp -r ../agent-handoff-kit/inbox .
cat ../agent-handoff-kit/templates/AGENTS.snippet.md >> AGENTS.md   # or CLAUDE.md
python3 ../agent-handoff-kit/scripts/relay_check.py
python3 ../agent-handoff-kit/scripts/memory_check.py
```

Then tell any AI: *"Read handover.md and memory-ledger.md, play back where
we are, then start."*

Using an agent that supports Skills? Drop `skills/agent-memory/` into your
skills folder and the AI will maintain the ledger and inbox on its own
whenever a decision is settled.

## What's inside

```
templates/
  handover.md          Current State sheet (6 fixed sections)
  memory-ledger.md     Long-term conclusions ledger (5 categories)
  AGENTS.snippet.md    Paste-in rules for AGENTS.md / CLAUDE.md / GEMINI.md
inbox/
  README.md            Inbox rules: fixed delivery format, when to deliver,
                       when NOT to (no chat, no trivia — keep the tray clean)
skills/agent-memory/
  SKILL.md             Agent Skill: maintain ledger + inbox automatically
scripts/
  memory_check.py      Ledger validator + auto index (stdlib only)
  relay_check.py       Handover validator: sections, freshness, rules present
examples/
  inbox-delivery.md    A filled-in example delivery
```

## Design principles

- **Files are the API.** Any AI that can read/write a folder can join.
  No accounts, no sync service — put the folder in git if you want history.
- **Evidence or it didn't happen.** Conclusions without a source don't
  enter the ledger. This one rule kills most AI "false memories".
- **Supersede, don't erase.** You can always trace why a decision changed.
- **The human is the approver, never the courier.**

## License

MIT
