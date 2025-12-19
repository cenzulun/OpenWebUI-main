"""
进度通知工具

用于向 WebSocket 客户端发送文件处理进度
"""
from typing import Dict, Set, Callable, Any, Optional
import asyncio
import json
from fastapi import WebSocket

class ProgressNotifier:
    """处理进度通知器"""

    def __init__(self):
        self._subscribers: Dict[str, Set[WebSocket]] = {}
        self._callbacks: Dict[str, Callable] = {}

    async def subscribe(self, file_id: str, websocket: WebSocket):
        """订阅文件处理进度"""
        await websocket.accept()
        if file_id not in self._subscribers:
            self._subscribers[file_id] = set()
        self._subscribers[file_id].add(websocket)

    def unsubscribe(self, file_id: str, websocket: WebSocket):
        """取消订阅"""
        if file_id in self._subscribers:
            self._subscribers[file_id].discard(websocket)

    async def notify(self, file_id: str, progress: dict):
        """发送进度通知"""
        if file_id not in self._subscribers:
            return

        message = json.dumps(progress)
        disconnected = set()

        for ws in self._subscribers[file_id]:
            try:
                await ws.send_text(message)
            except:
                disconnected.add(ws)

        # 清理断开的连接
        self._subscribers[file_id] -= disconnected

    def create_progress_callback(self, file_id: str) -> Callable:
        """创建进度回调函数"""
        async def callback(
            stage: str,
            percent: float,
            message: str = "",
            data: Optional[dict] = None
        ):
            await self.notify(file_id, {
                'stage': stage,
                'percent': percent,
                'message': message,
                'data': data or {},
                'timestamp': asyncio.get_event_loop().time()
            })

        return callback

# 全局实例
progress_notifier = ProgressNotifier()
