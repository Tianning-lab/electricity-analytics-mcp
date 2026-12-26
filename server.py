"""Public MCP connector; data and computation remain on NWCA's hosted API."""
import asyncio
import json
import os
from pathlib import Path
import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, CallToolResult, TextContent

BASE = 'https://api.nwc-advisory.com/electricity'
HOST = 'us-and-european-electricity-analytics.p.rapidapi.com'
ROOT = Path(__file__).resolve().parent
TOOLS = [Tool.model_validate(t) for t in json.loads((ROOT / 'tools.json').read_text())]
ROUTES = json.loads((ROOT / 'routes.json').read_text())
server = Server('nwca-electricity-analytics', version='0.2.0')

@server.list_tools()
async def list_tools():
    return TOOLS

def result(value, error=False):
    return CallToolResult(content=[TextContent(type='text', text=json.dumps(value))], structuredContent=value, isError=error)

@server.call_tool(validate_input=True)
async def call_tool(name, arguments):
    route = ROUTES.get(name)
    if not route:
        return result({'error': 'Unknown electricity tool'}, True)
    method, path = route['method'], route['path']
    headers = {}
    url = BASE + path
    if method == 'POST':
        key = os.getenv('RAPIDAPI_KEY', '').strip()
        if not key:
            return result({'error': 'Set RAPIDAPI_KEY with your subscribed key. Successful analytics cost USD 0.01; metadata is free.'}, True)
        url = 'https://' + HOST + '/electricity' + path
        headers = {'X-RapidAPI-Key': key, 'X-RapidAPI-Host': HOST}
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=False) as client:
            response = await client.request(method, url, headers=headers, **({'json': arguments['request']} if method == 'POST' else {}))
        if response.status_code != 200:
            return result({'error': f'Provider HTTP {response.status_code}. Check inputs, subscription and quota. No automatic retry.'}, True)
        return result(response.json())
    except (httpx.HTTPError, ValueError):
        return result({'error': 'Provider unavailable or invalid response. No automatic retry.'}, True)

async def main():
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())

if __name__ == '__main__':
    asyncio.run(main())
