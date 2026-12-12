import httpx

from init import request


class Exchange:
    API = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/"
    # Same JSON layout, ECB reference rates; only asked when the API above fails.
    FALLBACK_API = "https://allratestoday.com/api/compat/currency-api/latest/v1/"

    def __init__(self):
        self.inited = False
        self.data = {}
        self.currencies = []

    async def refresh(self):
        try:
            req = await request.get(self.API + "currencies.json")
            data = req.json()
            self.currencies.clear()
            for key in list(enumerate(data)):
                self.currencies.append(key[1].upper())
            self.currencies.sort()
            self.inited = True
        except Exception:
            pass

    async def check_ex(self, text: str):
        tlist = text.split()
        if not 2 < len(tlist) < 5:
            return "help"
        elif len(tlist) == 3:
            num = 1.0
            FROM = tlist[1].upper().strip()
            TO = tlist[2].upper().strip()
        else:
            try:
                num = float(tlist[1])
                if len(str(int(num))) > 10:
                    return "ValueBig"
                if len(str(num)) > 15:
                    return "ValueSmall"
            except ValueError:
                return "ValueError"
            FROM = tlist[2].upper().strip()
            TO = tlist[3].upper().strip()
        if self.currencies.count(FROM) == 0:
            return "FromError"
        if self.currencies.count(TO) == 0:
            return "ToError"
        try:
            rate = await self.get_rate(FROM.lower(), TO.lower())
            return (
                f'<emoji id="5451882707875276247">🕯</emoji> {num} {FROM} = <b>{round(num * rate, 2)} {TO}</b>\n'
                f'<emoji id="5229064374403998351">🛍</emoji> Rate: <b>{round(1.0 * rate, 6)}</b>'
            )
        except Exception as e:
            print(e)
            return "请求 API 发送错误。"

    async def get_rate(self, from_: str, to: str) -> float:
        last_error = None
        for api in (self.API, self.FALLBACK_API):
            try:
                req = await request.get(api + f"currencies/{from_}.json")
                req.raise_for_status()
                return req.json()[from_][to]
            except (httpx.HTTPError, ValueError, KeyError) as e:
                last_error = e
        raise last_error


exchange_client = Exchange()
