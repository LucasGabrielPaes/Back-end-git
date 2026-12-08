import sqlite3
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["POST"])
def cadastro():
    data = request.get_json(silent=True) or {}
    nome = (data.get("nome") or "").strip()
    email = (data.get("email") or "").strip().lower()
    senha = data.get("senha") or ""
    perfil = (data.get("perfil") or "usuario").strip().lower()

    if not nome or not email or not senha:
        return jsonify({"erro": "Campos 'nome', 'email' e 'senha' são obrigatórios."}), 400

    if perfil not in ("usuario", "administrador"):
        return jsonify({"erro": "O campo 'perfil' deve ser 'usuario' ou 'administrador'."}), 400

    senha_hash = generate_password_hash(senha)

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?);",
            (nome, email, senha_hash, perfil),
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()

        return jsonify({
            "mensagem": "Usuário cadastrado com sucesso.",
            "usuario": {
                "id": user_id,
                "nome": nome,
                "email": email,
                "perfil": perfil,
            },
        }), 201
    except sqlite3.IntegrityError:
        return jsonify({"erro": "E-mail já cadastrado."}), 409
    except Exception as exc:
        return jsonify({"erro": f"Erro interno ao cadastrar usuário: {exc}"}), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    senha = data.get("senha") or ""

    if not email or not senha:
        return jsonify({"erro": "Campos 'email' e 'senha' são obrigatórios."}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, email, senha, perfil FROM usuarios WHERE email = ?;", (email,))
    usuario = cursor.fetchone()
    conn.close()

    if not usuario or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Credenciais inválidas."}), 401

    access_token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"], "nome": usuario["nome"]},
    )

    return jsonify({
        "mensagem": "Login realizado com sucesso.",
        "access_token": access_token,
        "perfil": usuario["perfil"],
    }), 200


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    user_id = get_jwt_identity()
    claims = get_jwt()

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, email, perfil FROM usuarios WHERE id = ?;", (user_id,))
    usuario = cursor.fetchone()
    conn.close()

    if not usuario:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify({
        "id": usuario["id"],
        "nome": usuario["nome"],
        "email": usuario["email"],
        "perfil": usuario["perfil"],
        "token_perfil": claims.get("perfil"),
    }), 200