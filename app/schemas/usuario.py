
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    nome: str = Field(
        ...,
        min_length=2,
        max_length=150,
        description="Nome do usuário."
    )

    email: EmailStr = Field(
        ...,
        description="E-mail utilizado para autenticação."
    )

    senha: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="Senha com no mínimo 8 caracteres."
    )


class UsuarioLogin(BaseModel):
    email: EmailStr = Field(
        ...,
        description="E-mail cadastrado."
    )

    senha: str = Field(
        ...,
        min_length=1,
        description="Senha de acesso."
    )


class UsuarioPublico(BaseModel):
    id: int
    nome: str
    email: EmailStr
    ativo: bool

    model_config = ConfigDict(
        from_attributes=True
    )


class TokenResponse(BaseModel):
    access_token: str = Field(
        ...,
        description="Token JWT utilizado para autenticação."
    )

    token_type: str = Field(
        default="bearer",
        description="Tipo de autenticação."
    )

    expires_in: int = Field(
        ...,
        gt=0,
        description="Tempo de validade do token em segundos."
    )
