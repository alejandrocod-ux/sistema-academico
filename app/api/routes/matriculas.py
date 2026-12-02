
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas.matricula import MatriculaCreate
from app.api.routes.auth import exigir_perfis
from app.database.connection import get_db
from app.models.usuario import Usuario
from app.models.matricula import Matricula
from app.models.aluno import Aluno
from app.models.turma import Turma


router = APIRouter(
    prefix="/matriculas",
    tags=["Matrículas"]
)


def converter_matricula(matricula):
    return {
        "id": matricula.id,
        "id_aluno": matricula.id_aluno,
        "id_turma": matricula.id_turma,
        "data_matricula": (
            matricula.data_matricula.isoformat()
            if matricula.data_matricula
            else None
        ),
        "status": matricula.status
    }


@router.post("/", status_code=status.HTTP_201_CREATED)
def cadastrar_matricula(
    matricula: MatriculaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    aluno = db.query(Aluno).filter(
        Aluno.id == matricula.id_aluno
    ).first()

    if not aluno:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aluno não encontrado."
        )

    turma = db.query(Turma).filter(
        Turma.id == matricula.id_turma
    ).first()

    if not turma:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Turma não encontrada."
        )

    nova_matricula = Matricula(**matricula.model_dump())

    try:
        db.add(nova_matricula)
        db.commit()
        db.refresh(nova_matricula)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível realizar a matrícula."
        )

    return {
        "success": True,
        "message": "Matrícula realizada com sucesso.",
        "data": converter_matricula(nova_matricula)
    }


@router.get("/")
def listar_matriculas(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor")
    )
):
    matriculas = db.query(Matricula).order_by(
        Matricula.id
    ).all()

    return {
        "success": True,
        "data": [
            converter_matricula(matricula)
            for matricula in matriculas
        ]
    }


@router.get("/{id}")
def buscar_matricula(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor")
    )
):
    matricula = db.query(Matricula).filter(
        Matricula.id == id
    ).first()

    if not matricula:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matrícula não encontrada."
        )

    return {
        "success": True,
        "data": converter_matricula(matricula)
    }


@router.put("/{id}")
def atualizar_matricula(
    id: int,
    matricula: MatriculaCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    matricula_existente = db.query(Matricula).filter(
        Matricula.id == id
    ).first()

    if not matricula_existente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matrícula não encontrada."
        )

    aluno = db.query(Aluno).filter(
        Aluno.id == matricula.id_aluno
    ).first()

    if not aluno:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aluno não encontrado."
        )

    turma = db.query(Turma).filter(
        Turma.id == matricula.id_turma
    ).first()

    if not turma:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Turma não encontrada."
        )

    for campo, valor in matricula.model_dump().items():
        setattr(matricula_existente, campo, valor)

    try:
        db.commit()
        db.refresh(matricula_existente)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível atualizar a matrícula."
        )

    return {
        "success": True,
        "message": "Matrícula atualizada com sucesso.",
        "data": converter_matricula(matricula_existente)
    }


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_matricula(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    matricula = db.query(Matricula).filter(
        Matricula.id == id
    ).first()

    if not matricula:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Matrícula não encontrada."
        )

    try:
        db.delete(matricula)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não foi possível excluir a matrícula."
        )

    return
