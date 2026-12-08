# ==============================================================================
# Testes Unitários - Camada CRUD e Schemas Pydantic
# ==============================================================================

import pytest
from pydantic import ValidationError

import crud
import schemas


class TestUnitCrud:
    def test_create_todo_persiste_e_normaliza_espacos(self, db_session):
        payload = schemas.TodoCreate(
            titulo="  Configurar SQLite  ",
            descricao="  Testar sessão ORM  ",
        )
        criada = crud.create_todo(db_session, payload)

        assert criada.id == 1
        assert criada.titulo == "Configurar SQLite"
        assert criada.descricao == "Testar sessão ORM"
        assert criada.concluida is False
        assert criada.data_criacao is not None

    def test_get_todos_com_filtro_concluida(self, db_session):
        crud.create_todo(db_session, schemas.TodoCreate(titulo="Tarefa Pendente", concluida=False))
        crud.create_todo(db_session, schemas.TodoCreate(titulo="Tarefa Concluída", concluida=True))

        pendentes = crud.get_todos(db_session, concluida=False)
        concluidas = crud.get_todos(db_session, concluida=True)

        assert len(pendentes) == 1
        assert pendentes[0].titulo == "Tarefa Pendente"
        assert len(concluidas) == 1
        assert concluidas[0].titulo == "Tarefa Concluída"

    def test_update_todo_atualiza_apenas_campos_enviados(self, db_session):
        tarefa = crud.create_todo(
            db_session,
            schemas.TodoCreate(titulo="Título Original", descricao="Descrição Original"),
        )
        atualizada = crud.update_todo(
            db_session,
            tarefa,
            schemas.TodoUpdate(concluida=True),
        )

        assert atualizada.titulo == "Título Original"
        assert atualizada.descricao == "Descrição Original"
        assert atualizada.concluida is True

    def test_update_todo_permite_limpar_descricao(self, db_session):
        tarefa = crud.create_todo(
            db_session,
            schemas.TodoCreate(titulo="Tarefa com descrição", descricao="Algo aqui"),
        )
        atualizada = crud.update_todo(
            db_session,
            tarefa,
            schemas.TodoUpdate(descricao=None),
        )
        assert atualizada.descricao is None
        assert atualizada.titulo == "Tarefa com descrição"

    def test_delete_todo_remove_registro(self, db_session):
        tarefa = crud.create_todo(db_session, schemas.TodoCreate(titulo="Remover tarefa"))
        crud.delete_todo(db_session, tarefa)

        assert crud.get_todo_by_id(db_session, tarefa.id) is None


class TestUnitSchemas:
    def test_titulo_muito_curto_gera_erro_validacao(self):
        with pytest.raises(ValidationError):
            schemas.TodoCreate(titulo="Oi")

    def test_titulo_apenas_espacos_gera_erro_validacao(self):
        with pytest.raises(ValidationError):
            schemas.TodoCreate(titulo="   ")

    def test_update_titulo_nulo_explicito_gera_erro(self):
        with pytest.raises(ValidationError):
            schemas.TodoUpdate(titulo=None)

    def test_update_concluida_nulo_explicito_gera_erro(self):
        with pytest.raises(ValidationError):
            schemas.TodoUpdate(concluida=None)

    def test_update_permite_descricao_nula(self):
        dados = schemas.TodoUpdate(descricao=None)
        assert dados.model_dump(exclude_unset=True) == {"descricao": None}

    def test_update_sem_campos_nao_altera(self):
        dados = schemas.TodoUpdate()
        assert dados.model_dump(exclude_unset=True) == {}