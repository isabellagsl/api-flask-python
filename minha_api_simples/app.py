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
