"""Юнит-экономика: перенос формул из Google Sheets"""
import io, json, re
from datetime import datetime, timezone
from pathlib import Path
from openpyxl import Workbook, load_workbook

STORE = Path("./data/economics.json")

# Воронеж → Санкт-Петербург и СЗО: [объём до, л; товар до 300 ₽; свыше 300 ₽]
LOGISTICS = [
    [0.2, 19, 72], [0.4, 20, 78], [0.6, 21, 83], [0.8, 22, 83], [1, 23, 83],
    [1.25, 25, 91], [1.5, 28, 100], [1.75, 30, 100], [2, 31, 100], [3, 36, 103],
    [4, 44, 128], [5, 53, 154], [6, 68, 154], [7, 88, 177], [8, 101, 180],
    [9, 115, 200], [10, 127, 200], [11, 144, 200], [12, 146, 200], [13, 156, 204],
    [14, 164, 209], [15, 175, 232], [17, 209, 249], [20, 226, 291], [25, 253, 321],
    [30, 294, 370], [35, 343, 424], [40, 390, 480], [45, 423, 533], [50, 483, 605],
    [60, 540, 663], [70, 614, 793], [80, 668, 932], [90, 752, 1026], [100, 831, 1202],
    [125, 958, 1345], [150, 1159, 1636], [175, 1260, 1914], [200, 1529, 2113], [400, 1905, 2887],
    [600, 3529, 4269], [800, 4273, 5454], [1000000, 5270, 6455],
]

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
    data = json.loads(STORE.read_text("utf-8")) if STORE.exists() else {"costs": {}, "tariffs": []}
    data["logistics"] = data.get("logistics") or LOGISTICS
    return data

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
    if data["logistics"] and volume > 0:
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

def template(rows):
    book = Workbook()
    sheet = book.active
    sheet.title = "Себестоимость"
    sheet.append(["№", "SKU", "Артикул", "Категория", "Наименование", "Себестоимость"])
    for number, row in enumerate(rows, 1):
        sheet.append([number, *row])
    for column, width in zip("ABCDEF", (7, 14, 16, 28, 70, 16)):
        sheet.column_dimensions[column].width = width
    for cell in sheet["E"]:
        cell.data_type = "s"  # название не должно стать формулой
    sheet.freeze_panes = "A2"
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()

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
