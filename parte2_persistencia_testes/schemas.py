# ==============================================================================
# Schemas Pydantic (Validação e Serialização)
# ==============================================================================

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class TodoBase(BaseModel):
    titulo: str = Field(
        ...,
        min_length=3,
        max_length=120,
        examples=["Implementar testes com Pytest"],
    )
    descricao: Optional[str] = Field(
        default=None,
        max_length=500,
        examples=["Criar testes unitários para CRUD e testes de integração para a API."],
    )
    concluida: bool = Field(default=False)


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=3, max_length=120)
    descricao: Optional[str] = Field(default=None, max_length=500)
    concluida: Optional[bool] = None


class TodoResponse(TodoBase):
    id: int
    data_criacao: datetime

    model_config = ConfigDict(from_attributes=True)
