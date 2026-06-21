from aiogram import BaseMiddleware
from aiogram.types import Message
from config import OWNER_ID, GROUP_ID
from database import log_message, add_user, get_warns, set_warns, log_sanction
from filters.text_filters import check_spam_and_links, check_profanity
import datetime

class ActivityAndFilterMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Message, data: dict):
        if not isinstance(event, Message) or event.chat.id != GROUP_ID:
            return await handler(event, data)

        user_id = event.from_user.id
        await add_user(user_id, event.from_user.username, event.from_user.full_name)
        await log_message(user_id, event.chat.id)

        if user_id == OWNER_ID:
            return await handler(event, data)

        chat_member = await event.chat.get_member(user_id)
        if chat_member.status in ["administrator", "creator"]:
            return await handler(event, data)

        text = event.text or event.caption or ""
        if check_spam_and_links(text) or check_profanity(text):
            await event.delete()
            
            current_warns = await get_warns(user_id) + 1
            await set_warns(user_id, current_warns)

            if current_warns == 1:
                await event.answer(f"⚠️ {event.from_user.mention_html()} - 1-ogohlantirish! Reklama va so'kinish taqiqlangan.")
            elif current_warns == 2:
                await event.answer(f"⚠️ {event.from_user.mention_html()} - 2-ogohlantirish! Qoidabuzarlik davom etsa jazo beriladi.")
            elif current_warns == 3:
                until = datetime.datetime.now() + datetime.timedelta(hours=3)
                await event.chat.restrict(user_id=user_id, permissions=event.chat.permissions, until_date=until)
                await log_sanction(user_id, "mute")
                await event.answer(f"🔇 {event.from_user.mention_html()} 3 ta ogohlantirish sababli 3 soatga mutega olindi.")
            elif current_warns == 4:
                until = datetime.datetime.now() + datetime.timedelta(days=1)
                await event.chat.restrict(user_id=user_id, permissions=event.chat.permissions, until_date=until)
                await log_sanction(user_id, "mute")
                await event.answer(f"🔇 {event.from_user.mention_html()} qoidabuzarlik uchun 1 kunga mutega olindi.")
            elif current_warns >= 5:
                await event.chat.ban(user_id=user_id)
                await log_sanction(user_id, "ban")
                await event.answer(f"🚷 {event.from_user.mention_html()} guruhdan ban qilindi.")
            return

        return await handler(event, data)
