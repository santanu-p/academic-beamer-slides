# Client shims

`SKILL.md` is the canonical, complete skill. For Agent Skills-compatible
clients (Claude Code, Codex, Gemini CLI, Antigravity), place the full folder
under `.agents/skills/academic-beamer-slides/` (or the client's global
skills directory). The files here are compact shims for instruction-file
workflows:

- `AGENTS.md` - for Codex, Antigravity, and other `AGENTS.md`-based agents:
  copy to your project root (or merge into an existing `AGENTS.md`).
- `GEMINI.md` - for Gemini CLI / Antigravity: place at `.gemini/GEMINI.md` or
  `GEMINI.md` in your project root.
- `copilot-instructions.md` - for GitHub Copilot / VS Code: place at
  `.github/copilot-instructions.md` in your repo.
- `cursor-rules.mdc` - for Cursor: place at `.cursor/rules/beamer.mdc`.

If a shim and `SKILL.md` ever disagree, `SKILL.md` wins.
