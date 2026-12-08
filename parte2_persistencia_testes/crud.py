# ==============================================================================
# Camada de Persistência (Operações CRUD com SQLAlchemy)
# ==============================================================================

from typing import List, Optional
from sqlalchemy.orm import Session

import models
import schemas


def create_todo(db: Session, todo: schemas.TodoCreate) -> models.TodoModel:
    db_todo = models.TodoModel(
        titulo=todo.titulo.strip(),
        descricao=todo.descricao.strip() if todo.descricao else None,
        concluida=todo.concluida,
    )
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


def get_todos(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    concluida: Optional[bool] = None,
) -> List[models.TodoModel]:
    query = db.query(models.TodoModel)
    if concluida is not None:
        query = query.filter(models.TodoModel.concluida == concluida)
    return query.order_by(models.TodoModel.id.asc()).offset(skip).limit(limit).all()


def get_todo_by_id(db: Session, todo_id: int) -> Optional[models.TodoModel]:
    return db.query(models.TodoModel).filter(models.TodoModel.id == todo_id).first()


def update_todo(
    db: Session,
    db_todo: models.TodoModel,
    updates: schemas.TodoUpdate,
) -> models.TodoModel:
    update_data = updates.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(db_todo, field, value)
    db.commit()
    db.refresh(db_todo)
    return db_todo


def delete_todo(db: Session, db_todo: models.TodoModel) -> None:
    db.delete(db_todo)
    db.commit()
