
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MatriculaCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    id_aluno: int = Field(
        ...,
        gt=0,
        description="ID do aluno que será matriculado."
    )

    id_turma: int = Field(
        ...,
        gt=0,
        description="ID da turma vinculada à matrícula."
    )

    data_matricula: date = Field(
        ...,
        description="Data de realização da matrícula."
    )

    status: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Situação da matrícula: ativa ou inativa."
    )

    @field_validator("status")
    @classmethod
    def validar_status(cls, valor: str) -> str:
        permitidos = {"ativo", "inativo"}

        if valor.lower() not in permitidos:
            raise ValueError("Status deve ser 'ativo' ou 'inativo'.")

        return valor.lower()
