from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
from pydantic import BaseModel, Field
from typing import Optional, Literal

from src import wroom

app = FastAPI()

rooms: dict[int, tuple[wroom.mp.Queue, wroom.mp.Queue]] = {}


@app.get("/room/{room_id}")
async def index(room_id: int):
    with open("./src/wroom.html", encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.get("/create_room/{room_id}")
async def create_room(room_id: int):
    if room_id in rooms:
        print(f"{room_id = } already in rooms")
        return
    _, in_q, out_q = wroom.spawn_room(room_id, None)
    rooms[room_id] = (in_q, out_q)
    print(f"created room {room_id}")


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(ws: WebSocket, room_id: int):
    in_q, out_q = rooms[room_id]

    await ws.accept()

    async def recv_loop():
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            if in_q is not None:
                in_q.put(msg)          # 输入直接转给子进程

    async def send_loop():
        while True:
            if out_q is None:
                await asyncio.sleep(0.1)
                continue
            # 关键：阻塞的 get 丢到线程池，不卡 event loop
            data = await asyncio.to_thread(out_q.get)
            await ws.send_bytes(data)      # 帧是 JPEG，用 bytes

    try:
        await asyncio.gather(recv_loop(), send_loop())
    except WebSocketDisconnect:
        print("客户端断开连接")
        in_q.put({"type": "quit"})
