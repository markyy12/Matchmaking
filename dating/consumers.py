import json
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if not self.user.is_authenticated:
            await self.close()
            return

        self.match_id = int(self.scope["url_route"]["kwargs"]["match_id"])
        allowed = await self._user_in_match(self.match_id)
        if not allowed:
            await self.close()
            return

        self.group_name = f"chat_{self.match_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        body = (data.get("body") or "").strip()
        if not body or len(body) > 1000:
            return

        msg = await self._save_message(self.match_id, self.user.id, body)

        await self.channel_layer.group_send(
            self.group_name,
            {
                "type": "chat_message",
                "id": msg["id"],
                "sender_id": self.user.id,
                "sender": self.user.username,
                "body": body,
                "created_at": msg["created_at"],
            },
        )

    async def chat_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "id": event["id"],
                    "sender_id": event["sender_id"],
                    "sender": event["sender"],
                    "body": event["body"],
                    "created_at": event["created_at"],
                }
            )
        )

    @database_sync_to_async
    def _user_in_match(self, match_id):
        from .models import Match

        m = Match.objects.filter(id=match_id).first()
        return bool(m and m.has_user(self.user))

    @database_sync_to_async
    def _save_message(self, match_id, user_id, body):
        from .models import Match, Message

        match = Match.objects.get(id=match_id)
        m = Message.objects.create(match=match, sender_id=user_id, body=body)
        return {"id": m.id, "created_at": m.created_at.isoformat()}
