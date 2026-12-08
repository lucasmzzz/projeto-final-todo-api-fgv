# ==============================================================================
# Schemas Pydantic (Validação e Serialização)
# ==============================================================================

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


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

    @field_validator("titulo", mode="before")
    @classmethod
    def normalizar_titulo(cls, v):
        if isinstance(v, str):
            v = v.strip()
        return v

    @field_validator("descricao", mode="before")
    @classmethod
    def normalizar_descricao(cls, v):
        if isinstance(v, str):
            v = v.strip()
            return v or None
        return v


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    titulo: Optional[str] = Field(default=None, min_length=3, max_length=120)
    descricao: Optional[str] = Field(default=None, max_length=500)
    concluida: Optional[bool] = None

    @field_validator("titulo", mode="before")
    @classmethod
    def normalizar_titulo_update(cls, v):
        if isinstance(v, str):
            v = v.strip()
        return v

    @field_validator("descricao", mode="before")
    @classmethod
    def normalizar_descricao_update(cls, v):
        if isinstance(v, str):
            v = v.strip()
            return v or None
        return v

    @field_validator("titulo", "concluida")
    @classmethod
    def proibir_nulo_explicito(cls, v):
        if v is None:
            raise ValueError("Campo não pode ser nulo.")
        return v


class TodoResponse(TodoBase):
    id: int
    data_criacao: datetime

    model_config = ConfigDict(from_attributes=True)