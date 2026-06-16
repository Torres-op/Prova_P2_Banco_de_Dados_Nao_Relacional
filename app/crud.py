from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas


def listar_produtos(db: Session, skip: int = 0, limit: int = 100) -> list[models.Produto]:
    stmt = select(models.Produto).offset(skip).limit(limit).order_by(models.Produto.id)
    return list(db.scalars(stmt).all())


def obter_produto(db: Session, produto_id: int) -> models.Produto | None:
    return db.get(models.Produto, produto_id)


def criar_produto(db: Session, produto: schemas.ProdutoCreate) -> models.Produto:
    db_produto = models.Produto(**produto.model_dump())
    db.add(db_produto)
    db.commit()
    db.refresh(db_produto)
    return db_produto


def atualizar_produto(
    db: Session, db_produto: models.Produto, dados: schemas.ProdutoUpdate
) -> models.Produto:
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(db_produto, campo, valor)
    db.commit()
    db.refresh(db_produto)
    return db_produto


def deletar_produto(db: Session, db_produto: models.Produto) -> None:
    db.delete(db_produto)
    db.commit()
