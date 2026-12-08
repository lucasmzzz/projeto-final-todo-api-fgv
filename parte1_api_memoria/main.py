# ==============================================================================
# Projeto Final - Parte 1: API Todo List Básica (Armazenamento em Memória)
# Desenvolvido por: Lucas Matheus de Oliveira Lima (ADS/FGV)
# ==============================================================================
# Execução: uvicorn main:app --reload
# Swagger UI: http://localhost:8000/docs
# ==============================================================================

from datetime import datetime, timezone
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator

app = FastAPI(
    title="API Todo List - Parte 1 (Em Memória)",
    description="API REST para gerenciamento de tarefas com operações CRUD em memória.",
    version="1.0.0",
)


# ==============================================================================
# Modelos Pydantic (Validação de Dados)
# ==============================================================================
class TodoBase(BaseModel):
    titulo: str = Field(
        ...,
        min_length=3,
        max_length=120,
        examples=["Estudar SQLAlchemy"],
        description="Título curto e descritivo da tarefa.",
    )
    descricao: Optional[str] = Field(
        default=None,
        max_length=500,
        examples=["Revisar sessões, modelos ORM e relacionamentos."],
        description="Detalhamento opcional da tarefa.",
    )
    concluida: bool = Field(
        default=False,
        description="Indica se a tarefa foi concluída.",
    )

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
        # Roda apenas quando o campo é enviado explicitamente no payload.
        if v is None:
            raise ValueError("Campo não pode ser nulo.")
        return v


class TodoResponse(TodoBase):
    id: int
    data_criacao: datetime


# ==============================================================================
# Banco de Dados em Memória
# ==============================================================================
_todos_db: Dict[int, TodoResponse] = {}
_next_id: int = 1


# ==============================================================================
# Endpoints REST
# ==============================================================================
@app.get("/", tags=["Geral"])
def read_root():
    """Rota inicial com status da API e links úteis."""
    return {
        "mensagem": "Bem-vindo à API Todo List (Parte 1 - Em Memória)",
        "versao": "1.0.0",
        "docs": "/docs",
        "total_tarefas": len(_todos_db),
    }


@app.get(
    "/todos",
    response_model=List[TodoResponse],
    status_code=status.HTTP_200_OK,
    tags=["Tarefas"],
)
def listar_todos(
    concluida: Optional[bool] = Query(
        default=None,
        description="Filtra tarefas por status de conclusão (true ou false).",
    )
):
    """Lista todas as tarefas cadastradas em memória."""
    tarefas = list(_todos_db.values())
    if concluida is not None:
        tarefas = [t for t in tarefas if t.concluida == concluida]
    return tarefas


@app.post(
    "/todos",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tarefas"],
)
def criar_todo(todo: TodoCreate):
    """Cria uma nova tarefa e a armazena em memória."""
    global _next_id
    nova_tarefa = TodoResponse(
        id=_next_id,
        titulo=todo.titulo,
        descricao=todo.descricao,
        concluida=todo.concluida,
        data_criacao=datetime.now(timezone.utc),
    )
    _todos_db[_next_id] = nova_tarefa
    _next_id += 1
    return nova_tarefa


@app.get(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    status_code=status.HTTP_200_OK,
    tags=["Tarefas"],
)
def obter_todo(todo_id: int):
    """Obtém os detalhes de uma tarefa específica pelo ID."""
    tarefa = _todos_db.get(todo_id)
    if not tarefa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com ID {todo_id} não encontrada.",
        )
    return tarefa


@app.put(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    status_code=status.HTTP_200_OK,
    tags=["Tarefas"],
)
def atualizar_todo(todo_id: int, dados: TodoUpdate):
    """Atualiza os campos informados de uma tarefa existente."""
    tarefa = _todos_db.get(todo_id)
    if not tarefa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com ID {todo_id} não encontrada.",
        )

    atualizacoes = dados.model_dump(exclude_unset=True)
    tarefa_atualizada = tarefa.model_copy(update=atualizacoes)
    _todos_db[todo_id] = tarefa_atualizada
    return tarefa_atualizada


@app.delete(
    "/todos/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tarefas"],
)
def deletar_todo(todo_id: int):
    """Remove uma tarefa da memória pelo ID."""
    if todo_id not in _todos_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarefa com ID {todo_id} não encontrada.",
        )
    del _todos_db[todo_id]
    return None