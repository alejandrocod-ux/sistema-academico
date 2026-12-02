
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TurmaCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    codigo: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="Código identificador da turma."
    )

    id_disciplina: int = Field(
        ...,
        gt=0,
        description="ID da disciplina vinculada à turma."
    )

    id_professor: int = Field(
        ...,
        gt=0,
        description="ID do professor responsável pela turma."
    )

    periodo_letivo: str = Field(
        ...,
        min_length=4,
        max_length=30,
        description="Período letivo da turma."
    )

    horario: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Horário de funcionamento da turma."
    )

    status: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Situação da turma: ativo ou inativo."
    )

    @field_validator("codigo", "periodo_letivo", "horario", "status")
    @classmethod
    def validar_textos(cls, valor: str) -> str:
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
