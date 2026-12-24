"""
OZON AI Team — API Routes: Products
Управление товарами и юнит-экономикой
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import pandas as pd
import io

from app.tools.ozon_api import ozon_api
from app.tools import economics
from fastapi.responses import Response
from app.core.logger import get_logger

logger = get_logger("api.products")

router = APIRouter()


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        return economics.import_workbook(await file.read())
    except Exception as e:
        raise HTTPException(400, f"Не удалось прочитать Excel: {e}")


async def pages(fetch, key):
    items, mark = [], ""
    while True:
        page = await fetch(mark)
        items += page.get("items", page.get("result", []))
        mark = page.get(key, "")
        if not mark or len(page.get("items", page.get("result", []))) < 1000:
            return items


@router.get("/template")
async def download_template():
    costs = economics.load()["costs"]
    items = await pages(lambda m: ozon_api.get_product_list(limit=1000, last_id=m), "last_id")
    ids = [i["product_id"] for i in items]
    categories = {}
    def walk(nodes):
        for n in nodes:
            if n.get("category_name"):
                categories[n.get("description_category_id")] = n["category_name"]
            walk(n.get("children", []))
    walk((await ozon_api.get_category_tree()).get("result", []))
    rows = []
    for i in range(0, len(ids), 100):
        for p in (await ozon_api.get_product_info_list(product_ids=ids[i:i + 100])).get("items", []):
            offer = p.get("offer_id", "")
            rows.append([p.get("sku"), offer, categories.get(p.get("description_category_id"), ""),
                         p.get("name", ""), costs.get(str(p.get("sku"))) or costs.get(offer)])
    return Response(economics.template(rows),
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": 'attachment; filename="sebestoimost.xlsx"'})


@router.get("/")
async def get_products():
    try:
        data, warnings = economics.load(), []
        items = await pages(lambda m: ozon_api.get_product_list(limit=1000, last_id=m), "last_id")
        ids = [i["product_id"] for i in items]
        info, volumes = [], {}
        for i in range(0, len(ids), 100):
            batch = ids[i:i + 100]
            info += (await ozon_api.get_product_info_list(product_ids=batch)).get("items", [])
            attrs = await ozon_api._request("POST", "/v4/product/info/attributes", {
                "filter": {"product_id": batch, "visibility": "ALL"}, "limit": 100})
            for a in attrs.get("result", []):
                side = 10 if a.get("dimension_unit") == "cm" else 1  # в литры из мм или см
                volumes[a.get("id")] = economics.num(a.get("depth")) * economics.num(a.get("width")) * economics.num(a.get("height")) * side ** 3 / 1e6

        stocks = {}
        for item in await pages(lambda m: ozon_api.get_stocks(limit=1000, cursor=m), "cursor"):
            stocks[item.get("offer_id")] = {x.get("type"): x.get("present", 0) for x in item.get("stocks", [])}

        # комиссии по каждому товару из Ozon
        commissions, cursor = {}, ""
        while True:
            page = await ozon_api._request("POST", "/v5/product/info/prices", {
                "cursor": cursor, "filter": {"visibility": "ALL"}, "limit": 1000})
            for x in page.get("items", []):
                commissions[x.get("offer_id")] = x.get("commissions", {})
            cursor = page.get("cursor", "")
            if not cursor or len(page.get("items", [])) < 1000:
                break

        categories, types = {}, {}
        def walk(nodes):
            for n in nodes:
                if n.get("category_name"):
                    categories[n.get("description_category_id")] = n["category_name"]
                if n.get("type_name"):
                    types[n.get("type_id")] = n["type_name"]
                walk(n.get("children", []))
        walk((await ozon_api.get_category_tree()).get("result", []))

        try:
            promo = await economics.promotions(ozon_api)
        except Exception as e:
            promo = {}
            warnings.append(f"Акции не загружены, расчёт по обычной цене: {e}")

        products = []
        for p in info:
            offer, price = p.get("offer_id", ""), economics.num(p.get("price"))
            action = promo.get(p.get("id"))
            category = categories.get(p.get("description_category_id"), "")
            cost = data["costs"].get(str(p.get("sku"))) or data["costs"].get(offer)
            calc = {s: economics.calculate(data, action[1] if action else price, category,
                    types.get(p.get("type_id"), ""), volumes.get(p.get("id"), 0), cost, s,
                    commissions.get(offer, {}).get(f"sales_percent_{s}")) for s in ("fbs", "fbo")}
            products.append({"offer_id": offer, "name": p.get("name", ""), "price": price,
                             "action": action[0] if action else "", "action_price": action[1] if action else None,
                             "cost": cost, "volume": round(volumes.get(p.get("id"), 0), 3), "stock": stocks.get(offer, {}), **calc})
        if not data["costs"]:
            warnings.append("Нажмите «Скачать шаблон», заполните себестоимость и загрузите файл: без неё прибыль не считается")
        return {"products": products, "warnings": warnings}
    except Exception as e:
        logger.error(f"Error fetching products: {e}")
        raise HTTPException(500, f"Ошибка получения товаров: {e}")
