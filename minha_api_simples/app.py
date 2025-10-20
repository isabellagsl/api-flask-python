from flask import Flask, request, jsonify  # Importa as bibliotecas necessárias
from flask_restful import Resource, Api    # Para criar API REST
from sqlalchemy import create_engine, text # Para conectar com banco de dados

# Conecta com o banco de dados SQLite
db_connect = create_engine('sqlite:///exemplo.db')
app = Flask(__name__)  # Cria a aplicação Flask
api = Api(app)         # Cria a API REST

class Users(Resource):
    def get(self):
        conn = db_connect.connect()  # Conecta ao banco
        query = conn.execute(text("SELECT * FROM user"))  # Busca todos os usuários
        # Corrigido: usa fetchall() em vez de query.cursor
        result = [dict(row._mapping) for row in query.fetchall()]
        return jsonify(result)  # Retorna como JSON

    def post(self):
        conn = db_connect.connect()
        
        data = request.get_json()  # Pega dados do JSON enviado
        if not data:
            return {"error": "Dados JSON necessários"}, 400  # Erro se não tiver JSON
            
        name = data['name']   # Pega nome do JSON
        email = data['email'] # Pega email do JSON

        # Insere novo usuário no banco
        conn.execute(
            text("INSERT INTO user (name, email) VALUES (:name, :email)"),
            {"name": name, "email": email}
        )
        conn.commit()  # Salva no banco

        # Busca o último usuário inserido
        query = conn.execute(text('SELECT * FROM user ORDER BY id DESC LIMIT 1'))
        # Corrigido: usa fetchall() em vez de query.cursor
        result = [dict(row._mapping) for row in query.fetchall()]
        return jsonify(result[0]), 201  # Retorna usuário criado
    def put(self):
        conn = db_connect.connect()
        
        data = request.get_json()  # Pega dados do JSON
        if not data:
            return {"error": "Dados JSON necessários"}, 400
            
        user_id = data['id']    # Pega ID do usuário
        name = data['name']     # Pega novo nome
        email = data['email']   # Pega novo email

        # Atualiza usuário no banco
        conn.execute(
            text("UPDATE user SET name = :name, email = :email WHERE id = :id"),
            {"name": name, "email": email, "id": user_id}
        )
        conn.commit()  # Salva mudanças

        # Busca usuário atualizado
        query = conn.execute(text("SELECT * FROM user WHERE id = :id"), {"id": user_id})
        # Corrigido: usa fetchall() em vez de query.cursor
        result = [dict(row._mapping) for row in query.fetchall()]
        return jsonify(result[0])  # Retorna usuário atualizado

class UserById(Resource):
    def delete(self, id):
        conn = db_connect.connect()
        # Deleta usuário pelo ID
        conn.execute(text("DELETE FROM user WHERE id = :id"), {"id": id})
        conn.commit()  # Salva mudança
        return {"status": "success"}  # Retorna confirmação

    def get(self, id):
        conn = db_connect.connect()
        # Busca usuário específico pelo ID
        query = conn.execute(text("SELECT * FROM user WHERE id = :id"), {"id": id})
        # Corrigido: usa fetchall() em vez de query.cursor
        result = [dict(row._mapping) for row in query.fetchall()]
        return jsonify(result[0] if result else {})  # Retorna usuário ou vazio

# Define as rotas da API
api.add_resource(Users, '/users')           # Rota para todos os usuários
api.add_resource(UserById, '/users/<int:id>')  # Rota para usuário específico

if __name__ == '__main__':
    app.run()  # Inicia o servidor

