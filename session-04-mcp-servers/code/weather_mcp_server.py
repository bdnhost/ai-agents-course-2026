"""
Session 4 — MCP Server: Weather Tool as MCP
Agent Factory Course | BDNHOST Academy

This wraps the weather_tool from Session 3 as an MCP Server
that Claude Desktop / Claude Code can call directly.

Run: python weather_mcp_server.py
Then add to claude_desktop_config.json or .mcp.json
"""

import json
import sys
from typing import Any

# Simple MCP server using stdio transport (no dependencies needed)
# For production, use: pip install mcp[server]


def handle_request(request: dict) -> dict:
    """Handle a JSON-RPC 2.0 request."""
    method = request.get("method", "")
    req_id = request.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "weather-server", "version": "1.0.0"},
            },
        }

    if method == "notifications/initialized":
        return None  # No response needed

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "get_weather",
                        "description": "Get current weather for any city. Returns temperature, humidity, wind speed, and Hebrew description.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "city": {
                                    "type": "string",
                                    "description": "City name (e.g., 'Tel Aviv', 'Jerusalem', 'תל אביב')",
                                },
                                "units": {
                                    "type": "string",
                                    "enum": ["metric", "imperial"],
                                    "default": "metric",
                                    "description": "Temperature units",
                                },
                            },
                            "required": ["city"],
                        },
                    }
                ]
            },
        }

    if method == "tools/call":
        tool_name = request.get("params", {}).get("name", "")
        args = request.get("params", {}).get("arguments", {})

        if tool_name == "get_weather":
            # Import the tool from session 3
            sys.path.insert(0, "../session-03-wat-architecture/code")
            try:
                from weather_tool import get_weather
                result = get_weather(args.get("city", ""), args.get("units", "metric"))
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}
                        ]
                    },
                }
            except Exception as e:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error: {str(e)}"}],
                        "isError": True,
                    },
                }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main():
    """Run MCP server on stdio."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_request(request)
            if response:
                print(json.dumps(response), flush=True)
        except json.JSONDecodeError:
            pass


if __name__ == "__main__":
    main()
