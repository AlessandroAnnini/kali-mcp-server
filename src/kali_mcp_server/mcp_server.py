#!/usr/bin/env python3
"""Kali Linux MCP Server.

This server provides access to Kali Linux security tools through the Model Context
Protocol (MCP). It uses Docker containerization for secure, isolated tool execution.

The server follows composition over inheritance, with modular tool implementations
that can be easily extended or modified.
"""

import asyncio
import os
import sys
from pathlib import Path
from typing import Any

# Add src directory to path if running as script
if __name__ == "__main__":
    src_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(src_dir))

from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import tool functions using composition
from kali_mcp_server.tools import (
    run_nmap,
    run_nikto,
    run_dirb,
    sqlmap_scan,
    zap_scan,
    testssl_scan,
    nuclei_scan,
    retirejs_scan,
    security_headers_check,
    vpn_connect,
    vpn_disconnect,
    vpn_status,
    jwt_decode,
    jwt_security_test,
)

# Load environment variables from .env file
load_dotenv()

# Create MCP server instance
app = Server("kali-mcp-server")


# Tool Definitions
# Each tool is defined with its schema and mapped to its implementation function

TOOL_DEFINITIONS = [
    Tool(
        name="nmap_scan",
        description="Perform network scanning with Nmap to discover hosts, ports, and services",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Target IP/hostname/network (e.g., '192.168.1.1', '192.168.1.0/24')",
                },
                "scan_type": {
                    "type": "string",
                    "description": "Scan type: quick, full, or stealth",
                    "enum": ["quick", "full", "stealth"],
                },
                "ports": {
                    "type": "string",
                    "description": "Port range (optional, e.g. '80,443' or '1-1000')",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="nikto_scan",
        description="Scan web servers for vulnerabilities and misconfigurations with Nikto",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Target URL (e.g., 'http://example.com')",
                },
                "options": {
                    "type": "string",
                    "description": "Additional Nikto command-line options",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="dirb_scan",
        description="Brute-force discover hidden directories and files on web servers with DIRB",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Target URL"},
                "wordlist": {
                    "type": "string",
                    "description": "Wordlist path (default: /usr/share/dirb/wordlists/common.txt)",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="sqlmap_scan",
        description="Test for SQL injection vulnerabilities with SQLMap",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Target URL to test"},
                "level": {
                    "type": "integer",
                    "description": "Test level 1-5 (thoroughness, default: 1)",
                },
                "risk": {
                    "type": "integer",
                    "description": "Risk level 1-3 (invasiveness, default: 1)",
                },
                "data": {
                    "type": "string",
                    "description": "POST data (e.g., 'username=admin&password=pass')",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="zap_scan",
        description="Comprehensive web application security scanner using OWASP ZAP",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Target URL to scan"},
                "scan_type": {
                    "type": "string",
                    "enum": ["baseline", "full", "api"],
                    "description": "Scan type: baseline (quick), full (thorough), or api",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="testssl_scan",
        description="Test SSL/TLS configuration and vulnerabilities with testssl.sh",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Target hostname:port or URL",
                },
                "checks": {
                    "type": "string",
                    "description": "Specific checks to run (e.g., 'heartbleed', 'ccs')",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="nuclei_scan",
        description="Fast vulnerability scanner using community templates with Nuclei",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Target URL to scan"},
                "templates": {
                    "type": "string",
                    "description": "Template tags (e.g., 'cves,misconfigurations')",
                },
                "severity": {
                    "type": "string",
                    "description": "Severity filter (critical,high,medium,low,info)",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="retirejs_scan",
        description="Scan for vulnerable JavaScript libraries with retire.js",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Target URL to scan (must start with http/https)",
                },
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="security_headers_check",
        description="Check HTTP security headers configuration for best practices",
        inputSchema={
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Target URL to check"},
            },
            "required": ["target"],
        },
    ),
    Tool(
        name="vpn_connect",
        description="Connect to Mullvad VPN for anonymous security testing",
        inputSchema={
            "type": "object",
            "properties": {
                "server": {
                    "type": "string",
                    "description": "Server location (e.g., 'se', 'nl ams') - defaults from .env",
                },
                "protocol": {
                    "type": "string",
                    "enum": ["wireguard", "openvpn"],
                    "description": "VPN protocol (default: wireguard)",
                },
            },
        },
    ),
    Tool(
        name="vpn_disconnect",
        description="Disconnect from Mullvad VPN",
        inputSchema={"type": "object", "properties": {}},
    ),
    Tool(
        name="vpn_status",
        description="Check current VPN connection status and server information",
        inputSchema={
            "type": "object",
            "properties": {
                "verbose": {
                    "type": "boolean",
                    "description": "Show detailed status information (default: false)",
                }
            },
        },
    ),
    Tool(
        name="jwt_decode",
        description="Decode and analyze JWT tokens, optionally verifying signatures",
        inputSchema={
            "type": "object",
            "properties": {
                "token": {"type": "string", "description": "JWT token to decode"},
                "verify": {
                    "type": "boolean",
                    "description": "Attempt signature verification",
                },
                "secret": {
                    "type": "string",
                    "description": "Secret key for signature verification (optional)",
                },
            },
            "required": ["token"],
        },
    ),
    Tool(
        name="jwt_security_test",
        description="Test JWT token for security vulnerabilities (none algorithm, weak secrets)",
        inputSchema={
            "type": "object",
            "properties": {
                "token": {"type": "string", "description": "JWT token to test"},
                "endpoint": {
                    "type": "string",
                    "description": "API endpoint to test against (optional)",
                },
            },
            "required": ["token"],
        },
    ),
]

# Tool routing map - maps tool names to their implementation functions
TOOL_HANDLERS = {
    "nmap_scan": run_nmap,
    "nikto_scan": run_nikto,
    "dirb_scan": run_dirb,
    "sqlmap_scan": sqlmap_scan,
    "zap_scan": zap_scan,
    "testssl_scan": testssl_scan,
    "nuclei_scan": nuclei_scan,
    "retirejs_scan": retirejs_scan,
    "security_headers_check": security_headers_check,
    "vpn_connect": vpn_connect,
    "vpn_disconnect": vpn_disconnect,
    "vpn_status": vpn_status,
    "jwt_decode": jwt_decode,
    "jwt_security_test": jwt_security_test,
}


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available Kali security tools.

    Returns:
        List of Tool objects with their schemas and descriptions.
    """
    return TOOL_DEFINITIONS


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Execute a security tool and return formatted results.

    This function routes tool requests to their implementations, handles errors,
    and formats the output for the MCP client.

    Args:
        name: Name of the tool to execute (must be in TOOL_HANDLERS)
        arguments: Dictionary of arguments specific to the tool

    Returns:
        List containing a single TextContent object with the formatted results

    Raises:
        Does not raise - all exceptions are caught and returned as formatted errors
    """
    print(f"⚡ Executing tool: {name}", file=sys.stderr)
    sys.stderr.flush()

    try:
        # Route to appropriate tool handler
        if name not in TOOL_HANDLERS:
            result = {"error": f"Unknown tool: {name}"}
        else:
            handler = TOOL_HANDLERS[name]
            result = await handler(arguments)

        # Format result as text content
        text = format_tool_result(result)
        return [TextContent(type="text", text=text)]

    except Exception as e:
        import traceback

        error_text = f"❌ Tool execution failed: {str(e)}\n\n{traceback.format_exc()}"
        return [TextContent(type="text", text=error_text)]


def format_tool_result(result: Any) -> str:
    """Format tool execution results into human-readable text.

    Args:
        result: Tool execution result (usually a dictionary)

    Returns:
        Formatted string for display to the user
    """
    if isinstance(result, dict):
        if "error" in result:
            return f"❌ Error: {result['error']}"
        elif "stdout" in result:
            text = result.get("stdout", "")
            if result.get("stderr"):
                text += f"\n\nStderr:\n{result['stderr']}"
            return text
        else:
            return str(result)
    else:
        return str(result)


def print_startup_banner():
    """Print server startup information to stderr for user visibility."""
    print("🚀 Kali Linux MCP Server Starting...", file=sys.stderr)
    print("=" * 80, file=sys.stderr)
    print("📦 Modular architecture - DRY & KISS principles", file=sys.stderr)
    print("🔧 Available tool categories:", file=sys.stderr)
    print("   • Network: nmap, nikto, dirb", file=sys.stderr)
    print(
        "   • Web App: sqlmap, OWASP ZAP, nuclei, testssl.sh, retire.js",
        file=sys.stderr,
    )
    print("   • VPN: Mullvad (connect, disconnect, status)", file=sys.stderr)
    print("   • JWT: decode, security test", file=sys.stderr)
    print("=" * 80, file=sys.stderr)

    # Check and display Mullvad VPN configuration
    mullvad_account = os.getenv("MULLVAD_ACCOUNT_NUMBER")
    if mullvad_account:
        masked = mullvad_account[:4] + "*" * 8 + mullvad_account[-4:]
        server = os.getenv("MULLVAD_DEFAULT_SERVER", "se")
        print(f"🔐 Mullvad VPN: {masked} (server: {server})", file=sys.stderr)
    else:
        print("⚠️  No MULLVAD_ACCOUNT_NUMBER in .env file", file=sys.stderr)

    print("=" * 80, file=sys.stderr)
    print("📡 Server ready for MCP connections...", file=sys.stderr)
    sys.stderr.flush()


async def main():
    """Run the MCP server.

    Initializes the server, prints startup information, and enters the main
    event loop to handle MCP client connections.
    """
    # Print startup information
    print_startup_banner()

    # Run the server using stdio transport
    async with stdio_server() as (read_stream, write_stream):
        init_options = app.create_initialization_options()
        await app.run(read_stream, write_stream, init_options)


if __name__ == "__main__":
    asyncio.run(main())
