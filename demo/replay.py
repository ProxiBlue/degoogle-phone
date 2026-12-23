"""Record a synthetic MCP session into a portable offline player."""
import asyncio
import json
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent


async def record():
    opts = StdioServerParameters(command=sys.executable, args=[str(HERE/'server.py')])
    results = []
    async with stdio_client(opts) as streams, ClientSession(*streams) as session:
        await session.initialize()
        for item, scenario in [('contacts','success'),('calendar','unavailable'),
                               ('calendar','corrupt'),('calendar','success'),('photos','success')]:
            result = await session.call_tool('rehearse_migration', dict(item=item,scenario=scenario))
            row = result.structuredContent
            assert row['source_intact'] and row['keep_source'] and not row['cutover_authorized']
            assert row['synthetic_only'] and row['fixture_verified'] == (scenario == 'success')
            results.append(row)
    template = (HERE/'player.html.in').read_text()
    (HERE/'watch.html').write_text(template.replace('/*DATA*/',json.dumps(results).replace('<',r'\u003c')))


if __name__ == '__main__':
    asyncio.run(record())
