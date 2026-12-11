
"""Funções de lógica do catálogo de filmes e series.

Nenhuma função usa print() ou input(): só recebe parâmetros e retorna dados,
para a interface (customtkinter) chamar e mostrar como quiser.
"""
import re

from database import conectar, criar_tabelas

TIPOS = ("filme", "serie")
STATUS = ("assistido", "quero assistir")

# garante que as tabelas existem assim que o módulo é importado
criar_tabelas()


# ---------------------------------------------------------------- validação
def validar_titulo(nome, tipo, status, nota=None, duracao_min=None,
                   temporadas=None, episodios=None, id_titulo=None):
    """Retorna uma mensagem de erro (str) ou None se estiver tudo certo.

    A interface pode chamar isso para mostrar o motivo ao usuário.
    temporadas e episodios só valem para séries (em filme são ignorados).
    id_titulo: informe ao editar, para o título não ser comparado com ele mesmo
    na checagem de repetidos.
    """
    if not nome or not str(nome).strip():
        return "O nome não pode ficar vazio."
    if tipo not in TIPOS:
        return f"Tipo inválido. Use: {', '.join(TIPOS)}."
    if status not in STATUS:
        return f"Status inválido. Use: {', '.join(STATUS)}."
    if nota is not None:
        if not isinstance(nota, (int, float)) or not 0 <= nota <= 10:
            return "A nota deve ser um número de 0 a 10."
    if duracao_min is not None:
        if not isinstance(duracao_min, int) or duracao_min < 0:
            return "A duração deve ser um número inteiro de minutos (0 ou mais)."
    if tipo == "serie":
        if temporadas is not None:
            if not isinstance(temporadas, int) or temporadas < 1:
                return "Temporadas deve ser um número inteiro de 1 ou mais."
        if episodios is not None:
            if not isinstance(episodios, int) or episodios < 1:
                return "Episódios deve ser um número inteiro de 1 ou mais."

    # não permite o mesmo nome duas vezes no mesmo tipo
    conn = conectar()
    repetido = conn.execute(
        "SELECT id FROM titulos WHERE nome = ? COLLATE NOCASE AND tipo = ? AND id IS NOT ?",
        (nome.strip(), tipo, id_titulo),
    ).fetchone()
    conn.close()
    if repetido:
        return "Já existe um título com esse nome e tipo."
    return None


def _so_serie(tipo, temporadas, episodios):
    """Filme não tem temporadas/episódios: guarda None."""
    if tipo != "serie":
        return None, None
    return temporadas, episodios


# -------------------------------------------------------------------- CRUD
def adicionar_titulo(nome, tipo, status, nota=None, duracao_min=None,
                     temporadas=None, episodios=None):
    """Cadastra um filme ou serie. Retorna o id criado, ou None se inválido."""
    if validar_titulo(nome, tipo, status, nota, duracao_min, temporadas, episodios):
        return None
    temporadas, episodios = _so_serie(tipo, temporadas, episodios)
    conn = conectar()
    cur = conn.execute(
        "INSERT INTO titulos (nome, tipo, status, nota, duracao_min, temporadas, episodios) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (nome.strip(), tipo, status, nota, duracao_min, temporadas, episodios),
    )
    conn.commit()
    novo_id = cur.lastrowid
    conn.close()
    return novo_id


def listar_titulos():
    """Retorna todos os títulos como lista de dicionários."""
    conn = conectar()
    linhas = conn.execute("SELECT * FROM titulos ORDER BY nome COLLATE NOCASE").fetchall()
    conn.close()
    return [dict(l) for l in linhas]


def obter_titulo(id_titulo):
    """Retorna um título pelo id (dicionário), ou None se não existir.

    Útil para a tela de detalhes e para preencher o formulário de edição.
    """
    conn = conectar()
    linha = conn.execute("SELECT * FROM titulos WHERE id = ?", (id_titulo,)).fetchone()
    conn.close()
    return dict(linha) if linha else None


def pesquisar_titulo(texto):
    """Procura títulos cujo nome contenha o texto (sem diferenciar maiúsculas)."""
    conn = conectar()
    linhas = conn.execute(
        "SELECT * FROM titulos WHERE nome LIKE ? ORDER BY nome COLLATE NOCASE",
        (f"%{texto.strip()}%",),
    ).fetchall()
    conn.close()
    return [dict(l) for l in linhas]


def filtrar_titulos(tipo=None, status=None):
    """Filtra por tipo e/ou status. Filtro None é ignorado."""
    condicoes = []
    params = []
    if tipo:
        condicoes.append("tipo = ?")
        params.append(tipo)
    if status:
        condicoes.append("status = ?")
        params.append(status)

    sql = "SELECT * FROM titulos"
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)
    sql += " ORDER BY nome COLLATE NOCASE"

    conn = conectar()
    linhas = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(l) for l in linhas]


def editar_titulo(id_titulo, nome, tipo, status, nota=None, duracao_min=None,
                  temporadas=None, episodios=None):
    """Altera todas as informações de um título. Retorna True se alterou."""
    if validar_titulo(nome, tipo, status, nota, duracao_min, temporadas, episodios, id_titulo):
        return False
    temporadas, episodios = _so_serie(tipo, temporadas, episodios)
    conn = conectar()
    cur = conn.execute(
        "UPDATE titulos SET nome = ?, tipo = ?, status = ?, nota = ?, duracao_min = ?, "
        "temporadas = ?, episodios = ? WHERE id = ?",
        (nome.strip(), tipo, status, nota, duracao_min, temporadas, episodios, id_titulo),
    )
    conn.commit()
    alterou = cur.rowcount > 0
    conn.close()
    return alterou


def excluir_titulo(id_titulo):
    """Remove um título. Retorna True se existia e foi removido."""
    conn = conectar()
    cur = conn.execute("DELETE FROM titulos WHERE id = ?", (id_titulo,))
    conn.commit()
    removeu = cur.rowcount > 0
    conn.close()
    return removeu


def alterar_status(id_titulo, novo_status=None):
    """Muda o status de um título.

    Se novo_status for None, alterna entre 'assistido' e 'quero assistir'.
    Retorna True se alterou.
    """
    conn = conectar()
    linha = conn.execute("SELECT status FROM titulos WHERE id = ?", (id_titulo,)).fetchone()
    if linha is None:
        conn.close()
        return False

    if novo_status is None:
        novo_status = "quero assistir" if linha["status"] == "assistido" else "assistido"
    if novo_status not in STATUS:
        conn.close()
        return False

    conn.execute("UPDATE titulos SET status = ? WHERE id = ?", (novo_status, id_titulo))
    conn.commit()
    conn.close()
    return True


# ------------------------------------------------------------------ perfil
def obter_perfil():
    """Retorna o perfil como dicionário: {'nome', 'foto', 'cor_destaque'}."""
    conn = conectar()
    linha = conn.execute("SELECT nome, foto, cor_destaque, membro_desde FROM perfil WHERE id = 1").fetchone()
    conn.close()
    return dict(linha)


def editar_perfil(nome=None, foto=None, cor_destaque=None):
    """Altera só os campos informados. Retorna True se salvou, False se inválido.

    foto: caminho do arquivo da imagem. cor_destaque: hex, ex '#1f6aa5'.
    """
    campos = []
    params = []

    if nome is not None:
        if not nome.strip():
            return False
        campos.append("nome = ?")
        params.append(nome.strip())
    if foto is not None:
        campos.append("foto = ?")
        params.append(foto)
    if cor_destaque is not None:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor_destaque):
            return False
        campos.append("cor_destaque = ?")
        params.append(cor_destaque)

    if not campos:
        return False

    conn = conectar()
    conn.execute(f"UPDATE perfil SET {', '.join(campos)} WHERE id = 1", params)
    conn.commit()
    conn.close()
    return True


# ------------------------------------------------------------ estatísticas
def calcular_estatisticas():
    """Retorna um dicionário com os números do catálogo.

    horas: soma da duração dos títulos assistidos, em horas.
    nota_media: média das notas dos assistidos (None se não houver nenhuma).
    """
    conn = conectar()
    r = conn.execute("""
        SELECT
            COUNT(*)                                              AS total,
            SUM(tipo = 'filme')                                   AS filmes,
            SUM(tipo = 'serie')                                   AS series,
            SUM(tipo = 'filme' AND status = 'assistido')          AS filmes_assistidos,
            SUM(tipo = 'serie' AND status = 'assistido')          AS series_assistidas,
            SUM(status = 'assistido')                             AS assistidos,
            SUM(status = 'quero assistir')                        AS quero_assistir,
            SUM(CASE WHEN status = 'assistido'
                     THEN COALESCE(duracao_min, 0) END)           AS minutos,
            AVG(CASE WHEN status = 'assistido' THEN nota END)     AS nota_media
        FROM titulos
    """).fetchone()
    conn.close()

    return {
        "total": r["total"] or 0,
        "filmes": r["filmes"] or 0,
        "series": r["series"] or 0,
        "filmes_assistidos": r["filmes_assistidos"] or 0,
        "series_assistidas": r["series_assistidas"] or 0,
        "assistidos": r["assistidos"] or 0,
        "quero_assistir": r["quero_assistir"] or 0,
        "horas": round((r["minutos"] or 0) / 60, 1),
        "nota_media": round(r["nota_media"], 1) if r["nota_media"] is not None else None,
    }


