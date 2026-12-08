from flask import Blueprint, jsonify, request
from database import get_connection

autores_bp = Blueprint("autores", __name__)


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, nacionalidade FROM autores ORDER BY id ASC;")
    rows = cursor.fetchall()
    conn.close()

    return jsonify([dict(row) for row in rows]), 200


@autores_bp.route("/autores/<int:autor_id>", methods=["GET"])
def obter_autor(autor_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, nacionalidade FROM autores WHERE id = ?;", (autor_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify(dict(row)), 200


@autores_bp.route("/autores", methods=["POST"])
def criar_autor():
    data = request.get_json(silent=True) or {}
    nome = (data.get("nome") or "").strip()
    nacionalidade = data.get("nacionalidade")
    if nacionalidade is not None:
        nacionalidade = str(nacionalidade).strip() or None

    if not nome:
        return jsonify({"erro": "O campo 'nome' é obrigatório."}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?);",
        (nome, nacionalidade),
    )
    conn.commit()
    autor_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": autor_id,
        "nome": nome,
        "nacionalidade": nacionalidade,
    }), 201


@autores_bp.route("/autores/<int:autor_id>", methods=["PUT"])
def atualizar_autor(autor_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, nacionalidade FROM autores WHERE id = ?;", (autor_id,))
    existente = cursor.fetchone()

    if not existente:
        conn.close()
        return jsonify({"erro": "Autor não encontrado."}), 404

    data = request.get_json(silent=True) or {}
    nome = (data.get("nome") if "nome" in data else existente["nome"]) or ""
    nome = str(nome).strip()
    nacionalidade = data.get("nacionalidade") if "nacionalidade" in data else existente["nacionalidade"]
    if nacionalidade is not None:
        nacionalidade = str(nacionalidade).strip() or None

    if not nome:
        conn.close()
        return jsonify({"erro": "O campo 'nome' não pode ficar vazio."}), 400

    cursor.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?;",
        (nome, nacionalidade, autor_id),
    )
    conn.commit()
    conn.close()

    return jsonify({
        "id": autor_id,
        "nome": nome,
        "nacionalidade": nacionalidade,
    }), 200


@autores_bp.route("/autores/<int:autor_id>", methods=["DELETE"])
def deletar_autor(autor_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM autores WHERE id = ?;", (autor_id,))
    existente = cursor.fetchone()

    if not existente:
        conn.close()
        return jsonify({"erro": "Autor não encontrado."}), 404

    cursor.execute("DELETE FROM autores WHERE id = ?;", (autor_id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Autor excluído com sucesso."}), 200