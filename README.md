# API REST de Biblioteca — 4ª Menção (Desenvolvimento Back-End)

**Autor:** Lucas Gabriel Paes Landim Sousa

## Estrutura do Projeto

```text
biblioteca_api/
├── app.py
├── database.py
├── biblioteca.db
├── requirements.txt
├── README.md
└── routes/
    ├── __init__.py
    ├── autores.py
    ├── livros.py
    └── auth.py
```

## Instalação e Execução

1. Crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Linux/macOS
   .venv\Scripts\activate      # Windows
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Execute a aplicação (cria `biblioteca.db` e as tabelas automaticamente):
   ```bash
   python app.py
   ```
   A API ficará disponível em `http://127.0.0.1:5000`.

## Cenários de Teste Obrigatórios (Sucesso e Erro)

1. **Cadastrar um autor** (`POST /autores`):
   - Sucesso (`201`): `{"nome": "Machado de Assis", "nacionalidade": "Brasileira"}`
   - Erro (`400`): `{"nacionalidade": "Brasileira"}` (sem `nome`)
2. **Consultar todos os autores** (`GET /autores`):
   - Sucesso (`200`): retorna lista JSON de autores.
3. **Consultar um autor pelo identificador** (`GET /autores/<id>`):
   - Sucesso (`200`): `GET /autores/1`
   - Erro (`404`): `GET /autores/9999`
4. **Atualizar um autor** (`PUT /autores/<id>`):
   - Sucesso (`200`): `PUT /autores/1` com `{"nome": "Machado de Assis", "nacionalidade": "Brasileira (RJ)"}`
   - Erro (`404`): `PUT /autores/9999`
5. **Excluir um autor** (`DELETE /autores/<id>`):
   - Sucesso (`200`): `DELETE /autores/2`
   - Erro (`404`): `DELETE /autores/9999`
6. **Cadastrar um livro relacionado a um autor** (`POST /livros` com token de `administrador`):
   - Sucesso (`201`): `{"titulo": "Dom Casmurro", "ano": 1899, "autor_id": 1}`
   - Erro (`404` ou `400`): `autor_id` inexistente ou ausente
7. **Consultar livros com informações dos autores** (`GET /livros` e `GET /livros/<id>`):
   - Sucesso (`200`): retorna dados do livro com objeto `autor` via `INNER JOIN`.
8. **Atualizar um livro** (`PUT /livros/<id>` com token JWT):
   - Sucesso (`200`): `{"titulo": "Dom Casmurro (Edição Revisada)", "ano": 1900, "autor_id": 1}`
   - Erro (`404`): `PUT /livros/9999`
9. **Excluir um livro** (`DELETE /livros/<id>` com token de `administrador`):
   - Sucesso (`200`): `DELETE /livros/1`
   - Erro (`404`): `DELETE /livros/9999`
10. **Cadastrar um usuário** (`POST /cadastro`):
    - Sucesso (`201`): `{"nome": "Ana", "email": "ana@exemplo.com", "senha": "123", "perfil": "usuario"}`
    - Erro (`409`): repetir o mesmo e-mail já cadastrado.
11. **Realizar login e obter o JWT** (`POST /login`):
    - Sucesso (`200`): retorna `access_token` JWT.
    - Erro (`401`): senha ou e-mail incorreto.
12. **Acessar `/perfil` com token válido** (`GET /perfil` com `Authorization: Bearer <token>`):
    - Sucesso (`200`): retorna dados do usuário autenticado.
13. **Tentar acessar `/perfil` sem token** (`GET /perfil` sem header `Authorization`):
    - Erro (`401`): bloqueado pelo JWT.
14. **Tentar cadastrar um livro como usuário comum** (`POST /livros` com token de `perfil: "usuario"`):
    - Erro (`403`): acesso negado por permissão.
15. **Cadastrar um livro como administrador** (`POST /livros` com token de `perfil: "administrador"`):
    - Sucesso (`201`): livro cadastrado e retornado.
16. **Tentar consultar um registro inexistente** (`GET /autores/9999` e `GET /livros/9999`):
    - Erro (`404`): retorna mensagem de erro em JSON.
