from fastapi import APIRouter, HTTPException, Depends, Query, Path, Response
from typing import List
from bson import ObjectId
from app.nosql import cars_coll
from app.models import CarCreate, CarUpdate, CarReadMongo
from app.deps import require_admin

router = APIRouter(prefix="/v1/ncars", tags=["Cars NoSQL (v1)"])

def _serialize(doc) -> CarReadMongo:
    return CarReadMongo(
        id=str(doc["_id"]),
        brand=doc["brand"],
        model=doc["model"],
        year=int(doc["year"]),
        price=float(doc["price"]),
        electric=bool(doc["electric"]),
        image_url=doc.get("image_url"),
    )

@router.get("", response_model=List[CarReadMongo], summary="Lista carros (Mongo)")
def list_ncars(
    response: Response,
    brand: str | None = Query(None, example="honda"),
    min_year: int | None = Query(None, example=2020),
    max_year: int | None = Query(None, example=2024),
    min_price: float | None = Query(None, example=50000),
    max_price: float | None = Query(None, example=200000),
    sort: str | None = Query(None, example="-price"),
    page: int = Query(1, ge=1, example=1),
    size: int = Query(10, ge=1, le=100, example=10),
):
    q: dict = {}
    if brand: q["brand"] = {"$regex": brand, "$options": "i"}
    if min_year is not None or max_year is not None:
        q["year"] = {}
        if min_year is not None: q["year"]["$gte"] = min_year
        if max_year is not None: q["year"]["$lte"] = max_year
    if min_price is not None or max_price is not None:
        q["price"] = {}
        if min_price is not None: q["price"]["$gte"] = min_price
        if max_price is not None: q["price"]["$lte"] = max_price

    sort_spec = None
    if sort:
        field = sort.lstrip("-")
        direction = -1 if sort.startswith("-") else 1
        sort_spec = [(field, direction)]

    cursor = cars_coll.find(q)
    total = cars_coll.count_documents(q)
    if sort_spec: cursor = cursor.sort(sort_spec)
    docs = list(cursor.skip((page - 1) * size).limit(size))
    response.headers["X-Total-Count"] = str(total)
    return [_serialize(d) for d in docs]

@router.post("", response_model=CarReadMongo, status_code=201, summary="Cria (Mongo) – admin")
def create_ncar(payload: CarCreate, _=Depends(require_admin)):
    doc = payload.model_dump(exclude_unset=True)
    res = cars_coll.insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize(doc)

@router.get("/{car_id}", response_model=CarReadMongo, summary="Obtém (Mongo) por ID")
def get_ncar(car_id: str = Path(..., example="64f0c1d2ab34e5f6a7890b12")):
    try:
        oid = ObjectId(car_id)
    except Exception:
        raise HTTPException(404, "Car not found")
    doc = cars_coll.find_one({"_id": oid})
    if not doc:
        raise HTTPException(404, "Car not found")
    return _serialize(doc)

@router.put("/{car_id}", response_model=CarReadMongo, summary="Atualiza (Mongo) – admin")
def update_ncar(car_id: str, payload: CarUpdate, _=Depends(require_admin)):
    try:
        oid = ObjectId(car_id)
    except Exception:
        raise HTTPException(404, "Car not found")
    data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    res = cars_coll.find_one_and_update({"_id": oid}, {"$set": data}, return_document=True)
    if not res:
        raise HTTPException(404, "Car not found")
    return _serialize(res)

@router.delete("/{car_id}", status_code=204, summary="Remove (Mongo) – admin")
def delete_ncar(car_id: str, _=Depends(require_admin)):
    try:
        oid = ObjectId(car_id)
    except Exception:
        raise HTTPException(404, "Car not found")
    result = cars_coll.delete_one({"_id": oid})
    if result.deleted_count == 0:
        raise HTTPException(404, "Car not found")
    return None
