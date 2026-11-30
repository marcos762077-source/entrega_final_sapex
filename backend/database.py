"""
Conexão com o banco de dados MySQL (residuo_db).
Centraliza a criação de conexões usadas pelas rotas da API.
"""

import os
import mysql.connector
from mysql.connector import pooling

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "residuo_db"),
}

_pool = None


def get_pool():
    """Cria (uma única vez) e retorna o pool de conexões com o MySQL."""
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="residuo_pool",
            pool_size=5,
            **DB_CONFIG,
        )
    return _pool


def get_connection():
    """Retorna uma conexão do pool. Lembre-se de fechar (connection.close())."""
    return get_pool().get_connection()
