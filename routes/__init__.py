from .auth import auth_bp
from .autores import autores_bp
from .livros import livros_bp

__all__ = ["autores_bp", "livros_bp", "auth_bp"]