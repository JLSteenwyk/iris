"""Project installs verified against skills@1.12.2 (vercel-labs/skills docs/agents.md)."""

CLI = "1.12.2"
DISCOVERY = {"claude-code", "codex", "opencode"}
TARGETS = (
    ("AdaL", "adal", ".adal/skills/"),
    ("AiderDesk", "aider-desk", ".aider-desk/skills/"),
    ("Amp", "amp", ".agents/skills/"),
    ("Antigravity", "antigravity", ".agents/skills/"),
    ("Antigravity CLI", "antigravity-cli", ".agents/skills/"),
    ("AstrBot", "astrbot", "data/skills/"),
    ("Augment", "augment", ".agents/skills/"),
    ("Autohand Code CLI", "autohand-code", ".agents/skills/"),
    ("Claude Code", "claude-code", ".claude/skills/"),
    ("Cline", "cline", ".agents/skills/"),
    ("Code Studio", "codestudio", ".agents/skills/"),
    ("CodeArts Agent", "codearts-agent", ".codeartsdoer/skills/"),
    ("CodeBuddy", "codebuddy", ".codebuddy/skills/"),
    ("Codemaker", "codemaker", ".codemaker/skills/"),
    ("Codex", "codex", ".agents/skills/"),
    ("Command Code", "command-code", ".agents/skills/"),
    ("Continue", "continue", ".continue/skills/"),
    ("Cortex Code", "cortex", ".agents/skills/"),
    ("Crush", "crush", ".agents/skills/"),
    ("Cursor", "cursor", ".agents/skills/"),
    ("Deep Agents", "deepagents", ".agents/skills/"),
    ("Devin for Terminal", "devin", ".agents/skills/"),
    ("Dexto", "dexto", ".agents/skills/"),
    ("Droid", "droid", ".agents/skills/"),
    ("Eve", "eve", "agent/skills/"),
    ("Firebender", "firebender", ".agents/skills/"),
    ("ForgeCode", "forgecode", ".forge/skills/"),
    ("fx", "fx", ".agents/skills/"),
    ("Gemini CLI", "gemini-cli", ".agents/skills/"),
    ("GitHub Copilot", "github-copilot", ".agents/skills/"),
    ("Goose", "goose", ".agents/skills/"),
    ("Grok Build", "grok", ".agents/skills/"),
    ("Hermes Agent", "hermes-agent", ".agents/skills/"),
    ("IBM Bob", "bob", ".bob/skills/"),
    ("inference.sh", "inference-sh", ".inferencesh/skills/"),
    ("Jazz", "jazz", ".jazz/skills/"),
    ("Junie", "junie", ".agents/skills/"),
    ("Kilo Code", "kilo", ".agents/skills/"),
    ("Kimchi", "kimchi", ".agents/skills/"),
    ("Kimi Code CLI", "kimi-code-cli", ".agents/skills/"),
    ("Kiro CLI", "kiro-cli", ".agents/skills/"),
    ("Kode", "kode", ".kode/skills/"),
    ("Lingma", "lingma", ".lingma/skills/"),
    ("Loaf", "loaf", ".agents/skills/"),
    ("MCPJam", "mcpjam", ".agents/skills/"),
    ("MiniMax Code", "minimax-code", ".agents/skills/"),
    ("Mistral Vibe", "mistral-vibe", ".agents/skills/"),
    ("Moxby", "moxby", ".moxby/skills/"),
    ("Mux", "mux", ".agents/skills/"),
    ("Neovate", "neovate", ".neovate/skills/"),
    ("Ona", "ona", ".agents/skills/"),
    ("OpenClaw", "openclaw", ".agents/skills/"),
    ("OpenCode", "opencode", ".agents/skills/"),
    ("OpenHands", "openhands", ".agents/skills/"),
    ("Pi", "pi", ".agents/skills/"),
    ("Pochi", "pochi", ".agents/skills/"),
    ("Posit Assistant", "posit-assistant", ".agents/skills/"),
    ("PromptScript", "promptscript", ".agents/skills/"),
    ("Qoder", "qoder", ".agents/skills/"),
    ("Qoder CN", "qoder-cn", ".agents/skills/"),
    ("Qwen Code", "qwen-code", ".agents/skills/"),
    ("Reasonix", "reasonix", ".agents/skills/"),
    ("Replit", "replit", ".agents/skills/"),
    ("Roo Code", "roo", ".agents/skills/"),
    ("Rovo Dev", "rovodev", ".agents/skills/"),
    ("Sarvam Code", "sarvam-code", ".agents/skills/"),
    ("Tabnine CLI", "tabnine-cli", ".agents/skills/"),
    ("Terramind", "terramind", ".terramind/skills/"),
    ("Tinycloud", "tinycloud", ".tinycloud/skills/"),
    ("Trae", "trae", ".trae/skills/"),
    ("Trae CN", "trae-cn", ".trae/skills/"),
    ("Universal", "universal", ".agents/skills/"),
    ("Warp", "warp", ".agents/skills/"),
    ("Windsurf", "windsurf", ".agents/skills/"),
    ("ZCode", "zcode", ".agents/skills/"),
    ("Zed", "zed", ".agents/skills/"),
    ("Zencoder", "zencoder", ".agents/skills/"),
    ("Zenflow", "zenflow", ".agents/skills/"),
)

COUNT = sum(key != "universal" for _, key, _ in TARGETS)


def directory():
    rows = [
        f"<details><summary>All {COUNT} clients and the Universal option · project folders and CLI names</summary>",
        "",
        f"Verified with [Skills CLI {CLI}](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). Each target installed all 17 skills and ran the local Memory choices command. Discovery means the client itself also listed Iris. Model responses and tool permissions vary.",
        "",
        "| Client | CLI option | Project folder | Checked |",
        "|---|---|---|---|",
    ]
    for name, key, path in TARGETS:
        level = "Install + discovery" if key in DISCOVERY else "Install"
        rows.append(f"| {name} | `-a {key}` | `{path}` | {level} |")
    return "\n".join([*rows, "", "</details>"])


if __name__ == "__main__":
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for path in (root / "README.md", root / "tools/skills-readme.md"):
        start, end = "<!-- targets -->", "<!-- /targets -->"
        before, body = path.read_text().split(start)
        _, after = body.split(end)
        path.write_text(before + start + "\n" + directory() + "\n" + end + after)
