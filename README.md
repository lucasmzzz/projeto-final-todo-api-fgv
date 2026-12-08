# Projeto Final — API Todo List (Desenvolvimento de Web Backend)

**Aluno:** Lucas Matheus de Oliveira Lima  
**Curso:** Análise e Desenvolvimento de Sistemas — Fundação Getúlio Vargas (FGV)

---

## Visão Geral

API REST completa para gerenciamento de tarefas (*Todo List*) desenvolvida em **Python** com **FastAPI**, estruturada de forma incremental em duas partes, refletindo a evolução de uma aplicação real:

1. **`parte1_api_memoria/` — Parte 1 (API Básica em Memória):** implementação enxuta em `main.py` com CRUD completo, validação via Pydantic, armazenamento em memória, filtros opcionais e documentação automática (Swagger/OpenAPI).
2. **`parte2_persistencia_testes/` — Parte 2 (Persistência com SQLAlchemy + Testes Automatizados):** migração para arquitetura modular com persistência em banco de dados **SQLite** via **SQLAlchemy ORM**, gerenciamento seguro de sessões (`get_db`), **testes unitários** (camada CRUD/modelos) e **testes de integração** (endpoints HTTP com `TestClient` e banco isolado em memória).

---

## Estrutura do Projeto

```text
ProjetoFinal_TodoAPI_LucasLima/
├── .gitignore
├── README.md
├── parte1_api_memoria/
│   ├── main.py
│   └── requirements.txt
└── parte2_persistencia_testes/
    ├── database.py
    ├── models.py
    ├── schemas.py
    ├── crud.py
    ├── main.py
    ├── pytest.ini
    ├── requirements.txt
    └── tests/
        ├── __init__.py
        ├── conftest.py
        ├── test_unit_crud.py
        └── test_integration_api.py
```

---

## Endpoints da API

| Método | Rota | Descrição | Status HTTP |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Rota inicial (healthcheck e metadados da API) | `200 OK` |
| `GET` | `/todos` | Lista tarefas (suporta filtro `?concluida=true/false` e paginação) | `200 OK` |
| `POST` | `/todos` | Cria uma nova tarefa validada via Pydantic | `201 Created` / `422` |
| `GET` | `/todos/{todo_id}` | Busca uma tarefa específica pelo ID | `200 OK` / `404 Not Found` |
| `PUT` | `/todos/{todo_id}` | Atualiza os dados de uma tarefa existente | `200 OK` / `404` / `422` |
| `DELETE` | `/todos/{todo_id}` | Remove uma tarefa existente | `204 No Content` / `404` |

Cada tarefa possui os campos: `id`, `titulo`, `descricao`, `concluida` e `data_criacao` (UTC).

---

## Como Executar

### Parte 1 — API em Memória
```bash
cd parte1_api_memoria
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```
Acesse a documentação interativa em `http://localhost:8000/docs`.

### Parte 2 — API com SQLAlchemy e Testes Automatizados
```bash
cd parte2_persistencia_testes
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# Executar a API
uvicorn main:app --reload
```

### Executar Testes Unitários e de Integração
```bash
cd parte2_persistencia_testes
pytest -v
```
Para relatório de cobertura:
```bash
pytest --cov=. --cov-report=term-missing
```

---

## Declaração de Uso de IA
Durante o desenvolvimento deste projeto final, utilizei o Gemini como apoio técnico para revisar a separação entre testes unitários e de integração com `pytest`, estruturar o gerenciamento de sessão do SQLAlchemy e conferir a documentação no padrão OpenAPI. Todo o código, modelagem de dados e execução dos testes foram revisados e validados por mim.
*(Link da conversa: [inserir link compartilhável aqui])*
