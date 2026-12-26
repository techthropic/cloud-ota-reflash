#!/usr/bin/env python3
"""
query_device_info.py — list the devices on your own vendor-cloud account and print
their identifiers (cid, uuid, mac, configModule, region). Reconnaissance step 0: you
need the cid/configModule to trigger an update later.

Reads YOUR OWN account via the vendor cloud. Prints whatever that account returns;
nothing is hardcoded. Credentials via environment, never committed:
    export VESYNC_USERNAME='you@example.com'
    export VESYNC_PASSWORD='...'
    export VESYNC_COUNTRY='US'     # optional (ISO alpha-2)

Requires: pip install pyvesync
"""
import asyncio, os, re, json
from pyvesync import VeSync
MACRE = re.compile(r'^[0-9a-fA-F]{2}([:-]?[0-9a-fA-F]{2}){5}$')
async def main():
    async with VeSync(os.environ['VESYNC_USERNAME'], os.environ['VESYNC_PASSWORD'],
                      country_code=os.environ.get('VESYNC_COUNTRY','US')) as m:
        await m.login(); await m.update()
        for d in m.devices:
            print('== device:', getattr(d,'device_name',None))
            for name in dir(d):
                if name.startswith('_'): continue
                try: v = getattr(d, name)
                except Exception: continue
                if callable(v): continue
                low = name.lower()
                if any(t in low for t in ('mac','uuid','cid','conf','conn','region','ssid')) or (isinstance(v,str) and MACRE.match(v)):
                    print(f'   {name} = {v!r}')
        # also the raw device-list response
        try:
            resp, status = await m.async_call_api('/cloud/v2/deviceManaged/devices','post',
                json_object={'method':'devices','pageNo':1,'pageSize':100})
            txt = json.dumps(resp)
            found = sorted(set(re.findall(r'[0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5}', txt)))
            print('   MACs in raw JSON:', found)
            for m2 in re.findall(r'"mac[A-Za-z]*"\s*:\s*"[^"]*"', txt):
                print('   ', m2)
        except Exception as e:
            print('   (raw list failed:', e, ')')
asyncio.run(main())
