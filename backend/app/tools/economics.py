"""Юнит-экономика: перенос формул из Google Sheets"""
import io, json, re
from datetime import datetime, timezone
from pathlib import Path
from openpyxl import load_workbook

STORE = Path("./data/economics.json")

def num(v):
    try:
        return float(re.sub(r"\s", "", str(v)).replace(",", ".").rstrip("%"))
    except ValueError:
        return 0.0

def text(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v or "").strip()

def load():
    return json.loads(STORE.read_text("utf-8")) if STORE.exists() else {"costs": {}, "tariffs": [], "logistics": []}

def import_workbook(content: bytes):
    book, data = load_workbook(io.BytesIO(content), data_only=True, read_only=True), load()
    def rows(name, start, width):
        for row in book[name].iter_rows(min_row=start, values_only=True):
            yield list(row) + [None] * (width - len(row))
    if "Себестоимость" in book.sheetnames:
        data["costs"] = {}
        for r in rows("Себестоимость", 2, 6):
            for key in (text(r[2]), text(r[1])):  # артикул и SKU
                if key and num(r[5]) > 0:
                    data["costs"][key] = num(r[5])
    if "Тарифы" in book.sheetnames:
        pct = lambda v: num(v) / 100 if num(v) >= 1 else num(v)
        data["tariffs"] = [
            {"main": text(r[0]).lower(), "cat": text(r[1]).lower(), "type": text(r[2]).lower(),
             "fbo": [pct(x) for x in r[3:6]], "fbs": [pct(x) for x in r[9:12]]}
            for r in rows("Тарифы", 3, 13) if any(r[:3])]
    if "Логистика" in book.sheetnames:
        result = []
        for r in rows("Логистика", 3, 5):
            found = re.findall(r"\d+[.,]?\d*", text(r[0]))
            if found and (num(r[3]) or num(r[4])):
                result.append([num(found[1] if len(found) > 1 else found[0]), num(r[3]), num(r[4])])
        data["logistics"] = sorted(result)
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
    return {k: len(v) for k, v in data.items()}

def find_tariff(tariffs, category, kind):
    c, t = category.lower().strip(), kind.lower().strip()
    for test in (lambda x: x["cat"] == c and x["type"] == t, lambda x: x["cat"] == c,
                 lambda x: c and x["cat"] and x["cat"] in c, lambda x: x["main"] == c):
        found = next((x for x in tariffs if test(x)), None)
        if found:
            return found

def calculate(data, price, category, kind, volume, cost, scheme, api_percent=None):
    tariff = find_tariff(data["tariffs"], category, kind)
    band = 0 if price < 100 else 1 if price <= 300 else 2
    rate = tariff[scheme][band] if tariff else (0.10 if scheme == "fbs" else 0.08)
    if api_percent:
        rate = api_percent / 100
    logistics = None
    if data["logistics"]:
        row = next((x for x in data["logistics"] if volume <= x[0]), data["logistics"][-1])
        logistics = row[1] if price <= 300 else row[2]
    known = logistics is not None
    logistics = logistics or 0
    commission, other = price * rate, price * 0.01 + (55 if scheme == "fbs" else 25)
    expenses, tax = round(commission + logistics + other), price * 0.07
    result = {"commission": round(commission), "logistics": round(logistics) if known else None, "other": round(other),
              "expenses": expenses, "tax": round(tax, 2), "profit": None, "margin": None,
              "estimated": not api_percent and not tariff, "percent": round(rate * 100, 1)}
    if cost and known and (api_percent or tariff) and price > 0:
        profit = price - expenses - cost - tax
        result.update(profit=round(profit, 2), margin=round(profit / price * 100, 2))
    return result

async def promotions(api):
    promo, now = {}, datetime.now(timezone.utc)
    def date(v):
        return datetime.fromisoformat(v.replace("Z", "+00:00")) if v else None
    actions = (await api._request("GET", "/v1/actions")).get("result", [])
    active = [a for a in actions if (not date(a.get("date_start")) or date(a["date_start"]) <= now)
              and (not date(a.get("date_end")) or date(a["date_end"]) >= now)]
    for action in active[:10]:
        last_id = ""
        while True:
            res = (await api._request("POST", "/v1/actions/products",
                   {"action_id": action["id"], "limit": 1000, "last_id": last_id})).get("result", {})
            items = res.get("products", [])
            for p in items:
                price = num(p.get("action_price") or p.get("price"))
                if price:
                    promo.setdefault(p.get("id") or p.get("product_id"), (action.get("title", "Акция"), round(price)))
            last_id = res.get("last_id")
            if not last_id or len(items) < 1000:
                break
    return promo
