
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.connection import get_db
from app.models.disciplina import Disciplina
from app.models.turma import Turma
from app.models.usuario import Usuario
from app.schemas.disciplina import DisciplinaCreate
from app.api.routes.auth import exigir_perfis


router = APIRouter(
    prefix="/disciplinas",
    tags=["Disciplinas"],
    responses={
        401: {"description": "Não autenticado"},
        403: {"description": "Sem permissão para acessar este recurso"}
    }
)


def converter_disciplina(disciplina):
    return {
        "id": disciplina.id,
        "nome": disciplina.nome,
        "codigo": disciplina.codigo,
        "carga_horaria": disciplina.carga_horaria,
        "descricao": disciplina.descricao,
        "status": disciplina.status
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def cadastrar_disciplina(
    dados: DisciplinaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    existente = db.query(Disciplina).filter(
        Disciplina.codigo == dados.codigo
    ).first()

    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Código de disciplina já cadastrado."
        )

    disciplina = Disciplina(**dados.model_dump())

    try:
        db.add(disciplina)
        db.commit()
        db.refresh(disciplina)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar a disciplina."
        )

    return {
        "success": True,
        "message": "Disciplina cadastrada com sucesso.",
        "data": converter_disciplina(disciplina)
    }


@router.get("/")
def listar_disciplinas(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor", "aluno")
    )
):
    disciplinas = db.query(Disciplina).order_by(
        Disciplina.id
    ).all()

    return {
        "success": True,
        "data": [
            converter_disciplina(disciplina)
            for disciplina in disciplinas
        ]
    }


@router.get("/{id}")
def buscar_disciplina(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor", "aluno")
    )
):
    disciplina = db.query(Disciplina).filter(
        Disciplina.id == id
    ).first()

    if disciplina is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disciplina não encontrada."
        )

    return {
        "success": True,
        "data": converter_disciplina(disciplina)
    }


@router.put("/{id}")
def atualizar_disciplina(
    id: int,
    dados: DisciplinaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    disciplina = db.query(Disciplina).filter(
        Disciplina.id == id
    ).first()

    if disciplina is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disciplina não encontrada."
        )

    duplicada = db.query(Disciplina).filter(
        Disciplina.codigo == dados.codigo,
        Disciplina.id != id
    ).first()

    if duplicada:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Código já utilizado por outra disciplina."
        )

    for campo, valor in dados.model_dump().items():
        setattr(disciplina, campo, valor)

    try:
        db.commit()
        db.refresh(disciplina)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar a disciplina."
        )

    return {
        "success": True,
        "message": "Disciplina atualizada com sucesso.",
        "data": converter_disciplina(disciplina)
    }


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_disciplina(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    disciplina = db.query(Disciplina).filter(
        Disciplina.id == id
    ).first()

    if disciplina is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Disciplina não encontrada."
        )

    turma_vinculada = db.query(Turma).filter(
        Turma.id_disciplina == id
    ).first()

    if turma_vinculada:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível excluir uma disciplina vinculada a uma turma."
        )

    try:
        db.delete(disciplina)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível excluir a disciplina devido a registros vinculados."
        )

    return
