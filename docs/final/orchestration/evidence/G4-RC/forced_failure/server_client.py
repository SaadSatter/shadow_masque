import asyncio, json, sys, websockets
import random
async def main(port):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}/ws")
    await ws.send(json.dumps({"type": "join", "create": True, "mode": "ai"}))
    hello = json.loads(await ws.recv()); print("hello", {k: hello.get(k) for k in ("type", "seat", "rival")}, flush=True)
    last = False; n = 0
    async def mover():
        while True:
            await ws.send(json.dumps({'type':'keys','keys':[random.choice(['KeyD','KeyA','KeyW','KeyF'])]}))
            await asyncio.sleep(0.4)
    asyncio.get_event_loop().create_task(mover())
    while True:
        m = json.loads(await asyncio.wait_for(ws.recv(), 120))
        if m.get("type") == "state":
            n += 1
            o = m.get("outcome", {})
            if o.get("status") == "terminal":
                print("client saw terminal outcome", o, "after", n, "state msgs; 'fallback' in any state msg so far:", last, flush=True); return
            if "fallback" in json.dumps(m): last = True
asyncio.run(main(int(sys.argv[1])))
