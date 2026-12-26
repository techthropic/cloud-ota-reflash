import asyncio, os, json
from dataclasses import MISSING, fields
from pyvesync import VeSync
from pyvesync.models.vesync_models import RequestFirmwareModel
from pyvesync.utils.helpers import Helpers
def red(o):
    S={'token','authkey','tk','accountid','traceid','cid','uuid'}
    if isinstance(o,dict): return {k:('<red>' if k.lower() in S else red(v)) for k,v in o.items()}
    if isinstance(o,list): return [red(x) for x in o]
    return o
async def main():
    async with VeSync(os.environ['VESYNC_USERNAME'],os.environ['VESYNC_PASSWORD'],
                      country_code=os.environ.get('VESYNC_COUNTRY','US')) as m:
        await m.login(); await m.update()
        devs=list(m.devices)
        print(f'dispositivos: {len(devs)}')
        for d in devs:
            print(f"  - {getattr(d,'device_name',None)} | conn:{getattr(d,'connection_status',None)}"
                  f" | mac:{getattr(d,'mac_id',None)} | cfg:{getattr(d,'config_module',None)}")
        if not devs: return
        d=devs[0]
        bf=tuple(f.name for f in fields(RequestFirmwareModel) if f.default_factory is MISSING and f.default is MISSING)
        body=Helpers.get_manager_attributes(m, bf)
        model=RequestFirmwareModel(**body, cidList=[d.cid]).to_dict()
        resp,status=await m.async_call_api('/cloud/v2/deviceManaged/getFirmwareUpdateInfoList','post',json_object=model)
        print('--- getFirmwareUpdateInfoList ---')
        print(json.dumps(red(resp), indent=2, ensure_ascii=False)[:3000])
asyncio.run(main())
