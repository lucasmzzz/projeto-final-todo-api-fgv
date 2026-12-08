# ==============================================================================
# Testes de Integração - Fluxo HTTP completo com FastAPI TestClient
# ==============================================================================


class TestIntegrationAPI:
    def test_rota_inicial_retorna_200(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "versao" in resp.json()

    def test_criar_e_buscar_tarefa_por_id(self, client, tarefa_payload):
        resp_post = client.post("/todos", json=tarefa_payload)
        assert resp_post.status_code == 201
        criada = resp_post.json()
        assert criada["id"] == 1
        assert criada["titulo"] == tarefa_payload["titulo"]
        assert "data_criacao" in criada

        resp_get = client.get(f"/todos/{criada['id']}")
        assert resp_get.status_code == 200
        assert resp_get.json()["id"] == criada["id"]

    def test_criar_tarefa_invalida_retorna_422(self, client):
        resp = client.post("/todos", json={"titulo": "AB"})
        assert resp.status_code == 422

    def test_criar_tarefa_apenas_espacos_retorna_422(self, client):
        resp = client.post("/todos", json={"titulo": "   "})
        assert resp.status_code == 422

    def test_buscar_tarefa_inexistente_retorna_404(self, client):
        resp = client.get("/todos/9999")
        assert resp.status_code == 404
        assert "não encontrada" in resp.json()["detail"]

    def test_atualizar_tarefa_existente_e_inexistente(self, client, tarefa_payload):
        criada = client.post("/todos", json=tarefa_payload).json()

        resp_put = client.put(
            f"/todos/{criada['id']}",
            json={"concluida": True, "titulo": "Projeto Final Concluído"},
        )
        assert resp_put.status_code == 200
        assert resp_put.json()["concluida"] is True
        assert resp_put.json()["titulo"] == "Projeto Final Concluído"

        resp_404 = client.put("/todos/9999", json={"concluida": True})
        assert resp_404.status_code == 404

    def test_atualizar_titulo_nulo_retorna_422(self, client, tarefa_payload):
        criada = client.post("/todos", json=tarefa_payload).json()
        resp = client.put(f"/todos/{criada['id']}", json={"titulo": None})
        assert resp.status_code == 422

    def test_atualizar_concluida_nula_retorna_422(self, client, tarefa_payload):
        criada = client.post("/todos", json=tarefa_payload).json()
        resp = client.put(f"/todos/{criada['id']}", json={"concluida": None})
        assert resp.status_code == 422

    def test_atualizar_descricao_para_nulo_e_permitido(self, client, tarefa_payload):
        criada = client.post("/todos", json=tarefa_payload).json()
        resp = client.put(f"/todos/{criada['id']}", json={"descricao": None})
        assert resp.status_code == 200
        assert resp.json()["descricao"] is None

    def test_deletar_tarefa_e_confirmar_remocao(self, client, tarefa_payload):
        criada = client.post("/todos", json=tarefa_payload).json()

        resp_del = client.delete(f"/todos/{criada['id']}")
        assert resp_del.status_code == 204

        resp_get = client.get(f"/todos/{criada['id']}")
        assert resp_get.status_code == 404

        resp_del_404 = client.delete(f"/todos/{criada['id']}")
        assert resp_del_404.status_code == 404

    def test_listar_tarefas_com_filtro_status(self, client):
        client.post("/todos", json={"titulo": "Tarefa 1", "concluida": False})
        client.post("/todos", json={"titulo": "Tarefa 2", "concluida": True})

        resp_todas = client.get("/todos")
        assert resp_todas.status_code == 200
        assert len(resp_todas.json()) == 2

        resp_concluidas = client.get("/todos?concluida=true")
        assert resp_concluidas.status_code == 200
        assert len(resp_concluidas.json()) == 1
        assert resp_concluidas.json()[0]["titulo"] == "Tarefa 2"