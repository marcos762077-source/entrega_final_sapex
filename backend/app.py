"""
Resíduo — API do back-end (Flask + MySQL)

Como executar:
    cd backend
    python -m venv venv && source venv/bin/activate   # (Windows: venv\\Scripts\\activate)
    pip install -r requirements.txt
    cp .env.example .env      # ajuste as credenciais do MySQL
    mysql -u root -p < ../database/schema.sql
    python app.py

A API sobe em http://localhost:5000 e o front-end estático (pasta /frontend)
consome as rotas em http://localhost:5000/api/*.
"""

import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS

load_dotenv()

from routes.auth import auth_bp
from routes.consumos import consumos_bp
from routes.metas import metas_bp
from routes.recomendacoes import recomendacoes_bp
from routes.ia import ia_bp


def create_app():
    app = Flask(__name__)
    CORS(app)  # permite chamadas do front-end servido separadamente

    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(consumos_bp, url_prefix="/api")
    app.register_blueprint(metas_bp, url_prefix="/api")
    app.register_blueprint(recomendacoes_bp, url_prefix="/api")
    app.register_blueprint(ia_bp, url_prefix="/api")

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify(status="ok", servico="residuo-api"), 200

    return app


app = create_app()

if __name__ == "__main__":
    porta = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=porta, debug=True)
