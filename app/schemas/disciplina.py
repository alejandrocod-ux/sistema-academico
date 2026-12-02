
from pydantic import BaseModel, ConfigDict, Field, field_validator


class DisciplinaCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    nome: str = Field(
        ...,
        min_length=3,
        max_length=150,
        description="Nome da disciplina."
    )

    codigo: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="Código identificador da disciplina."
    )

    descricao: str | None = Field(
        default=None,
        max_length=1000,
        description="Descrição opcional da disciplina."
    )

    carga_horaria: int = Field(
        ...,
        gt=0,
        description="Carga horária da disciplina em horas."
    )

    status: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Situação da disciplina: ativo ou inativo."
    )

    @field_validator("nome", "codigo", "status")
    @classmethod
    def remover_espacos(cls, valor: str) -> str:
        valor = valor.strip()

        if not valor:
            raise ValueError("Este campo não pode ficar vazio.")

        return valor

    @field_validator("status")
    @classmethod
    def validar_status(cls, valor: str) -> str:
        permitidos = {"ativo", "inativo"}

        if valor.lower() not in permitidos:
            raise ValueError("Status deve ser 'ativo' ou 'inativo'.")

        return valor.lower()
