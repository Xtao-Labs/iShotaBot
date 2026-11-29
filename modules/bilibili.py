import re
from io import BytesIO

from bilibili_api import ResponseCodeException
from pyrogram import Client, ContinuePropagation, filters
from pyrogram.types import Message

from defs.bilibili import (
    b23_extract,
    binfo_image_create,
    check_and_refresh_credential,
    get_dynamic_screenshot_pc,
    video_info_get,
)
from defs.button import Button, gen_button
from defs.glover import bili_auth_chat, bili_auth_user
from init import bot
from models.services.parse_mode import parse_mode_filter
from scheduler import add_delete_message_job, scheduler


@bot.on_message(
    filters.incoming
    & filters.text
    & filters.regex(r"\b(?:av(\d)|BV(\w{10}))|b23\.tv")
    & ~(
        filters.command(["download", "bilibili_fav"])
        & (filters.user(bili_auth_user) | filters.chat(bili_auth_chat))
    )
    & parse_mode_filter
)
async def bili_resolve(_: Client, message: Message):
    """
    解析 bilibili 链接
    """
    if "b23.tv" in message.text:
        message.text = await b23_extract(message.text)
    p = re.compile(r"\b(?:av(\d)|BV(\w{10}))|b23\.tv")
    video_number = p.search(message.text)
    if video_number:
        video_number = video_number[0]
    try:
        video_info = await video_info_get(video_number) if video_number else None
    except ResponseCodeException as e:
        text = f"视频解析失败：[{e.code}] {e.msg}"
        reply = await message.reply(text)
        add_delete_message_job(reply)
        raise ContinuePropagation
    if video_info:
        image = await binfo_image_create(video_info)
        buttons = [Button(0, "Link", "https://b23.tv/" + video_info["bvid"])]
        if (message.from_user and message.from_user.id in bili_auth_user) or (
            message.chat and message.chat.id in bili_auth_chat
        ):
            buttons.append(Button(1, "Download", "download_" + video_info["bvid"]))
        await message.reply_photo(
            image,
            reply_markup=gen_button(buttons),
        )
    raise ContinuePropagation


@bot.on_message(
    filters.incoming
    & filters.text
    & filters.regex(r"t.bilibili.com/([0-9]*)")
    & parse_mode_filter
)
async def bili_dynamic(_: Client, message: Message):
    # sourcery skip: use-named-expression
    p = re.compile(r"t.bilibili.com/([0-9]*)")
    dynamic_number = p.search(message.text)
    if dynamic_number:
        dynamic_id = dynamic_number[1]
        image = await get_dynamic_screenshot_pc(dynamic_id)
        if image:
            # 将bytes结果转化为字节流
            photo = BytesIO(image)
            photo.name = "screenshot.png"
            await message.reply_photo(
                photo,
                reply_markup=gen_button(
                    [Button(0, "Link", f"https://t.bilibili.com/{dynamic_id}")]
                ),
            )
    raise ContinuePropagation


@scheduler.scheduled_job(
    "cron",
    hour="1,13",
    minute="0",
    name="bili_cookie_refresh",
    id="bili_cookie_refresh",
)
async def bili_cookie_refresh():
    await check_and_refresh_credential()
