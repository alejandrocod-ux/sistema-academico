
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.schemas.turma import TurmaCreate
from app.api.routes.auth import obter_usuario_atual
from app.database.connection import get_db
from app.models.turma import Turma
from app.models.disciplina import Disciplina
from app.models.professor import Professor
from app.models.matricula import Matricula


router = APIRouter(
    prefix="/turmas",
    tags=["Turmas"]
)


def converter_turma(turma):
    return {
        "id": turma.id,
        "codigo": turma.codigo,
        "id_disciplina": turma.id_disciplina,
        "id_professor": turma.id_professor,
        "periodo_letivo": turma.periodo_letivo,
        "horario": turma.horario,
        "status": turma.status
    }


@router.post("/", status_code=201)
def cadastrar_turma(
    turma: TurmaCreate,
    db: Session = Depends(get_db),
    usuario=Depends(obter_usuario_atual)
):
    disciplina = db.query(Disciplina).filter(
        Disciplina.id == turma.id_disciplina
    ).first()

    if not disciplina:
        raise HTTPException(
            status_code=404,
            detail="Disciplina não encontrada."
        )

    professor = db.query(Professor).filter(
        Professor.id == turma.id_professor
    ).first()

    if not professor:
        raise HTTPException(
            status_code=404,
            detail="Professor não encontrado."
        )

    nova_turma = Turma(**turma.model_dump())

    try:
        db.add(nova_turma)
        db.commit()
        db.refresh(nova_turma)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível cadastrar a turma."
        )

    return {
        "success": True,
        "message": "Turma cadastrada com sucesso.",
        "data": converter_turma(nova_turma)
    }


@router.get("/")
def listar_turmas(
    db: Session = Depends(get_db),
    usuario=Depends(obter_usuario_atual)
):
    turmas = db.query(Turma).all()

    return {
        "success": True,
        "data": [converter_turma(turma) for turma in turmas]
    }


@router.get("/{id}")
def buscar_turma(
    id: int,
    db: Session = Depends(get_db),
    usuario=Depends(obter_usuario_atual)
):
    turma = db.query(Turma).filter(Turma.id == id).first()

    if not turma:
        raise HTTPException(
            status_code=404,
            detail="Turma não encontrada."
        )

    return {
        "success": True,
        "data": converter_turma(turma)
    }


@router.put("/{id}")
def atualizar_turma(
    id: int,
    turma: TurmaCreate,
    db: Session = Depends(get_db),
    usuario=Depends(obter_usuario_atual)
):
    turma_existente = db.query(Turma).filter(
        Turma.id == id
    ).first()

    if not turma_existente:
        raise HTTPException(
            status_code=404,
            detail="Turma não encontrada."
        )

    disciplina = db.query(Disciplina).filter(
        Disciplina.id == turma.id_disciplina
    ).first()

    if not disciplina:
        raise HTTPException(
            status_code=404,
            detail="Disciplina não encontrada."
        )

    professor = db.query(Professor).filter(
        Professor.id == turma.id_professor
    ).first()

    if not professor:
        raise HTTPException(
            status_code=404,
            detail="Professor não encontrado."
        )

    for campo, valor in turma.model_dump().items():
        setattr(turma_existente, campo, valor)

    try:
        db.commit()
        db.refresh(turma_existente)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível atualizar a turma."
        )

    return {
        "success": True,
        "message": "Turma atualizada com sucesso.",
        "data": converter_turma(turma_existente)
    }


@router.delete("/{id}", status_code=204)
def excluir_turma(
    id: int,
    db: Session = Depends(get_db),
    usuario=Depends(obter_usuario_atual)
):
    turma = db.query(Turma).filter(Turma.id == id).first()

    if not turma:
        raise HTTPException(
            status_code=404,
            detail="Turma não encontrada."
        )

    matricula_existente = db.query(Matricula).filter(
        Matricula.id_turma == id
    ).first()

    if matricula_existente:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir uma turma que possui matrículas vinculadas."
        )

    db.delete(turma)
    db.commit()

    return
