from aiogram import Router, types
from aiogram.filters import Command, CommandObject
from aiogram.types import ChatPermissions
from config import OWNER_ID
from database import get_warns, set_warns, log_sanction
import datetime

router = Router()

def get_target_user(message: types.Message, command: CommandObject):
    if message.reply_to_message:
        return message.reply_to_message.from_user.id
    if command.args and command.args.isdigit():
        return int(command.args)
    return None

async def is_admin_or_owner(message: types.Message, user_id: int) -> bool:
    if user_id == OWNER_ID: return True
    member = await message.chat.get_member(user_id)
    return member.status in ["administrator", "creator"]

@router.message(Command("mute"))
async def mute_user(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    user_id = get_target_user(message, command)
    if not user_id or user_id == OWNER_ID: return

    duration_str = "2h"
    hours = 2
    if command.args and not command.args.isdigit():
        duration_str = command.args.split()[0]
    if "h" in duration_str: hours = int(duration_str.replace("h", ""))
    elif "d" in duration_str: hours = int(duration_str.replace("d", "")) * 24

    until = datetime.datetime.now() + datetime.timedelta(hours=hours)
    await message.chat.restrict(user_id=user_id, permissions=ChatPermissions(can_send_messages=False), until_date=until)
    await log_sanction(user_id, "mute")
    await message.answer(f"🔇 Foydalanuvchi {user_id} {duration_str} muddatga mutega olindi.")

@router.message(Command("unmute"))
async def unmute_user(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    user_id = get_target_user(message, command)
    if not user_id: return

    await message.chat.restrict(
        user_id=user_id,
        permissions=ChatPermissions(can_send_messages=True, can_send_audios=True, can_send_documents=True, can_send_photos=True, can_send_videos=True, can_send_polls=True, can_send_other_messages=True)
    )
    await message.answer(f"🔊 Foydalanuvchidan ({user_id}) mute olib tashlandi.")

@router.message(Command("ban"))
async def ban_user(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    user_id = get_target_user(message, command)
    if not user_id or user_id == OWNER_ID: return

    await message.chat.ban(user_id=user_id)
    await log_sanction(user_id, "ban")
    await message.answer(f"🚷 Foydalanuvchi {user_id} guruhdan ban qilindi.")

@router.message(Command("unban"))
async def unban_user(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    user_id = get_target_user(message, command)
    if not user_id: return

    await message.chat.unban(user_id=user_id)
    await message.answer(f"✅ Foydalanuvchi {user_id} bandan chiqarildi.")

@router.message(Command("warn"))
async def warn_user(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    user_id = get_target_user(message, command)
    if not user_id or user_id == OWNER_ID: return

    current = await get_warns(user_id) + 1
    await set_warns(user_id, current)
    await message.answer(f"⚠️ Foydalanuvchiga ({user_id}) ogohlantirish berildi: {current}/5")

@router.message(Command("unwarn"))
async def unwarn_user(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    user_id = get_target_user(message, command)
    if not user_id: return

    current = max(0, await get_warns(user_id) - 1)
    await set_warns(user_id, current)
    await message.answer(f"✅ Ogohlantirish kamaytirildi. Hozirgi: {current}")

@router.message(Command("warnings"))
async def show_warnings(message: types.Message, command: CommandObject):
    user_id = get_target_user(message, command) or message.from_user.id
    current = await get_warns(user_id)
    await message.answer(f"📊 Ogohlantirishlar soni: {current}")

@router.message(Command("clean"))
async def clean_messages(message: types.Message, command: CommandObject):
    if not await is_admin_or_owner(message, message.from_user.id): return
    count = 100
    if command.args and command.args.isdigit():
        count = min(int(command.args), 100)

    deleted = 0
    async for msg in message.chat.history(limit=count + 1):
        try:
            await msg.delete()
            deleted += 1
        except:
            pass
    await message.answer(f"🧹 {deleted - 1} ta xabar o'chirildi.", delete_after=5)

@router.message(Command("admins"))
async def list_admins(message: types.Message):
    admins = await message.chat.get_administrators()
    text = "ℹ️ **Guruh Adminlari:**\n\n"
    for admin in admins:
        status = "Ega" if admin.status == "creator" else "Admin"
        text += f"▪️ {admin.user.full_name} - @{admin.user.username or 'yoq'} [{status}]\n"
    await message.answer(text, parse_mode="Markdown")
