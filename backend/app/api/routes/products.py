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
from app.core.logger import get_logger

logger = get_logger("api.products")

router = APIRouter()


class Product(BaseModel):
    offer_id: str
    name: str
    price: float
    cost: Optional[float] = None
    margin: Optional[float] = None
    margin_percent: Optional[float] = None
    category: Optional[str] = None
    stock_fbs: Optional[int] = None
    stock_fbo: Optional[int] = None


class ProductsResponse(BaseModel):
    products: List[Product]
    total: int
    lastUpdated: str


# In-memory storage for costs (в реальном проекте использовать БД)
costs_storage = {}


@router.get("/", response_model=ProductsResponse)
async def get_products():
    """Получить список товаров с юнит-экономикой"""
    try:
        # Получаем список товаров из OZON
        items, last_id = [], ""
        while True:
            page = await ozon_api.get_product_list(limit=1000, last_id=last_id)
            items += page.get("items", [])
            last_id = page.get("last_id", "")
            if not last_id or len(page.get("items", [])) < 1000:
                break
        
        if not items:
            return ProductsResponse(
                products=[],
                total=0,
                lastUpdated=datetime.utcnow().isoformat()
            )
        
        # Получаем детальную информацию о товарах
        product_ids = [item.get("product_id") for item in items if item.get("product_id")]
        
        products_info = {}
        if product_ids:
            # Получаем информацию о товарах батчами по 100
            for i in range(0, len(product_ids), 100):
                batch = product_ids[i:i+100]
                try:
                    info_response = await ozon_api.get_product_info_list(product_ids=batch)
                    for product in info_response.get("items", []):
                        products_info[product.get("offer_id")] = product
                except Exception as e:
                    logger.error(f"Error fetching product info batch: {e}")
        
        # Получаем остатки
        stock_items, cursor = [], ""
        while True:
            page = await ozon_api.get_stocks(limit=1000, cursor=cursor)
            stock_items += page.get("items", [])
            cursor = page.get("cursor", "")
            if not cursor or len(page.get("items", [])) < 1000:
                break
        stocks_map = {}
        for stock_item in stock_items:
            offer_id = stock_item.get("offer_id")
            stocks_map[offer_id] = {
                "fbs": 0,
                "fbo": 0
            }
            for stock in stock_item.get("stocks", []):
                if stock.get("type") == "fbs":
                    stocks_map[offer_id]["fbs"] = stock.get("present", 0)
                elif stock.get("type") == "fbo":
                    stocks_map[offer_id]["fbo"] = stock.get("present", 0)
        
        categories = {}
        def walk(nodes):
            for node in nodes:
                if node.get("category_name"):
                    categories[node.get("description_category_id")] = node["category_name"]
                walk(node.get("children", []))
        walk((await ozon_api.get_category_tree()).get("result", []))

        # Формируем список товаров
        products = []
        for item in items:
            offer_id = item.get("offer_id")
            product_info = products_info.get(offer_id, {})
            
            # Получаем цену
            price = 0
            if "price" in product_info:
                price_data = product_info["price"]
                if isinstance(price_data, dict):
                    price = float(price_data.get("price", 0))
                else:
                    price = float(price_data)
            
            # Получаем себестоимость из хранилища
            cost = costs_storage.get(offer_id)
            
            # Рассчитываем маржу
            margin = None
            margin_percent = None
            if cost is not None and price > 0:
                margin = price - cost
                margin_percent = (margin / price) * 100 if price > 0 else 0
            
            # Получаем остатки
            stocks = stocks_map.get(offer_id, {"fbs": 0, "fbo": 0})
            
            products.append(Product(
                offer_id=offer_id,
                name=product_info.get("name", item.get("name", "")),
                price=price,
                cost=cost,
                margin=margin,
                margin_percent=margin_percent,
                category=categories.get(product_info.get("description_category_id"), ""),
                stock_fbs=stocks["fbs"],
                stock_fbo=stocks["fbo"]
            ))
        
        return ProductsResponse(
            products=products,
            total=len(products),
            lastUpdated=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error fetching products: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка получения товаров: {str(e)}")


@router.post("/upload-costs")
async def upload_costs(file: UploadFile = File(...)):
    """Загрузить себестоимость из Excel/CSV файла"""
    try:
        # Читаем файл
        content = await file.read()
        
        # Определяем формат файла
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(content))
        elif file.filename.endswith(('.xlsx', '.xls')):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(status_code=400, detail="Неподдерживаемый формат файла. Используйте CSV или Excel.")
        
        # Проверяем наличие необходимых колонок
        required_columns = ['offer_id', 'cost']
        if not all(col in df.columns for col in required_columns):
            raise HTTPException(
                status_code=400,
                detail=f"Файл должен содержать колонки: {', '.join(required_columns)}. "
                       f"Найдены колонки: {', '.join(df.columns)}"
            )
        
        # Загружаем себестоимости
        uploaded_count = 0
        for _, row in df.iterrows():
            offer_id = str(row['offer_id']).strip()
            cost = float(row['cost'])
            
            if offer_id and cost >= 0:
                costs_storage[offer_id] = cost
                uploaded_count += 1
        
        logger.info(f"Uploaded {uploaded_count} costs from file {file.filename}")
        
        return {
            "success": True,
            "message": f"Загружено себестоимостей: {uploaded_count}",
            "uploaded_count": uploaded_count
        }
        
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="Файл пустой")
    except Exception as e:
        logger.error(f"Error uploading costs: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки файла: {str(e)}")


@router.get("/costs")
async def get_costs():
    """Получить все загруженные себестоимости"""
    return {
        "costs": costs_storage,
        "total": len(costs_storage)
    }
