# mcp-browser

Browse and install MCP (Model Context Protocol) servers from your terminal.

Works with [OpenClaw](https://github.com/openclaw/openclaw), Claude Desktop, or any MCP-compatible client.

## Install

```bash
# Clone
git clone https://github.com/connorgallic/mcp-browser.git
cd mcp-browser

# Make executable
chmod +x mcp_browser.py

# Optional: symlink to PATH
ln -s $(pwd)/mcp_browser.py /usr/local/bin/mcp-browser
```

No dependencies required — uses Python standard library only.

## Usage

```bash
# Search for servers
mcp-browser search database
mcp-browser search github

# Browse by category
mcp-browser browse
mcp-browser browse --category productivity

# Install a server
mcp-browser install mcp-postgres
mcp-browser install mcp-github

# List installed servers
mcp-browser list

# Get server details
mcp-browser info mcp-postgres

# Update a server
mcp-browser update mcp-postgres

# Uninstall
mcp-browser uninstall mcp-postgres

# Show categories
mcp-browser categories
```

## Available Servers

| Server | Category | Description |
|--------|----------|-------------|
| mcp-postgres | database | PostgreSQL database access |
| mcp-sqlite | database | SQLite database access |
| mcp-filesystem | filesystem | File system operations |
| mcp-github | dev | GitHub API (repos, issues, PRs) |
| mcp-git | dev | Git operations |
| mcp-brave-search | web | Brave Search API |
| mcp-puppeteer | web | Browser automation |
| mcp-fetch | web | HTTP fetch |
| mcp-slack | productivity | Slack workspace |
| mcp-google-drive | productivity | Google Drive |
| mcp-notion | productivity | Notion workspace |
| mcp-linear | productivity | Linear issues |
| mcp-memory | ai | Knowledge graph memory |
| mcp-sequential-thinking | ai | Dynamic problem-solving |
| mcp-exa | web | Exa neural search |

## Categories

- **database** — PostgreSQL, SQLite, etc.
- **filesystem** — File operations
- **web** — Browser, search, APIs
- **dev** — Git, GitHub
- **productivity** — Slack, Notion, Linear
- **ai** — Memory, reasoning extensions

## How It Works

1. **Search/Browse** — Query the built-in registry of known MCP servers
2. **Install** — Clones the repo, installs dependencies (npm/pip), saves metadata
3. **Configure** — Shows you what to add to your MCP client config

Servers are installed to `~/.openclaw/mcp-servers/` by default.

## Configuration

After installing a server, add it to your MCP client config.

**OpenClaw** (`~/.openclaw/config.yaml`):
```yaml
mcp:
  servers:
    mcp-postgres:
      command: node
      args: ["~/.openclaw/mcp-servers/mcp-postgres/dist/index.js"]
      env:
        DATABASE_URL: "postgresql://..."
```

**Claude Desktop** (`claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "postgres": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres"],
      "env": {
        "DATABASE_URL": "postgresql://..."
      }
    }
  }
}
```

## Requirements

- Python 3.8+
- Git
- Node.js (for most MCP servers)

## License

MIT

## Credits

Built for [MeetKai](https://meetkai.xyz) by Connor Gallic.

MCP servers are from [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) and community contributors.

## Related links

- [MeetKai](https://meetkai.xyz) — the operator layer behind Kai CMO workflows.
- [KaiCalls](https://kaicalls.com) — AI voice agents for small-business phone answering and lead capture.
- [Connor Gallic](https://connorgallic.com) — founder building Kai, KaiCalls, and AI automation systems.


---

*Built and maintained by [Connor Gallic](https://pr.linkedin.com/in/cgallic) — connect on LinkedIn.*
