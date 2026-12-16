"""Conexão e estrutura do banco SQLite do CineMark."""
import os
import sqlite3

# Caminho do banco de dados: fica na mesma pasta deste arquivo.
DB_Catalogo = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "catalogo.db"
)


def conectar():
    """Abre uma conexão com o banco de dados."""
    conn = sqlite3.connect(DB_Catalogo)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas pelo nome.
    conn.execute("PRAGMA foreign_keys = ON")  # Ativa a validação de chaves estrangeiras.
    return conn


def criar_tabelas():
    """Cria as tabelas necessárias e atualiza bancos de versões anteriores."""
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS titulos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,    -- Identificador interno do título.
                api_id TEXT UNIQUE,                      -- Identificador do filme/série na API TMDB.
                nome TEXT NOT NULL,                      -- Nome do filme ou da série.
                tipo TEXT NOT NULL                       -- Tipo do título: filme ou serie.
                    CHECK(tipo IN ('filme', 'serie')),
                status TEXT NOT NULL DEFAULT 'quero assistir' -- Situação escolhida pelo usuário.
                    CHECK(status IN ('assistido', 'quero assistir')),
                nota REAL,                               -- Nota de avaliação do usuário (0 a 10).
                duracao_min INTEGER,                     -- Duração do filme em minutos.
                temporadas INTEGER,                      -- Quantidade de temporadas (séries).
                episodios INTEGER,                       -- Quantidade de episódios (séries).
                ano TEXT,                                -- Ano de lançamento.
                genero TEXT,                             -- Gênero principal do título.
                poster TEXT                              -- Caminho local da imagem do pôster.
            )
        """)

        # Lê as colunas existentes para permitir atualização de bancos antigos.
        colunas = {
            coluna["name"]
            for coluna in conn.execute("PRAGMA table_info(titulos)")
        }

        # Adiciona colunas novas sem apagar os dados já cadastrados.
        migracoes = {
            "api_id": "TEXT",          # ID correspondente na API TMDB.
            "ano": "TEXT",             # Ano de lançamento.
            "genero": "TEXT",          # Gênero do título.
            "poster": "TEXT",          # Caminho do pôster.
            "temporadas": "INTEGER",   # Total de temporadas.
            "episodios": "INTEGER",    # Total de episódios.
            "duracao_min": "INTEGER",  # Duração em minutos.
        }

        for nome_coluna, definicao in migracoes.items():
            if nome_coluna not in colunas:
                # Mantém compatibilidade com a antiga coluna duracao_minutos.
                if nome_coluna == "duracao_min" and "duracao_minutos" in colunas:
                    conn.execute(
                        "ALTER TABLE titulos "
                        "RENAME COLUMN duracao_minutos TO duracao_min"
                    )
                else:
                    conn.execute(
                        f"ALTER TABLE titulos ADD COLUMN {nome_coluna} {definicao}"
                    )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS perfil (
                id INTEGER PRIMARY KEY CHECK (id = 1), -- ID fixo: existe apenas um perfil.
                nome TEXT NOT NULL,                    -- Nome exibido no perfil.
                foto TEXT,                             -- Caminho da foto do perfil.
                cor_destaque TEXT,                     -- Cor de destaque em hexadecimal.
                membro_desde TEXT                      -- Data de criação do perfil.
            )
        """)

        # Verifica se o banco já possui todas as colunas do perfil.
        colunas_perfil = {
            coluna["name"]
            for coluna in conn.execute("PRAGMA table_info(perfil)")
        }

        # Adiciona campos do perfil em bancos criados por versões anteriores.
        migracoes_perfil = {
            "foto": "TEXT",           # Caminho da imagem do perfil.
            "cor_destaque": "TEXT",   # Cor escolhida pelo usuário.
            "membro_desde": "TEXT",   # Data em que o perfil foi criado.
        }

        for nome_coluna, definicao in migracoes_perfil.items():
            if nome_coluna not in colunas_perfil:
                conn.execute(
                    f"ALTER TABLE perfil ADD COLUMN {nome_coluna} {definicao}"
                )

        # Cria o perfil padrão somente se ele ainda não existir.
        conn.execute("""
            INSERT OR IGNORE INTO perfil
                (id, nome, foto, cor_destaque, membro_desde)
            VALUES
                (1, 'Usuário', NULL, '#1f6aa5', date('now'))
        """)

        # Preenche a data caso o perfil antigo ainda não tenha essa informação.
        conn.execute("""
            UPDATE perfil
            SET membro_desde = date('now')
            WHERE membro_desde IS NULL
        """)
