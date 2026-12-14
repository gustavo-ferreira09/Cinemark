
""" Conexão com o SQLite"""
import os
import sqlite3

# O banco fica sempre na mesma pasta deste arquivo, não importa de onde
# o programa seja executado. Assim os dados permanecem após fechar o sistema.

DB_Catalogo = os.path.join(os.path.dirname
(os.path.abspath(__file__)), "catalogo.db")

def conectar():
    conn = sqlite3.connect(DB_Catalogo)
    conn.row_factory = sqlite3.Row
    return conn


""" Criação das tabelas do banco de dados"""

def criar_tabelas():
    conn = conectar()
    conn.execute(
        """ CREATE TABLE IF NOT EXISTS titulos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT NOT NULL,                 -- Tipo Filme ou Série
            status TEXT NOT NULL,               -- 'Status Assistido' ou 'Quero Assistir'
            nota REAL,                          -- Nota de avaliação do usuário (0 a 10)
            duracao_min INTEGER,                -- minutos (serie: total)
            temporadas INTEGER,                 -- quantidade de temporadas (série)
            episodios INTEGER                   -- quantidade de episódios (série)
        )
        """
    )

    colunas = [c["name"] for c in conn.execute("PRAGMA table_info(titulos)")]

    # Atualiza o nome da coluna antiga sem perder os dados existentes.
    if "duracao_min" not in colunas and "duracao_minutos" in colunas:
        conn.execute("ALTER TABLE titulos RENAME COLUMN duracao_minutos TO duracao_min")

    colunas = [c["name"] for c in conn.execute("PRAGMA table_info(titulos)")]

    for coluna in ("temporadas", "episodios"):
        if coluna not in colunas:
            conn.execute(f"ALTER TABLE titulos ADD COLUMN {coluna} INTEGER")

    conn.execute(
        """ CREATE TABLE IF NOT EXISTS perfil(
            id INTEGER PRIMARY KEY CHECK (id = 1),  -- id fixo para garantir que haja apenas um perfil (usuario unico)
            nome TEXT NOT NULL,
            foto TEXT,                              -- Caminho para a foto do perfil
            cor_destaque TEXT,                      -- Cor de destaque do perfil
            membro_desde TEXT                       -- Data de criação do perfil, ex: 2026-12-01
        )
        """
    )

    colunas_perfil = [c["name"] for c in conn.execute("PRAGMA table_info(perfil)")]
    if "membro_desde" not in colunas_perfil:
            conn.execute(f"ALTER TABLE perfil ADD COLUMN membro_desde TEXT")

    conn.execute(
         " INSERT OR IGNORE INTO perfil (id, nome, foto, cor_destaque, membro_desde)"
         " VALUES (1, 'Usuário', NULL, '#1f6aa5', date('now'))"
    )

    conn.execute("UPDATE perfil SET membro_desde = date('now') WHERE membro_desde IS NULL")
    conn.commit()
    conn.close()

