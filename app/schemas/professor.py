
from pydantic import BaseModel, Field, ConfigDict


class ProfessorCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    nome: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Nome completo do professor."
    )

    cpf: str = Field(
        ...,
        min_length=11,
        max_length=14,
        description="CPF do professor."
    )

    email: str = Field(
        ...,
        min_length=5,
        max_length=100,
        description="E-mail do professor."
    )

    area_atuacao: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Área de atuação do professor."
    )

    status: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Situação atual do professor."
    )
