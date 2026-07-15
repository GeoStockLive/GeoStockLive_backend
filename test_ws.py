import asyncio
import websockets

async def test():
    try:
        async with websockets.connect('ws://localhost:8000/live-updates') as ws:
            print('SUCCESS: connected!')
            await ws.send('ping')
            response = await asyncio.wait_for(ws.recv(), timeout=5)
            print(f'Server response: {response}')
    except Exception as e:
        print(f'FAILED: {type(e).__name__}: {e}')

asyncio.run(test())
