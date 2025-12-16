import os
import io
import redis
import time
from dotenv import load_dotenv
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from telegram import Bot, InputFile
from qrcode import make as make_qr
from PIL import Image

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN не найден.")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = 6379

MAX_RETRIES = 5
RETRY_DELAY = 3

for attempt in range(MAX_RETRIES):
    try:
        R = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        R.ping()
        break 
    except redis.exceptions.ConnectionError as e:
        if attempt < MAX_RETRIES - 1:
            time.sleep(RETRY_DELAY)
        else:
            raise RuntimeError(f"Не удалось подключиться к Redis после {MAX_RETRIES} попыток.") from e

class BackendMessage(BaseModel):
    username: str
    text: str
    qr_message: Optional[str] = None

app = FastAPI(title="Telegram Bot Backend API")
TELEGRAM_BOT = Bot(token=TOKEN)

def render_qr_code(data: str) -> io.BytesIO:
    img: Image = make_qr(data)
    byte_arr = io.BytesIO()
    img.save(byte_arr, format='PNG')
    byte_arr.seek(0)
    return byte_arr

@app.get("/")
async def health_check():
    return {"status": "ok", "message": "API server is running"}

@app.post("/api/send_message/")
async def send_message_to_user(data: BackendMessage):
    username = data.username
    
    chat_id_str = R.get(f"user:{username.lower()}")
    
    if not chat_id_str:
        raise HTTPException(
            status_code=404, 
            detail=f"Пользователь '{username}' не найден или не привязан."
        )
    
    chat_id = int(chat_id_str)
    
    try:
        if data.qr_message:
            qr_data_stream = render_qr_code(data.qr_message)
            
            await TELEGRAM_BOT.send_photo(
                chat_id=chat_id,
                photo=InputFile(qr_data_stream, filename="qrcode.png"),
                caption=data.text
            )
            
            return {"status": "success", "telegram_id": chat_id, "qr_sent": True}
        
        else:
            await TELEGRAM_BOT.send_message(chat_id=chat_id, text=data.text)
            return {"status": "success", "telegram_id": chat_id, "qr_sent": False}
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Ошибка при взаимодействии с Telegram API: {e}"
        )