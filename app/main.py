
from fastapi import FastAPI

from app.database.connection import engine
from app.database.base import Base

# Importação dos modelos para registro no SQLAlchemy
from app.models.aluno import Aluno
from app.models.professor import Professor
from app.models.disciplina import Disciplina
from app.models.turma import Turma
from app.models.matricula import Matricula
from app.models.usuario import Usuario

# Importação das rotas
from app.api.routes import (
    alunos,
    professores,
    disciplinas,
    turmas,
    matriculas,
    auth
)


# Criação das tabelas do banco de dados
Base.metadata.create_all(bind=engine)


# Metadados e documentação da API
app = FastAPI(
    title="Sistema de Gerenciamento Acadêmico",
    summary="API para gerenciamento de informações acadêmicas.",
    description="""
# Sistema de Gerenciamento Acadêmico

API desenvolvida com **FastAPI**, **SQLAlchemy** e **Pydantic**,
utilizando **SQLite** no ambiente local e **PostgreSQL** em produção.

## Funcionalidades

- Cadastro, consulta, atualização e exclusão de alunos.
- Gerenciamento de professores.
- Gerenciamento de disciplinas.
- Gerenciamento de turmas.
- Gerenciamento de matrículas.
- Cadastro e autenticação de usuários.
- Proteção de endpoints por autenticação JWT.

## Autenticação

Os endpoints protegidos exigem um token de acesso JWT.

Para utilizar as rotas protegidas:

1. Realize o login em `/auth/login`.
2. Copie o `access_token` retornado.
3. Clique em **Authorize** no Swagger.
4. Informe o token para autorizar as requisições.

O token possui validade de 30 minutos.
""",
    version="1.0.0",
    openapi_tags=[
        {
            "name": "Alunos",
            "description": "Operações de cadastro, consulta, atualização e exclusão de alunos."
        },
        {
            "name": "Professores",
            "description": "Operações de gerenciamento dos professores."
        },
        {
            "name": "Disciplinas",
            "description": "Operações de gerenciamento das disciplinas."
        },
        {
            "name": "Turmas",
            "description": "Operações de gerenciamento das turmas e seus relacionamentos."
        },
        {
            "name": "Matrículas",
            "description": "Operações de criação, consulta, atualização e exclusão de matrículas."
        },
        {
            "name": "Autenticação",
            "description": "Cadastro de usuários, login e validação de autenticação."
        }
    ]
)


# Registro das rotas
app.include_router(alunos.router)
app.include_router(professores.router)
app.include_router(disciplinas.router)
app.include_router(turmas.router)
app.include_router(matriculas.router)
app.include_router(auth.router)


# Rota inicial
@app.get(
    "/",
    tags=["Início"],
    summary="Verificar funcionamento da API",
    description="Retorna uma mensagem confirmando que a API está funcionando."
)
def inicio():
    return {
        "mensagem": "API do Sistema Acadêmico funcionando!"
    }
