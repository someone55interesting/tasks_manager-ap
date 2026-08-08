# ФАЙЛ: app/presentation/api/websocket.py
from fastapi import APIRouter, WebSocket, Depends
from app.infrastructure.websocket.manager import manager
from app.presentation.dependencies import get_ws_current_user
from app.domain.entities import UserEntity

router = APIRouter(prefix="/ws", tags=["Websocket"])

@router.websocket("/")
async def websocket_endpoint(websocket: WebSocket, current_user: UserEntity | None = Depends(get_ws_current_user)):
    # Защита WebSockets. Без правильного токена в параметрах (?token=...) мы отвергаем соединение.
    if current_user is None:
        await websocket.close(code=1008, reason="Invalid credentials")
        return
        
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Добавили небольшую отладочную информацию
            await websocket.send_text(f"[{current_user.username}]: {data}")
    except Exception:
        manager.disconnect(websocket)
