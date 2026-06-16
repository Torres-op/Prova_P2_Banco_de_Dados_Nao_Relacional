from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProdutoBase(BaseModel):
    nome: str = Field(..., min_length=1, max_length=120, examples=["Teclado mecânico"])
    descricao: str | None = Field(None, examples=["Teclado ABNT2 com switches red"])
    preco: float = Field(..., gt=0, examples=[299.90])
    quantidade: int = Field(0, ge=0, examples=[10])


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoUpdate(BaseModel):
    nome: str | None = Field(None, min_length=1, max_length=120)
    descricao: str | None = None
    preco: float | None = Field(None, gt=0)
    quantidade: int | None = Field(None, ge=0)


class ProdutoOut(ProdutoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime | None = None
