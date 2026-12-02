
from fastapi.testclient import TestClient

from app.database.connection import get_db
from app.models.usuario import Usuario


def criar_token_com_perfil(client: TestClient, email: str, perfil: str) -> str:
    dados_usuario = {
        "nome": "Usuario Teste",
        "email": email,
        "senha": "SenhaTeste2026!"
    }

    cadastro = client.post("/auth/register", json=dados_usuario)
    assert cadastro.status_code == 201

    gerador_db = client.app.dependency_overrides[get_db]()
    db = next(gerador_db)

    try:
        usuario = db.query(Usuario).filter(
            Usuario.email == email
        ).first()

        assert usuario is not None

        usuario.perfil = perfil
        db.commit()

    finally:
        gerador_db.close()

    login = client.post(
        "/auth/login",
        json={
            "email": email,
            "senha": dados_usuario["senha"]
        }
    )

    assert login.status_code == 200
    return login.json()["access_token"]


def criar_token_autenticado(client: TestClient) -> str:
    return criar_token_com_perfil(
        client,
        "usuario.teste@example.com",
        "administrador"
    )


def criar_registro(client, rota, dados, headers):
    resposta = client.post(rota, json=dados, headers=headers)
    assert resposta.status_code == 201, resposta.text
    return resposta.json()["data"]["id"]


def criar_aluno(client, headers):
    return criar_registro(
        client,
        "/alunos/",
        {
            "nome": "Aluno Teste",
            "cpf": "12345678901",
            "email": "aluno.regra@example.com",
            "matricula": "MAT-001",
            "data_nascimento": "2004-05-20",
            "status": "ativo"
        },
        headers
    )


def criar_professor(client, headers):
    return criar_registro(
        client,
        "/professores/",
        {
            "nome": "Professor Teste",
            "cpf": "12345678902",
            "email": "prof.regra@example.com",
            "area_atuacao": "Computação",
            "status": "ativo"
        },
        headers
    )


def criar_disciplina(client, headers):
    return criar_registro(
        client,
        "/disciplinas/",
        {
            "nome": "Banco de Dados",
            "codigo": "BD001",
            "descricao": "Disciplina de teste",
            "carga_horaria": 60,
            "status": "ativo"
        },
        headers
    )


def criar_turma(client, headers, id_disciplina, id_professor):
    return criar_registro(
        client,
        "/turmas/",
        {
            "codigo": "TURMA001",
            "id_disciplina": id_disciplina,
            "id_professor": id_professor,
            "periodo_letivo": "2026.2",
            "horario": "Segunda 19:00",
            "status": "ativo"
        },
        headers
    )


# TESTES ORIGINAIS


def test_inicio_api(client):
    resposta = client.get("/")
    assert resposta.status_code == 200


def test_swagger_disponivel(client):
    resposta = client.get("/openapi.json")
    assert resposta.status_code == 200


def test_listar_alunos_sem_login(client):
    resposta = client.get("/alunos/")
    assert resposta.status_code == 401


def test_listar_professores_sem_login(client):
    resposta = client.get("/professores/")
    assert resposta.status_code == 401


def test_listar_disciplinas_sem_login(client):
    resposta = client.get("/disciplinas/")
    assert resposta.status_code == 401


def test_listar_turmas_sem_login(client):
    resposta = client.get("/turmas/")
    assert resposta.status_code == 401


def test_listar_matriculas_sem_login(client):
    resposta = client.get("/matriculas/")
    assert resposta.status_code == 401


def test_login_com_dados_vazios(client):
    resposta = client.post("/auth/login", json={})
    assert resposta.status_code == 422


def test_login_com_email_inexistente(client):
    resposta = client.post(
        "/auth/login",
        json={
            "email": "inexistente@example.com",
            "senha": "SenhaInvalida123!"
        }
    )
    assert resposta.status_code == 401


def test_cadastro_usuario_sem_senha(client):
    resposta = client.post(
        "/auth/register",
        json={
            "nome": "Alejandro Pereira",
            "email": "alejandro.teste@example.com"
        }
    )
    assert resposta.status_code == 422


def test_cadastrar_usuario_e_fazer_login(client):
    cadastro = client.post(
        "/auth/register",
        json={
            "nome": "Alejandro Pereira",
            "email": "alejandro.teste@example.com",
            "senha": "AlejandroTeste2026!"
        }
    )

    assert cadastro.status_code == 201

    login = client.post(
        "/auth/login",
        json={
            "email": "alejandro.teste@example.com",
            "senha": "AlejandroTeste2026!"
        }
    )

    assert login.status_code == 200
    assert "access_token" in login.json()


def test_cadastrar_usuario_com_email_duplicado(client):
    dados = {
        "nome": "Alejandro Pereira",
        "email": "alejandro.teste@example.com",
        "senha": "AlejandroTeste2026!"
    }

    primeira = client.post("/auth/register", json=dados)
    segunda = client.post("/auth/register", json=dados)

    assert primeira.status_code == 201
    assert segunda.status_code == 409


def test_consultar_perfil_com_token(client):
    client.post(
        "/auth/register",
        json={
            "nome": "Alejandro Pereira",
            "email": "alejandro.teste@example.com",
            "senha": "AlejandroTeste2026!"
        }
    )

    login = client.post(
        "/auth/login",
        json={
            "email": "alejandro.teste@example.com",
            "senha": "AlejandroTeste2026!"
        }
    )

    token = login.json()["access_token"]

    resposta = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert resposta.status_code == 200
    assert resposta.json()["email"] == "alejandro.teste@example.com"


def test_consultar_perfil_sem_token(client):
    resposta = client.get("/auth/me")
    assert resposta.status_code == 401


def test_documentacao_openapi_contem_disciplinas(client):
    resposta = client.get("/openapi.json")
    dados = resposta.json()

    assert "/disciplinas/" in dados["paths"]


# TESTES DE REGRAS DE NEGÓCIO


def test_impedir_exclusao_de_registros_com_vinculos(client):
    token = criar_token_autenticado(client)
    headers = {"Authorization": f"Bearer {token}"}

    id_aluno = criar_aluno(client, headers)
    id_professor = criar_professor(client, headers)
    id_disciplina = criar_disciplina(client, headers)

    id_turma = criar_turma(
        client,
        headers,
        id_disciplina,
        id_professor
    )

    matricula = client.post(
        "/matriculas/",
        headers=headers,
        json={
            "id_aluno": id_aluno,
            "id_turma": id_turma,
            "data_matricula": "2026-11-29",
            "status": "ativo"
        }
    )

    assert matricula.status_code == 201, matricula.text

    excluir_aluno = client.delete(
        f"/alunos/{id_aluno}",
        headers=headers
    )

    excluir_turma = client.delete(
        f"/turmas/{id_turma}",
        headers=headers
    )

    excluir_professor = client.delete(
        f"/professores/{id_professor}",
        headers=headers
    )

    excluir_disciplina = client.delete(
        f"/disciplinas/{id_disciplina}",
        headers=headers
    )

    assert excluir_aluno.status_code == 409
    assert excluir_turma.status_code == 409
    assert excluir_professor.status_code == 409
    assert excluir_disciplina.status_code == 409


def test_matricula_com_aluno_ou_turma_inexistente(client):
    token = criar_token_autenticado(client)
    headers = {"Authorization": f"Bearer {token}"}

    id_aluno = criar_aluno(client, headers)
    id_professor = criar_professor(client, headers)
    id_disciplina = criar_disciplina(client, headers)

    id_turma = criar_turma(
        client,
        headers,
        id_disciplina,
        id_professor
    )

    matricula_aluno_inexistente = client.post(
        "/matriculas/",
        headers=headers,
        json={
            "id_aluno": 999999,
            "id_turma": id_turma,
            "data_matricula": "2026-11-29",
            "status": "ativo"
        }
    )

    assert matricula_aluno_inexistente.status_code == 404

    matricula_turma_inexistente = client.post(
        "/matriculas/",
        headers=headers,
        json={
            "id_aluno": id_aluno,
            "id_turma": 999999,
            "data_matricula": "2026-11-29",
            "status": "ativo"
        }
    )

    assert matricula_turma_inexistente.status_code == 404


def test_consultar_perfil_com_token_invalido(client):
    resposta = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer token-invalido"}
    )

    assert resposta.status_code == 401


def test_acessar_crud_com_token_invalido(client):
    resposta = client.get(
        "/alunos/",
        headers={"Authorization": "Bearer token-invalido"}
    )

    assert resposta.status_code == 401


def test_login_com_senha_incorreta(client):
    cadastro = client.post(
        "/auth/register",
        json={
            "nome": "Usuario Teste",
            "email": "senha.incorreta@example.com",
            "senha": "SenhaCorreta2026!"
        }
    )

    assert cadastro.status_code == 201

    login = client.post(
        "/auth/login",
        json={
            "email": "senha.incorreta@example.com",
            "senha": "SenhaErrada2026!"
        }
    )

    assert login.status_code == 401


# TESTES DE PERMISSÕES POR PERFIL


def test_permissoes_do_aluno(client):
    token = criar_token_com_perfil(
        client,
        "aluno.permissao@example.com",
        "aluno"
    )

    headers = {"Authorization": f"Bearer {token}"}

    # Aluno pode consultar professores, disciplinas e turmas.
    assert client.get("/professores/", headers=headers).status_code == 200
    assert client.get("/disciplinas/", headers=headers).status_code == 200
    assert client.get("/turmas/", headers=headers).status_code == 200

    # Aluno não pode consultar alunos ou matrículas.
    assert client.get("/alunos/", headers=headers).status_code == 403
    assert client.get("/matriculas/", headers=headers).status_code == 403

    # Aluno não pode cadastrar disciplinas.
    resposta = client.post(
        "/disciplinas/",
        headers=headers,
        json={
            "nome": "Disciplina Não Autorizada",
            "codigo": "NA001",
            "descricao": "Teste de permissão",
            "carga_horaria": 60,
            "status": "ativo"
        }
    )

    assert resposta.status_code == 403


def test_permissoes_do_professor(client):
    token = criar_token_com_perfil(
        client,
        "professor.permissao@example.com",
        "professor"
    )

    headers = {"Authorization": f"Bearer {token}"}

    # Professor pode consultar os registros acadêmicos.
    assert client.get("/alunos/", headers=headers).status_code == 200
    assert client.get("/professores/", headers=headers).status_code == 200
    assert client.get("/disciplinas/", headers=headers).status_code == 200
    assert client.get("/turmas/", headers=headers).status_code == 200
    assert client.get("/matriculas/", headers=headers).status_code == 200

    # Professor não pode cadastrar disciplinas.
    resposta = client.post(
        "/disciplinas/",
        headers=headers,
        json={
            "nome": "Disciplina Não Autorizada",
            "codigo": "NA002",
            "descricao": "Teste de permissão",
            "carga_horaria": 60,
            "status": "ativo"
        }
    )

    assert resposta.status_code == 403
