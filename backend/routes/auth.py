"""
Rotas de autenticação e cadastro de empresas.
POST /api/empresas       -> cadastra uma nova empresa
POST /api/auth/login     -> autentica e devolve um token JWT
"""

import os
import re
from datetime import datetime, timedelta

import jwt
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

from database import get_connection

auth_bp = Blueprint("auth", __name__)

JWT_SECRET = os.getenv("JWT_SECRET", "chave-de-desenvolvimento-trocar-em-producao")


def _cnpj_valido(cnpj: str) -> bool:
    return bool(re.fullmatch(r"\d{14}", cnpj or ""))


def _email_valido(email: str) -> bool:
    return bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email or ""))


@auth_bp.route("/empresas", methods=["POST"])
def cadastrar_empresa():
    dados = request.get_json(silent=True) or {}

    nome = (dados.get("nome_fantasia") or "").strip()
    cnpj = re.sub(r"\D", "", dados.get("cnpj") or "")
    porte = dados.get("porte")
    setor = (dados.get("setor") or "").strip()
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""

    if not nome:
        return jsonify(erro="Informe o nome da empresa."), 400
    if not _cnpj_valido(cnpj):
        return jsonify(erro="CNPJ inválido."), 400
    if porte not in ("mei", "pequeno", "medio", "grande"):
        return jsonify(erro="Selecione um porte válido."), 400
    if not setor:
        return jsonify(erro="Informe o setor de atuação."), 400
    if not _email_valido(email):
        return jsonify(erro="E-mail inválido."), 400
    if len(senha) < 8:
        return jsonify(erro="A senha precisa ter ao menos 8 caracteres."), 400

    senha_hash = generate_password_hash(senha)

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM empresas WHERE cnpj = %s OR email = %s", (cnpj, email)
        )
        if cursor.fetchone():
            return jsonify(erro="Já existe uma empresa cadastrada com esse CNPJ ou e-mail."), 409

        cursor.execute(
            """
            INSERT INTO empresas (nome_fantasia, cnpj, porte, setor, email, senha_hash)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (nome, cnpj, porte, setor, email, senha_hash),
        )
        conn.commit()
        empresa_id = cursor.lastrowid
    finally:
        conn.close()

    token = _gerar_token(empresa_id)
    return jsonify(id=empresa_id, token=token), 201


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True) or {}
    email = (dados.get("email") or "").strip().lower()
    senha = dados.get("senha") or ""

    if not _email_valido(email) or not senha:
        return jsonify(erro="Informe e-mail e senha válidos."), 400

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, senha_hash FROM empresas WHERE email = %s", (email,)
        )
        empresa = cursor.fetchone()
    finally:
        conn.close()

    if not empresa or not check_password_hash(empresa["senha_hash"], senha):
        return jsonify(erro="E-mail ou senha incorretos."), 401

    token = _gerar_token(empresa["id"])
    return jsonify(token=token), 200


def _gerar_token(empresa_id: int) -> str:
    payload = {
        "empresa_id": empresa_id,
        "exp": datetime.utcnow() + timedelta(days=7),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")
