
from datetime import date

from pydantic import BaseModel, Field, ConfigDict


class AlunoCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    nome: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Nome completo do aluno."
    )

    cpf: str = Field(
        ...,
        min_length=11,
        max_length=14,
        description="CPF do aluno."
    )

    email: str = Field(
        ...,
        min_length=5,
        max_length=100,
        description="E-mail do aluno."
    )

    matricula: str = Field(
        ...,
        min_length=1,
        max_length=30,
        description="Número de matrícula do aluno."
    )

    data_nascimento: date = Field(
        ...,
        description="Data de nascimento no formato AAAA-MM-DD."
    )

    status: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Situação atual do aluno."
    )
