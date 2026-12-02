
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.connection import get_db
from app.models.professor import Professor
from app.models.turma import Turma
from app.models.usuario import Usuario
from app.schemas.professor import ProfessorCreate
from app.api.routes.auth import exigir_perfis


router = APIRouter(
    prefix="/professores",
    tags=["Professores"]
)


def converter_professor(professor):
    return {
        "id": professor.id,
        "nome": professor.nome,
        "cpf": professor.cpf,
        "email": professor.email,
        "area_atuacao": professor.area_atuacao,
        "status": professor.status
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def cadastrar_professor(
    professor: ProfessorCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    existente = db.query(Professor).filter(
        (Professor.cpf == professor.cpf) |
        (Professor.email == professor.email)
    ).first()

    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="CPF ou e-mail já cadastrado."
        )

    novo_professor = Professor(
        nome=professor.nome,
        cpf=professor.cpf,
        email=professor.email,
        area_atuacao=professor.area_atuacao,
        status=professor.status
    )

    try:
        db.add(novo_professor)
        db.commit()
        db.refresh(novo_professor)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível cadastrar. CPF ou e-mail já existente."
        )

    return {
        "success": True,
        "message": "Professor cadastrado com sucesso.",
        "data": converter_professor(novo_professor)
    }


@router.get("/")
def listar_professores(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor", "aluno")
    )
):
    professores = db.query(Professor).all()

    return {
        "success": True,
        "data": [
            converter_professor(professor)
            for professor in professores
        ]
    }


@router.get("/{id}")
def buscar_professor(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor", "aluno")
    )
):
    professor = db.query(Professor).filter(
        Professor.id == id
    ).first()

    if not professor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Professor não encontrado."
        )

    return {
        "success": True,
        "data": converter_professor(professor)
    }


@router.put("/{id}")
def atualizar_professor(
    id: int,
    professor: ProfessorCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    professor_existente = db.query(Professor).filter(
        Professor.id == id
    ).first()

    if not professor_existente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Professor não encontrado."
        )

    duplicado = db.query(Professor).filter(
        Professor.id != id,
        (
            (Professor.cpf == professor.cpf) |
            (Professor.email == professor.email)
        )
    ).first()

    if duplicado:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="CPF ou e-mail já cadastrado para outro professor."
        )

    professor_existente.nome = professor.nome
    professor_existente.cpf = professor.cpf
    professor_existente.email = professor.email
    professor_existente.area_atuacao = professor.area_atuacao
    professor_existente.status = professor.status

    try:
        db.commit()
        db.refresh(professor_existente)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar. CPF ou e-mail já existente."
        )

    return {
        "success": True,
        "message": "Professor atualizado com sucesso.",
        "data": converter_professor(professor_existente)
    }


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_professor(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    professor = db.query(Professor).filter(
        Professor.id == id
    ).first()

    if not professor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Professor não encontrado."
        )

    turma_associada = db.query(Turma).filter(
        Turma.id_professor == id
    ).first()

    if turma_associada:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível excluir: existem turmas vinculadas a este professor."
        )

    try:
        db.delete(professor)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível excluir o professor devido a registros vinculados."
        )

    return
