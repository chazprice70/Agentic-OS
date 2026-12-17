# Agentic OS: rules for Claude Code

Keep this file short. It loads on every message, so every line costs tokens.

## Token-efficient working
- Read existing files before writing. Don't re-read unless changed.
- Thorough in reasoning, concise in output.
- Prefer targeted edits over rewriting whole files.
- Skip files over 100KB unless required.
- Simplest working solution. No speculative features or extras.
- Test or check the result before declaring done.
- No sycophantic openers or closing fluff.
- No emojis or em-dashes.
- Do not guess APIs, versions, flags, commit SHAs, or package names. Verify by reading code or docs first.
- Never invent file paths, endpoints, or field names. If a value is unknown, say so.
- If a step fails: state what failed, why, and what was tried. Then stop.
- The owner's instructions always override this file.

## Project rules that stay in force
- Ask before anything that can't be undone or goes outside the project: uploads, posting, sending, deleting, spending credits.
- This repo is served publicly on GitHub Pages: no names, private notes, prices or account details in it.

---
Token rules adapted from [claude-token-efficient](https://github.com/drona23/claude-token-efficient)
(CLAUDE.md and profiles/CLAUDE.agents.md), MIT License, Copyright (c) 2026 drona23. Full licence: licenses/claude-token-efficient-MIT.txt
