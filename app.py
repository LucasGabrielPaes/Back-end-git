import os
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from database import init_db
from routes import auth_bp, autores_bp, livros_bp

AUTOR_PROJETO = "Lucas Gabriel Paes"


def create_app():
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY", "chave-secreta-biblioteca-uniceub-2026"
    )

    init_db()
    JWTManager(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)

    @app.get("/")
    def index():
        return jsonify({
            "mensagem": "API REST de Biblioteca ativa.",
            "autor": AUTOR_PROJETO,
        }), 200

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"erro": "Recurso não encontrado."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"erro": "Método HTTP não permitido."}), 405

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"erro": "Erro interno do servidor."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)