from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de Produtos",
    description="API REST para gerenciamento de produtos com banco relacional.",
    version="1.0.0",
)


@app.get("/", tags=["health"])
def raiz():
    return {"status": "ok", "mensagem": "API de Produtos no ar"}


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.post(
    "/produtos",
    response_model=schemas.ProdutoOut,
    status_code=status.HTTP_201_CREATED,
    tags=["produtos"],
)
def criar_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    return crud.criar_produto(db, produto)


@app.get("/produtos", response_model=list[schemas.ProdutoOut], tags=["produtos"])
def listar_produtos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.listar_produtos(db, skip=skip, limit=limit)


@app.get("/produtos/{produto_id}", response_model=schemas.ProdutoOut, tags=["produtos"])
def obter_produto(produto_id: int, db: Session = Depends(get_db)):
    db_produto = crud.obter_produto(db, produto_id)
    if db_produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado"
        )
    return db_produto


@app.put("/produtos/{produto_id}", response_model=schemas.ProdutoOut, tags=["produtos"])
def atualizar_produto(
    produto_id: int, dados: schemas.ProdutoUpdate, db: Session = Depends(get_db)
):
    db_produto = crud.obter_produto(db, produto_id)
    if db_produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado"
        )
    return crud.atualizar_produto(db, db_produto, dados)


@app.delete(
    "/produtos/{produto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["produtos"],
)
def deletar_produto(produto_id: int, db: Session = Depends(get_db)):
    db_produto = crud.obter_produto(db, produto_id)
    if db_produto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Produto não encontrado"
        )
    crud.deletar_produto(db, db_produto)
    return None
