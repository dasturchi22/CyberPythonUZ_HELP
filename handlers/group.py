from aiogram import Router, F, Bot
from aiogram.types import Message, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from utils.welcome_card import generate_cyber_card
import os

router = Router()

async def get_stats(bot: Bot, chat_id: int):
    try:
        g = await bot.get_chat_member_count(chat_id)
    except:
        g = "N/A"
    return {"group_count": g}

@router.message(F.new_chat_members)
async def welcome(message: Message, bot: Bot):
    for member in message.new_chat_members:
        stats = await get_stats(bot, message.chat.id)
        
        # Profil rasmini avtomatik yuklash
        avatar_path = f"avatar_{member.id}.jpg"
        photos = await bot.get_user_profile_photos(member.id, limit=1)
        if photos.total_count > 0:
            await bot.download(photos.photos[0][-1], destination=avatar_path)
        else:
            avatar_path = None
            
        # Ixcham va tiniq rasmni yaratish
        path = generate_cyber_card(member.full_name, member.id, member.username, stats, avatar_path)
        
        # Tugmalar
        btn = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📢 Rasmiy Kanalimiz", url="https://t.me/CyberPythonUZ")],
            [InlineKeyboardButton(text="👨‍💻 Loyiha Muallifi", url="https://t.me/Dasturchi_bro_uz")]
        ])
        
        # Profil havola (Atmetka) orqali tanishtirish
        user_mention = f"<a href='tg://user?id={member.id}'>{member.full_name}</a>"
        
        text = (
            f"🚀 <b>TIZIMGA YANGI KODER INTEGRATSIYA QILINDI!</b>\n\n"
            f"⚡️ Kiber-makonimizga xush kelibsiz, {user_mention} !\n"
            f"🆔 Sizning tizimdagi identifikatoringiz: <code>{member.id}</code>\n"
            f"🛡 <b>Xavfsizlik tekshiruvi:</b> <code>SHA-256 VERIFIED ✅</code>\n\n"
            f"✨ Siz hozirda O'zbekistonning eng iqtidorli dasturchilari, kuchli backend mutaxassislari va kiberxavfsizlik ixlosmandlari jamlangan <b>CyberPythonUZ HELP</b> guruhiga muvaffaqiyatli qo'shildingiz.\n\n"
            f"📜 <b>Guruh qoidalari va ichki kodeksi:</b>\n"
            f"1️⃣ <b>Suhbat yo'nalishi:</b> Faqat IT, dasturlash, texnologiya va tajriba almashish.\n"
            f"2️⃣ <b>O'zaro hurmat:</b> Haqorat, kamsitish yoki o'rinsiz hazillar mutlaqo taqiqlanadi.\n"
            f"3️⃣ <b>Xavfsizlik:</b> Guruhga reklama, spam, havola (link) yoki virusli kontent tashlaganlar tizimdan avtomatik <b>BAN</b> qilinadi.\n"
            f"4️⃣ <b>Yordam so'rash:</b> Savol berishdan oldin muammoni to'liq tushuntiring va kod skrinshotini taqdim eting.\n\n"
            f"📊 <i>Bizning hamjamiyatimiz kundan-kunga kengaymoqda. Bilim oling, ulashing va yangi cho'qqilarni zabt eting!</i>\n\n"
            f"🤖 <b>Tizim yaratuvchisi:</b> @Dasturchi_bro_uz"
        )
        
        try:
            await message.answer_photo(
                photo=FSInputFile(path), 
                caption=text, 
                reply_markup=btn, 
                parse_mode="HTML"
            )
        except Exception as e:
            print("Xatolik yuz berdi:", e)
        finally:
            if os.path.exists(path): os.remove(path)
            if avatar_path and os.path.exists(avatar_path): os.remove(avatar_path)
