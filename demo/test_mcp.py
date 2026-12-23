import asyncio
import os
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    env = {k:v for k,v in os.environ.items() if k in {
        'DEMO_SERIAL','DEMO_MODEL','NEXTCLOUD_URL','NEXTCLOUD_CA','IMMICH_URL','IMMICH_CA','PATH'}}
    opts = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name('server.py'))], env=env)
    async with stdio_client(opts) as streams, ClientSession(*streams) as session:
        await session.initialize()
        names = {t.name for t in (await session.list_tools()).tools}
        assert names == {'rehearse_migration','check_destination','phone_sync_report','estimate_immich'}
        async def call(name, **kwargs):
            result = await session.call_tool(name,kwargs)
            assert not result.isError
            data = result.structuredContent
            assert data['keep_source'] and not data['cutover_authorized']
            return data
        for item in ('contacts','calendar','photos'):
            for scenario in ('success','unavailable','corrupt'):
                data = await call('rehearse_migration',item=item,scenario=scenario)
                assert data['source_intact'] and data['fixture_verified'] == (scenario=='success')
        print('Nine fixture cases passed')
        budget = await call('estimate_immich', original_gib=100, growth_gib_month=10, outbound_gib_month=5000)
        assert budget['now']['monthly_usd'] == 68 and budget['now']['extra_exit_traffic_usd'] == 1
        assert budget['after_12_months']['monthly_usd'] == 86.38
        print('Cost projections verified')
        for service in ('nextcloud','immich'):
            print(await call('check_destination',service=service))
        print(await call('phone_sync_report'))


if __name__ == '__main__':
    asyncio.run(main())
