from typing import Optional
from sqlmodel import SQLModel, Field


# Campos em comum a todas as classes
class CarBase(SQLModel):
    brand: str = Field(min_length=2, max_length=40, description="Marca")
    model: str = Field(min_length=1, max_length=40, description="Modelo")
    year: int = Field(ge=1886, le=2100, description="Ano")
    price: float = Field(ge=0, description="Preço")
    electric: bool = Field(default=False, description="É elétrico?")
    image_url: Optional[str] = Field(default=None, description="URL da imagem do carro")

# Vira tabela no bnco de dados
class Car(CarBase, table=True): 
    id: Optional[int] = Field(default=None, primary_key=True)

# Entrada no poster para criação e leitura
class CarCreate(CarBase):
    pass

# Saida no poster para leitura
class CarRead(CarBase):
    id: int

# Entrada no poster para atualização
class CarUpdate(SQLModel):
    brand: Optional[str] = Field(default=None, min_length=2, max_length=40)
    model: Optional[str] = Field(default=None, min_length=1, max_length=40)
    year: Optional[int] = Field(default=None, ge=1886, le=2100)
    price: Optional[float] = Field(default=None, ge=0)
    electric: Optional[bool] = None
    image_url: Optional[str] = None

class CarReadMongo(CarBase):
    id: str

