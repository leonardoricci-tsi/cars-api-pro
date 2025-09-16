from typing import Annotated, List
from fastapi import APIRouter, HTTPException, Depends, Response
from sqlmodel import Session, select, func
from sqlalchemy import func as sa_func
from app.db import engine
from app.models import Car, CarCreate, CarRead, CarUpdate
from app.deps import require_admin  # proteção de escrita

router = APIRouter(prefix="/v1/cars", tags=["Cars (v1)"])

def get_session():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]

@router.get(
    "",
    response_model=List[CarRead],
    summary="Lista carros com filtros, ordenação e paginação",
)

# Listar carros (GET)
def list_cars(
    response: Response,
    session: SessionDep,
    brand: str | None = None,
    min_year: int | None = None,
    max_year: int | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    sort: str | None = None,   
    page: int = 1,
    size: int = 10,
):
    # Filtros de busca
    query = select(Car)
    if brand:
        
        query = query.where(sa_func.lower(Car.brand).contains(brand.lower()))
    if min_year is not None:
        query = query.where(Car.year >= min_year)
    if max_year is not None:
        query = query.where(Car.year <= max_year)
    if min_price is not None:
        query = query.where(Car.price >= min_price)
    if max_price is not None:
        query = query.where(Car.price <= max_price)

    if sort:
        field = sort.removeprefix("-")
        col = getattr(Car, field, None)
        if col is not None:
            query = query.order_by(col.desc() if sort.startswith("-") else col)

    total = session.exec(select(sa_func.count()).select_from(Car)).one()
    items = session.exec(query.offset((page - 1) * size).limit(size)).all()
    response.headers["X-Total-Count"] = str(total)
    return items


# Criar carro (POST)
@router.post("", response_model=CarRead, status_code=201, summary="Cria um carro (admin)")
def create_car(payload: CarCreate, session: SessionDep, _=Depends(require_admin)):
    car = Car(**payload.model_dump(exclude_unset=True))
    session.add(car)
    session.commit()
    session.refresh(car)
    return car

# Buscar carro por ID (GET)
@router.get("/{car_id}", response_model=CarRead, summary="Obtém carro por ID")
def get_car(car_id: int, session: SessionDep):
    car = session.get(Car, car_id)
    if not car:
        raise HTTPException(404, "Car not found")
    return car

# Atualizar carro (PUT)
@router.put("/{car_id}", response_model=CarRead, summary="Atualiza carro (admin)")
def update_car(car_id: int, payload: CarUpdate, session: SessionDep, _=Depends(require_admin)):
    car = session.get(Car, car_id)
    if not car:
        raise HTTPException(404, "Car not found")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(car, k, v)
    session.add(car)
    session.commit()
    session.refresh(car)
    return car

# Deletar carro (DELETE)
@router.delete("/{car_id}", status_code=204, summary="Remove carro (admin)")
def delete_car(car_id: int, session: SessionDep, _=Depends(require_admin)):
    car = session.get(Car, car_id)
    if not car:
        raise HTTPException(404, "Car not found")
    session.delete(car)
    session.commit()
    return None
