import time
from enum import Enum
from typing import TYPE_CHECKING, cast

from pyrogram.filters import create
from sqlalchemy import select
from sqlmodel.ext.asyncio.session import AsyncSession

from init import sqlite
from models.models.parse_mode import ParseMode

if TYPE_CHECKING:
    from pyrogram.types import Message


class ParseModeEnum(Enum):
    ENABLE = 0
    DISABLE = 1


class ParseModeAction:
    @staticmethod
    async def get_by_chat_id(chat_id: int) -> ParseMode | None:
        if not chat_id:
            return None
        async with sqlite.session() as session:
            session = cast(AsyncSession, session)
            statement = select(ParseMode).where(ParseMode.chat_id == chat_id)
            results = await session.exec(statement)
            return post[0] if (post := results.first()) else None

    @staticmethod
    async def get_need_send_by_chat_id(chat_id: int) -> bool:
        m = await ParseModeAction.get_by_chat_id(chat_id)
        if not m:
            return True
        return m.status_id != ParseModeEnum.DISABLE.value

    @staticmethod
    async def disable_by_chat_id(chat_id: int) -> bool:
        m = await ParseModeAction.get_by_chat_id(chat_id)
        if not m:
            await ParseModeAction.add_parse_mode(chat_id, ParseModeEnum.DISABLE.value)
            return True
        m.status_id = ParseModeEnum.DISABLE.value
        await ParseModeAction.update_parse_mode(m)
        return True

    @staticmethod
    async def enable_by_chat_id(chat_id: int) -> bool:
        m = await ParseModeAction.get_by_chat_id(chat_id)
        if not m:
            return True
        m.status_id = ParseModeEnum.ENABLE.value
        await ParseModeAction.update_parse_mode(m)
        return True

    @staticmethod
    async def add_parse_mode(chat_id: int, status_id: int):
        parse_mode = ParseMode(
            chat_id=chat_id, status_id=status_id, timestamp=int(time.time())
        )
        async with sqlite.session() as session:
            session = cast(AsyncSession, session)
            session.add(parse_mode)
            await session.commit()
            return parse_mode

    @staticmethod
    async def update_parse_mode(parse_mode: ParseMode):
        async with sqlite.session() as session:
            session = cast(AsyncSession, session)
            session.add(parse_mode)
            await session.commit()
            await session.refresh(parse_mode)
            return parse_mode

    @staticmethod
    async def delete_parse_mode(parse_mode: ParseMode):
        async with sqlite.session() as session:
            session = cast(AsyncSession, session)
            await session.delete(parse_mode)
            await session.commit()


async def _parse_mode_filter(_, __, message: "Message"):
    chat = message.chat
    if not chat:
        return False
    cid = chat.id
    if cid > 0:
        return True
    return await ParseModeAction.get_need_send_by_chat_id(cid)


parse_mode_filter = create(_parse_mode_filter)
