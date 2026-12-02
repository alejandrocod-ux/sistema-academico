# Sistema Acadêmico

API de gerenciamento acadêmico desenvolvida como parte do trabalho do professor Victor Henrique, utilizando Python, FastAPI e SQLAlchemy. O projeto utiliza SQLite no ambiente local e PostgreSQL no ambiente de produção, hospedado no Neon, com a API publicada no Render.

## 1. Tecnologias utilizadas

- Python 3.13
- FastAPI
- SQLAlchemy
- SQLite (ambiente local)
- PostgreSQL (ambiente de produção)
- psycopg (driver PostgreSQL)
- Pydantic
- PyJWT (autenticação JWT)
- Argon2 (hash de senhas)
- python-dotenv (variáveis de ambiente)
- Pytest (testes automatizados)

## 2. Estrutura do projeto

```text
sistema_academico-victor-atualizado/
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── alunos.py
│   │       ├── professores.py
│   │       ├── disciplinas.py
│   │       ├── turmas.py
│   │       ├── matriculas.py
│   │       ├── auth.py
│   │       └── tests/
│   ├── core/
│   │   └── security.py
│   ├── database/
│   │   ├── base.py
│   │   └── connection.py
│   ├── models/
│   ├── schemas/
│   └── main.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 3. Instalação e execução local

### Pré-requisitos

- Python 3.13 ou compatível.
- pip instalado.

### Criar ambiente virtual

```powershell
python -m venv .venv
```

### Ativar ambiente virtual

```powershell
.venv\Scripts\Activate.ps1
```

### Instalar dependências

```powershell
python -m pip install -r requirements.txt
```

### Configurar variáveis de ambiente

Copie o arquivo `.env.example` para `.env`.

No Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Gere uma chave secreta forte:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copie o resultado para o campo `JWT_SECRET_KEY` do arquivo `.env`.

Exemplo de configuração local:

```env
DATABASE_URL=sqlite:///./sistema_academico.db
JWT_SECRET_KEY=sua_chave_secreta_gerada
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Importante:** nunca publique o arquivo `.env` no GitHub, pois ele contém informações sensíveis.

### Iniciar a aplicação

Na pasta principal do projeto, execute:

```powershell
python -m uvicorn app.main:app --reload
```

A API estará disponível em:

http://127.0.0.1:8000

Documentação interativa:

http://127.0.0.1:8000/docs

Documentação OpenAPI:

http://127.0.0.1:8000/openapi.json

## 4. Funcionalidades

O sistema disponibiliza operações de gerenciamento para:

- Alunos.
- Professores.
- Disciplinas.
- Turmas.
- Matrículas.
- Usuários e autenticação.

As operações incluem cadastro, consulta, atualização e exclusão de registros, conforme as permissões de cada perfil.

## 5. Autenticação e segurança

A aplicação utiliza autenticação baseada em JWT (JSON Web Token).

Principais endpoints:

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/auth/register` | Cadastro público de usuário |
| POST | `/auth/login` | Autenticação e geração de token |
| GET | `/auth/me` | Consulta do usuário autenticado |

### Como autenticar pelo Swagger

1. Acesse `http://127.0.0.1:8000/docs`.
2. Cadastre um usuário em `/auth/register`.
3. Faça login em `/auth/login`.
4. Copie o `access_token` retornado.
5. Clique em **Authorize**.
6. Informe o token conforme solicitado.
7. Execute as operações protegidas.

O token possui validade configurada de 30 minutos por padrão.

### Recursos de segurança

- Senhas armazenadas com hash Argon2.
- Autenticação JWT.
- Proteção das rotas contra acesso não autenticado.
- Controle de acesso baseado em perfis (RBAC).
- Configurações sensíveis armazenadas em variáveis de ambiente.
- Validação dos dados recebidos pela API.

## 6. Controle de acesso por perfil

O sistema possui três perfis de usuário:

- **Administrador:** possui acesso completo às operações de gerenciamento.
- **Professor:** possui acesso às consultas acadêmicas permitidas.
- **Aluno:** possui acesso às consultas de professores, disciplinas e turmas.

### Matriz de permissões

| Operação | Administrador | Professor | Aluno |
|---|---|---|---|
| Consultar alunos | Sim | Sim | Não |
| Gerenciar alunos | Sim | Não | Não |
| Consultar professores | Sim | Sim | Sim |
| Gerenciar professores | Sim | Não | Não |
| Consultar disciplinas | Sim | Sim | Sim |
| Gerenciar disciplinas | Sim | Não | Não |
| Consultar turmas | Sim | Sim | Sim |
| Gerenciar turmas | Sim | Não | Não |
| Consultar matrículas | Sim | Sim | Não |
| Gerenciar matrículas | Sim | Não | Não |

O cadastro público cria usuários com perfil de aluno. A definição de perfis privilegiados não é disponibilizada no formulário de cadastro público.

As permissões são verificadas nas rotas protegidas por meio do usuário autenticado e de seu perfil.

**Observação:** o projeto ainda não possui associação direta entre a tabela de usuários e os registros de alunos ou professores. Por isso, o controle de acesso é realizado pelo perfil, sem identificação individual de quais matrículas ou turmas pertencem a cada usuário.

## 7. Banco de dados e persistência

O projeto utiliza SQLAlchemy para gerenciar a persistência dos dados.

São utilizados dois bancos de dados, conforme o ambiente:

- **Desenvolvimento local:** SQLite, com arquivo `sistema_academico.db`.
- **Produção:** PostgreSQL hospedado no Neon.

A conexão e o gerenciamento das sessões são centralizados em:

`app/database/connection.py`

A aplicação utiliza a variável de ambiente `DATABASE_URL` para definir qual banco será utilizado. Na ausência dessa variável, utiliza SQLite como padrão.

Em produção, o Render recebe a URL de conexão do PostgreSQL do Neon por meio de variável de ambiente. O driver `psycopg` permite a comunicação com o PostgreSQL.

Os modelos representam as entidades do sistema e permitem persistir os dados no banco de dados.

O sistema realiza validações de relacionamentos, incluindo:

- Verificação da existência de aluno e turma antes de cadastrar uma matrícula.
- Verificação da existência de professor e disciplina antes de cadastrar uma turma.
- Impedimento de exclusão de entidades que possuem registros relacionados, conforme as regras implementadas nas rotas.
- Tratamento de conflitos de integridade no banco de dados.

As tabelas são criadas automaticamente pela aplicação quando necessário.

## 8. Tratamento de erros

A API utiliza códigos HTTP para indicar os resultados das operações.

Entre os principais códigos utilizados:

| Código | Significado |
|---|---|
| 200 | Operação realizada com sucesso |
| 201 | Registro criado |
| 204 | Registro excluído |
| 401 | Falha de autenticação |
| 403 | Acesso não autorizado para o perfil |
| 404 | Registro não encontrado |
| 409 | Conflito ou violação de integridade |
| 422 | Dados enviados inválidos |

As operações de banco de dados que podem gerar conflitos utilizam tratamento de exceções e rollback quando necessário.

## 9. Testes automatizados

O projeto utiliza Pytest e FastAPI TestClient.

Para executar os testes:

```powershell
python -m pytest -v
```

A suíte atual possui **22 testes automatizados**, contemplando:

- Funcionamento da API.
- Disponibilidade da documentação Swagger.
- Proteção de endpoints sem autenticação.
- Validação de login e cadastro.
- Cadastro e autenticação de usuários.
- Tratamento de e-mail duplicado.
- Consulta do perfil autenticado.
- Verificação da documentação OpenAPI.
- Impedimento de exclusão de registros com vínculos.
- Rejeição de matrículas com aluno ou turma inexistente.
- Consulta de recursos conforme o perfil do usuário.
- Bloqueio de operações administrativas para alunos e professores.
- Rejeição de tokens inválidos.

**Última execução registrada:**

22 testes aprovados, sem falhas.

Foi identificado um aviso de depreciação relacionado à integração entre Starlette e httpx, sem impacto na aprovação dos testes.

## 10. Organização e qualidade do código

A aplicação está organizada em módulos com responsabilidades separadas:

- `api/routes`: endpoints, regras de negócio e controle de acesso.
- `core`: segurança e autenticação.
- `database`: conexão e gerenciamento do banco.
- `models`: representação das entidades.
- `schemas`: validação e estrutura dos dados recebidos e retornados.

Também foram realizadas melhorias de validação, tratamento de erros, controle de permissões e organização das responsabilidades.

## 11. Implantação em produção

O projeto está publicado na internet utilizando:

- **GitHub:** hospedagem do código-fonte e controle de versões.
- **Render:** hospedagem da API FastAPI.
- **Neon:** banco de dados PostgreSQL em produção.

### Endereços públicos

- API: https://sistema-academico-smwn.onrender.com
- Swagger: https://sistema-academico-smwn.onrender.com/docs

### Configurações de produção

As variáveis de ambiente são configuradas diretamente no Render:

- `DATABASE_URL`: endereço de conexão com o PostgreSQL do Neon.
- `JWT_SECRET_KEY`: chave secreta utilizada na autenticação JWT.

As informações sensíveis não são armazenadas diretamente no código-fonte.

A comunicação com a API publicada utiliza HTTPS.

## 12. Evidências para apresentação

Durante a demonstração, apresentar:

1. Documentação Swagger pública em `/docs`.
2. Cadastro de usuário em produção.
3. Login e geração do token JWT.
4. Autorização pelo botão Authorize.
5. Consulta do perfil autenticado.
6. Consulta de disciplinas com perfil de aluno.
7. Tentativa de acesso à consulta de alunos com perfil de aluno, demonstrando o bloqueio de permissão.
8. Persistência dos dados no PostgreSQL do Neon.
9. Execução dos 22 testes automatizados.
10. Testes das regras de relacionamento e exclusão.
11. Testes de permissões dos perfis.
12. Organização dos arquivos e configurações do projeto.

### Resultados já verificados em produção

| Teste | Resultado |
|---|---|
| Cadastro de usuário | 201 Created |
| Login e geração de JWT | 200 OK |
| Consulta de disciplinas como aluno | 200 OK |
| Consulta de alunos como aluno | 403 Forbidden |
| Novo login após o cadastro | 200 OK |

Esses resultados demonstram o funcionamento da autenticação, da autorização por perfil e da persistência dos dados no ambiente publicado.

## 13. Considerações finais

O Sistema Acadêmico foi desenvolvido com separação de responsabilidades, persistência de dados, autenticação JWT, hash de senhas, controle de acesso por perfil, validações de relacionamentos e testes automatizados.

O projeto também conta com implantação em produção, utilizando Render para hospedagem da API e Neon para gerenciamento do banco PostgreSQL.

A documentação interativa disponibilizada pelo FastAPI facilita a utilização e a demonstração dos endpoints da aplicação.
