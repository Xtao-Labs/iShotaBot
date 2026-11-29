from pyrogram import Client, ContinuePropagation, filters
from pyrogram.enums import ChatMemberStatus
from pyrogram.types import Message

from init import bot
from models.services.parse_mode import ParseModeAction

USAGE = "Usage: /parse_mode [true|false]"


@bot.on_message(filters.incoming & filters.group & filters.command(["parse_mode"]))
async def switch_parse_mode(client: Client, message: Message):
    # Check user
    if not message.from_user:
        return
    data = await client.get_chat_member(message.chat.id, message.from_user.id)
    if data.status not in [ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.OWNER]:
        await message.reply("You are not an admin of this chat.")
        raise ContinuePropagation
    if len(message.command) < 2:
        await message.reply(USAGE)
        raise ContinuePropagation
    chat_id = message.chat.id
    log_chat_id = message.command[1]
    msg = USAGE
    if log_chat_id == "true":
        await ParseModeAction.enable_by_chat_id(chat_id)
        msg = "成功开启链接解析"
    elif log_chat_id == "false":
        await ParseModeAction.disable_by_chat_id(chat_id)
        msg = "成功关闭链接解析"
    await message.reply(msg)
    raise ContinuePropagation
