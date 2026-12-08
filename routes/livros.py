from functools import wraps
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, jwt_required

from database import get_connection

livros_bp = Blueprint("livros", __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get("perfil") != "administrador":
            return jsonify({"erro": "Acesso restrito a administradores."}), 403
        return fn(*args, **kwargs)

    return wrapper


BASE_LIVRO_JOIN_QUERY = """
    SELECT
        l.id,
        l.titulo,
        l.ano,
        l.autor_id,
        a.nome AS autor_nome,
        a.nacionalidade AS autor_nacionalidade
    FROM livros l
    INNER JOIN autores a ON l.autor_id = a.id
"""


def _format_livro(row):
    return {
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"],
        },
    }


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"{BASE_LIVRO_JOIN_QUERY} ORDER BY l.id ASC;")
    rows = cursor.fetchall()
    conn.close()

    return jsonify([_format_livro(row) for row in rows]), 200


@livros_bp.route("/livros/<int:livro_id>", methods=["GET"])
def obter_livro(livro_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"{BASE_LIVRO_JOIN_QUERY} WHERE l.id = ?;", (livro_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify(_format_livro(row)), 200


@livros_bp.route("/livros", methods=["POST"])
@admin_required
def criar_livro():
    data = request.get_json(silent=True) or {}
    titulo = (data.get("titulo") or "").strip()
    ano = data.get("ano")
    autor_id = data.get("autor_id")

    if not titulo or autor_id is None:
        return jsonify({"erro": "Campos 'titulo' e 'autor_id' são obrigatórios."}), 400

    try:
        autor_id = int(autor_id)
    except (TypeError, ValueError):
        return jsonify({"erro": "O campo 'autor_id' deve ser um número inteiro."}), 400

    if ano is not None:
        try:
            ano = int(ano)
        except (TypeError, ValueError):
            return jsonify({"erro": "O campo 'ano' deve ser um número inteiro."}), 400

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM autores WHERE id = ?;", (autor_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({"erro": "Autor informado não existe."}), 404

    cursor.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?);",
        (titulo, ano, autor_id),
    )
    conn.commit()
    livro_id = cursor.lastrowid

    cursor.execute(f"{BASE_LIVRO_JOIN_QUERY} WHERE l.id = ?;", (livro_id,))
    row = cursor.fetchone()
    conn.close()

    return jsonify(_format_livro(row)), 201


@livros_bp.route("/livros/<int:livro_id>", methods=["PUT"])
@jwt_required()
def atualizar_livro(livro_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, ano, autor_id FROM livros WHERE id = ?;", (livro_id,))
    existente = cursor.fetchone()

    if not existente:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    data = request.get_json(silent=True) or {}
    titulo = (data.get("titulo") if "titulo" in data else existente["titulo"]) or ""
    titulo = str(titulo).strip()
    ano = data.get("ano") if "ano" in data else existente["ano"]
    autor_id = data.get("autor_id") if "autor_id" in data else existente["autor_id"]

    if not titulo:
        conn.close()
        return jsonify({"erro": "O campo 'titulo' não pode ficar vazio."}), 400

    try:
        autor_id = int(autor_id)
    except (TypeError, ValueError):
        conn.close()
        return jsonify({"erro": "O campo 'autor_id' deve ser um número inteiro."}), 400

    if ano is not None:
        try:
            ano = int(ano)
        except (TypeError, ValueError):
            conn.close()
            return jsonify({"erro": "O campo 'ano' deve ser um número inteiro."}), 400

    cursor.execute("SELECT id FROM autores WHERE id = ?;", (autor_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({"erro": "Autor informado não existe."}), 404

    cursor.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?;",
        (titulo, ano, autor_id, livro_id),
    )
    conn.commit()

    cursor.execute(f"{BASE_LIVRO_JOIN_QUERY} WHERE l.id = ?;", (livro_id,))
    row = cursor.fetchone()
    conn.close()

    return jsonify(_format_livro(row)), 200


@livros_bp.route("/livros/<int:livro_id>", methods=["DELETE"])
@admin_required
def deletar_livro(livro_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM livros WHERE id = ?;", (livro_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    cursor.execute("DELETE FROM livros WHERE id = ?;", (livro_id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Livro excluído com sucesso."}), 200