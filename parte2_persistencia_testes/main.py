# ==============================================================================
# Projeto Final - Parte 2: API Todo List com SQLAlchemy e SQLite
# Desenvolvido por: Lucas Matheus de Oliveira Lima (ADS/FGV)
# ==============================================================================
# Execução: uvicorn main:app --reload
# Swagger UI: http://localhost:8000/docs
# ==============================================================================

from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import Base, engine, get_db

# Cria a tabela 'todos' no SQLite automaticamente ao iniciar
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Todo List - Parte 2 (SQLAlchemy + SQLite)",
    description="API REST para gerenciamento de tarefas com persistência relacional e testes automatizados.",
    version="2.0.0",
)


@app.get("/", tags=["Geral"])
def read_root():
    """Rota inicial com status da API."""
    return {
        "mensagem": "Bem-vindo à API Todo List (Parte 2 - SQLAlchemy)",
        "versao": "2.0.0",
        "docs": "/docs",
    }


@app.get(
    "/todos",
    response_model=List[schemas.TodoResponse],
    status_code=status.HTTP_200_OK,
    tags=["Tarefas"],
)
def listar_todos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    concluida: Optional[bool] = Query(default=None),
    db: Session = Depends(get_db),
):
    """Lista tarefas persistidas no banco de dados com paginação e filtro opcional."""
    return crud.get_todos(db, skip=skip, limit=limit, concluida=concluida)


@app.post(
    "/todos",
    response_model=schemas.TodoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tarefas"],
)
def criar_todo(todo: schemas.TodoCreate, db: Session = Depends(get_db)):
    """Cria e persiste uma nova tarefa no banco de dados."""
    return crud.create_todo(db, todo)


@app.get(
    "/todos/{todo_id}",
    response_model=schemas.TodoResponse,
    status_code=status.HTTP_200_OK,
    tags=["Tarefas"],
)
def obter_todo(todo_id: int, db: Session = Depends(get_db)):
    """Busca uma tarefa específica pelo ID."""
    db_todo = crud.get_todo_by_id(db, todo_id)
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com ID {todo_id} não encontrada.",
        )
    return db_todo


@app.put(
    "/todos/{todo_id}",
    response_model=schemas.TodoResponse,
    status_code=status.HTTP_200_OK,
    tags=["Tarefas"],
)
def atualizar_todo(
    todo_id: int,
    updates: schemas.TodoUpdate,
    db: Session = Depends(get_db),
):
    """Atualiza uma tarefa existente no banco de dados."""
    db_todo = crud.get_todo_by_id(db, todo_id)
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com ID {todo_id} não encontrada.",
        )
    return crud.update_todo(db, db_todo, updates)


@app.delete(
    "/todos/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tarefas"],
)
def deletar_todo(todo_id: int, db: Session = Depends(get_db)):
    """Remove uma tarefa do banco de dados."""
    db_todo = crud.get_todo_by_id(db, todo_id)
    if not db_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com ID {todo_id} não encontrada.",
        )
    crud.delete_todo(db, db_todo)
    return None
