
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.api.routes.auth import exigir_perfis
from app.models.usuario import Usuario
from app.schemas.aluno import AlunoCreate
from app.database.connection import get_db
from app.models.aluno import Aluno
from app.models.matricula import Matricula


router = APIRouter(
    prefix="/alunos",
    tags=["Alunos"]
)


def converter_aluno(aluno):
    return {
        "id": aluno.id,
        "nome": aluno.nome,
        "cpf": aluno.cpf,
        "email": aluno.email,
        "matricula": aluno.matricula,
        "data_nascimento": aluno.data_nascimento,
        "status": aluno.status
    }


@router.post("/", status_code=201)
def cadastrar_aluno(
    aluno: AlunoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    novo_aluno = Aluno(
        nome=aluno.nome,
        cpf=aluno.cpf,
        email=aluno.email,
        matricula=aluno.matricula,
        data_nascimento=aluno.data_nascimento,
        status=aluno.status
    )

    try:
        db.add(novo_aluno)
        db.commit()
        db.refresh(novo_aluno)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível cadastrar o aluno. Verifique se CPF, e-mail ou matrícula já estão cadastrados."
        )

    return {
        "success": True,
        "message": "Aluno cadastrado com sucesso.",
        "data": converter_aluno(novo_aluno)
    }


@router.get("/")
def listar_alunos(
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor")
    )
):
    alunos = db.query(Aluno).all()

    return {
        "success": True,
        "data": [converter_aluno(aluno) for aluno in alunos]
    }


@router.get("/{id}")
def buscar_aluno(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(
        exigir_perfis("administrador", "professor")
    )
):
    aluno = db.query(Aluno).filter(Aluno.id == id).first()

    if not aluno:
        raise HTTPException(
            status_code=404,
            detail="Aluno não encontrado."
        )

    return {
        "success": True,
        "data": converter_aluno(aluno)
    }


@router.put("/{id}")
def atualizar_aluno(
    id: int,
    aluno: AlunoCreate,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    aluno_existente = db.query(Aluno).filter(
        Aluno.id == id
    ).first()

    if not aluno_existente:
        raise HTTPException(
            status_code=404,
            detail="Aluno não encontrado."
        )

    aluno_existente.nome = aluno.nome
    aluno_existente.cpf = aluno.cpf
    aluno_existente.email = aluno.email
    aluno_existente.matricula = aluno.matricula
    aluno_existente.data_nascimento = aluno.data_nascimento
    aluno_existente.status = aluno.status

    try:
        db.commit()
        db.refresh(aluno_existente)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível atualizar o aluno. Verifique se CPF, e-mail ou matrícula já estão cadastrados."
        )

    return {
        "success": True,
        "message": "Aluno atualizado com sucesso.",
        "data": converter_aluno(aluno_existente)
    }


@router.delete("/{id}", status_code=204)
def excluir_aluno(
    id: int,
    db: Session = Depends(get_db),
    usuario: Usuario = Depends(exigir_perfis("administrador"))
):
    aluno = db.query(Aluno).filter(Aluno.id == id).first()

    if not aluno:
        raise HTTPException(
            status_code=404,
            detail="Aluno não encontrado."
        )

    matricula_existente = db.query(Matricula).filter(
        Matricula.id_aluno == id
    ).first()

    if matricula_existente:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir um aluno que possui matrículas vinculadas."
        )

    db.delete(aluno)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Não foi possível excluir o aluno devido a registros vinculados."
        )

    return
