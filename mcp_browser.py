#!/usr/bin/env python3
# mcp-browser: Browse and install MCP servers
# https://github.com/connorgallic/mcp-browser
"""
MCP Browser - Discover and install MCP servers for OpenClaw
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

# Configuration
MCP_REGISTRY_URL = "https://api.github.com/search/repositories"
MCP_INSTALL_DIR = Path.home() / ".openclaw" / "mcp-servers"
OPENCLAW_CONFIG = Path.home() / ".openclaw" / "config.yaml"
CACHE_FILE = Path.home() / ".openclaw" / "mcp-browser-cache.json"
CACHE_TTL = 3600  # 1 hour

# Known MCP servers (curated registry)
KNOWN_SERVERS = {
    "mcp-postgres": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/postgres",
        "runtime": "node",
        "description": "PostgreSQL database access",
        "category": "database",
        "requires": ["DATABASE_URL"]
    },
    "mcp-sqlite": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/sqlite",
        "runtime": "node",
        "description": "SQLite database access",
        "category": "database",
        "requires": []
    },
    "mcp-filesystem": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/filesystem",
        "runtime": "node",
        "description": "File system access with configurable permissions",
        "category": "filesystem",
        "requires": []
    },
    "mcp-github": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/github",
        "runtime": "node",
        "description": "GitHub API access for repos, issues, PRs",
        "category": "dev",
        "requires": ["GITHUB_TOKEN"]
    },
    "mcp-git": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/git",
        "runtime": "node",
        "description": "Git operations (clone, commit, push, etc.)",
        "category": "dev",
        "requires": []
    },
    "mcp-brave-search": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/brave-search",
        "runtime": "node",
        "description": "Web search via Brave Search API",
        "category": "web",
        "requires": ["BRAVE_API_KEY"]
    },
    "mcp-puppeteer": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/puppeteer",
        "runtime": "node",
        "description": "Browser automation via Puppeteer",
        "category": "web",
        "requires": []
    },
    "mcp-fetch": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/fetch",
        "runtime": "node",
        "description": "HTTP fetch for web content",
        "category": "web",
        "requires": []
    },
    "mcp-slack": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/slack",
        "runtime": "node",
        "description": "Slack workspace access",
        "category": "productivity",
        "requires": ["SLACK_BOT_TOKEN"]
    },
    "mcp-google-drive": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/gdrive",
        "runtime": "node",
        "description": "Google Drive file access",
        "category": "productivity",
        "requires": ["GOOGLE_CREDENTIALS"]
    },
    "mcp-memory": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/memory",
        "runtime": "node",
        "description": "Persistent memory via knowledge graph",
        "category": "ai",
        "requires": []
    },
    "mcp-sequential-thinking": {
        "repo": "modelcontextprotocol/servers",
        "path": "src/sequentialthinking",
        "runtime": "node",
        "description": "Dynamic problem-solving through thought sequences",
        "category": "ai",
        "requires": []
    },
    "mcp-exa": {
        "repo": "exa-labs/exa-mcp-server",
        "path": ".",
        "runtime": "node",
        "description": "Exa neural search API",
        "category": "web",
        "requires": ["EXA_API_KEY"]
    },
    "mcp-linear": {
        "repo": "jerhadf/linear-mcp-server",
        "path": ".",
        "runtime": "node",
        "description": "Linear issue tracker integration",
        "category": "productivity",
        "requires": ["LINEAR_API_KEY"]
    },
    "mcp-notion": {
        "repo": "makenotion/notion-mcp-server",
        "path": ".",
        "runtime": "node",
        "description": "Notion workspace access",
        "category": "productivity",
        "requires": ["NOTION_API_KEY"]
    }
}

CATEGORIES = {
    "database": "Database access (PostgreSQL, SQLite, etc.)",
    "filesystem": "File system operations",
    "web": "Web browsing, search, APIs",
    "dev": "Development tools (Git, GitHub)",
    "productivity": "Productivity apps (Slack, Notion, etc.)",
    "ai": "AI integrations and extensions"
}


def get_installed_servers() -> dict:
    """Get list of installed MCP servers."""
    installed = {}
    if MCP_INSTALL_DIR.exists():
        for server_dir in MCP_INSTALL_DIR.iterdir():
            if server_dir.is_dir():
                meta_file = server_dir / "mcp-meta.json"
                if meta_file.exists():
                    with open(meta_file) as f:
                        installed[server_dir.name] = json.load(f)
                else:
                    installed[server_dir.name] = {"name": server_dir.name, "status": "unknown"}
    return installed


def search_servers(query: str) -> list:
    """Search for MCP servers matching query."""
    query_lower = query.lower()
    results = []
    for name, info in KNOWN_SERVERS.items():
        if (query_lower in name.lower() or 
            query_lower in info["description"].lower() or
            query_lower == info["category"]):
            results.append({"name": name, **info})
    return results


def browse_servers(category: Optional[str] = None) -> list:
    """Browse MCP servers, optionally filtered by category."""
    results = []
    for name, info in KNOWN_SERVERS.items():
        if category is None or info["category"] == category:
            results.append({"name": name, **info})
    return sorted(results, key=lambda x: x["category"])


def install_server(server_name: str, force: bool = False) -> bool:
    """Install an MCP server."""
    if server_name not in KNOWN_SERVERS:
        print(f"❌ Unknown server: {server_name}")
        print(f"   Use 'mcp-browser search' to find available servers")
        return False
    
    server = KNOWN_SERVERS[server_name]
    install_path = MCP_INSTALL_DIR / server_name
    
    if install_path.exists() and not force:
        print(f"⚠️  {server_name} already installed at {install_path}")
        print(f"   Use --force to reinstall")
        return False
    
    print(f"📦 Installing {server_name}...")
    print(f"   Repository: {server['repo']}")
    print(f"   Runtime: {server['runtime']}")
    
    # Create install directory
    MCP_INSTALL_DIR.mkdir(parents=True, exist_ok=True)
    
    # Clone repository
    repo_url = f"https://github.com/{server['repo']}.git"
    temp_dir = MCP_INSTALL_DIR / f"_temp_{server_name}"
    
    try:
        # Clone
        if server["path"] == ".":
            # Clone directly to install path
            subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, str(install_path)],
                check=True, capture_output=True
            )
        else:
            # Clone full repo then copy subdirectory
            subprocess.run(
                ["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", repo_url, str(temp_dir)],
                check=True, capture_output=True
            )
            subprocess.run(
                ["git", "-C", str(temp_dir), "sparse-checkout", "set", server["path"]],
                check=True, capture_output=True
            )
            # Move the specific path to install location
            src_path = temp_dir / server["path"]
            if src_path.exists():
                import shutil
                if install_path.exists():
                    shutil.rmtree(install_path)
                shutil.move(str(src_path), str(install_path))
            # Cleanup temp
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
        
        # Install dependencies based on runtime
        if server["runtime"] == "node":
            print("   Installing Node.js dependencies...")
            subprocess.run(
                ["npm", "install"],
                cwd=str(install_path),
                check=True, capture_output=True
            )
        elif server["runtime"] == "python":
            print("   Installing Python dependencies...")
            subprocess.run(
                ["pip", "install", "-r", "requirements.txt"],
                cwd=str(install_path),
                check=True, capture_output=True
            )
        
        # Save metadata
        meta = {
            "name": server_name,
            "repo": server["repo"],
            "runtime": server["runtime"],
            "description": server["description"],
            "category": server["category"],
            "requires": server["requires"],
            "installed_at": str(install_path),
            "version": "latest"
        }
        with open(install_path / "mcp-meta.json", "w") as f:
            json.dump(meta, f, indent=2)
        
        print(f"✅ Installed {server_name}")
        
        # Show requirements
        if server["requires"]:
            print(f"\n⚠️  Required environment variables:")
            for req in server["requires"]:
                print(f"   - {req}")
        
        # Show config hint
        print(f"\n📝 Add to OpenClaw config:")
        print(f"   mcp:")
        print(f"     servers:")
        print(f"       {server_name}:")
        print(f"         command: npx -y @modelcontextprotocol/{server_name}")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Installation failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def show_info(server_name: str):
    """Show detailed info about a server."""
    if server_name in KNOWN_SERVERS:
        server = KNOWN_SERVERS[server_name]
        installed = get_installed_servers()
        is_installed = server_name in installed
        
        print(f"\n{'='*50}")
        print(f"📦 {server_name}")
        print(f"{'='*50}")
        print(f"Description: {server['description']}")
        print(f"Category:    {server['category']}")
        print(f"Runtime:     {server['runtime']}")
        print(f"Repository:  https://github.com/{server['repo']}")
        print(f"Status:      {'✅ Installed' if is_installed else '⬜ Not installed'}")
        
        if server["requires"]:
            print(f"\nRequired environment variables:")
            for req in server["requires"]:
                env_set = os.environ.get(req) is not None
                status = "✅" if env_set else "❌"
                print(f"  {status} {req}")
        
        print()
    else:
        print(f"❌ Unknown server: {server_name}")


def list_installed():
    """List all installed MCP servers."""
    installed = get_installed_servers()
    
    if not installed:
        print("No MCP servers installed.")
        print("Use 'mcp-browser search <query>' to find servers.")
        return
    
    print(f"\n{'='*50}")
    print(f"Installed MCP Servers ({len(installed)})")
    print(f"{'='*50}")
    
    for name, info in sorted(installed.items()):
        desc = info.get("description", "")
        cat = info.get("category", "unknown")
        print(f"  📦 {name} [{cat}]")
        if desc:
            print(f"     {desc}")
    print()


def uninstall_server(server_name: str) -> bool:
    """Uninstall an MCP server."""
    install_path = MCP_INSTALL_DIR / server_name
    
    if not install_path.exists():
        print(f"❌ {server_name} is not installed")
        return False
    
    import shutil
    try:
        shutil.rmtree(install_path)
        print(f"✅ Uninstalled {server_name}")
        print(f"   Remember to remove from OpenClaw config")
        return True
    except Exception as e:
        print(f"❌ Error uninstalling: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Browse and install MCP servers for OpenClaw",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  mcp-browser search database
  mcp-browser browse --category productivity
  mcp-browser install mcp-postgres
  mcp-browser list
  mcp-browser info mcp-github
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Search
    search_p = subparsers.add_parser("search", help="Search for MCP servers")
    search_p.add_argument("query", help="Search query")
    
    # Browse
    browse_p = subparsers.add_parser("browse", help="Browse available servers")
    browse_p.add_argument("--category", "-c", choices=list(CATEGORIES.keys()),
                         help="Filter by category")
    
    # Install
    install_p = subparsers.add_parser("install", help="Install an MCP server")
    install_p.add_argument("server", help="Server name")
    install_p.add_argument("--force", "-f", action="store_true",
                          help="Force reinstall")
    
    # List
    subparsers.add_parser("list", help="List installed servers")
    
    # Info
    info_p = subparsers.add_parser("info", help="Show server details")
    info_p.add_argument("server", help="Server name")
    
    # Uninstall
    uninstall_p = subparsers.add_parser("uninstall", help="Uninstall a server")
    uninstall_p.add_argument("server", help="Server name")
    
    # Update
    update_p = subparsers.add_parser("update", help="Update a server")
    update_p.add_argument("server", help="Server name")
    
    # Categories
    subparsers.add_parser("categories", help="List available categories")
    
    args = parser.parse_args()
    
    if args.command == "search":
        results = search_servers(args.query)
        if results:
            print(f"\n🔍 Found {len(results)} servers matching '{args.query}':\n")
            for r in results:
                print(f"  📦 {r['name']} [{r['category']}]")
                print(f"     {r['description']}")
            print()
        else:
            print(f"No servers found matching '{args.query}'")
    
    elif args.command == "browse":
        results = browse_servers(args.category)
        cat_name = args.category or "all"
        print(f"\n📚 MCP Servers ({cat_name}):\n")
        current_cat = None
        for r in results:
            if r["category"] != current_cat:
                current_cat = r["category"]
                print(f"\n  [{current_cat.upper()}] - {CATEGORIES.get(current_cat, '')}")
            print(f"    📦 {r['name']}: {r['description']}")
        print()
    
    elif args.command == "install":
        install_server(args.server, args.force)
    
    elif args.command == "list":
        list_installed()
    
    elif args.command == "info":
        show_info(args.server)
    
    elif args.command == "uninstall":
        uninstall_server(args.server)
    
    elif args.command == "update":
        # Update = uninstall + install
        print(f"Updating {args.server}...")
        if uninstall_server(args.server):
            install_server(args.server)
    
    elif args.command == "categories":
        print("\n📚 MCP Server Categories:\n")
        for cat, desc in CATEGORIES.items():
            count = len([s for s in KNOWN_SERVERS.values() if s["category"] == cat])
            print(f"  {cat:15} - {desc} ({count} servers)")
        print()
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
