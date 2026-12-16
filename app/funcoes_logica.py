
"""Funções de lógica do catálogo de filmes e series.

Nenhuma função usa print() ou input(): só recebe parâmetros e retorna dados,
para a interface (customtkinter) chamar e mostrar como quiser.
"""
"""Regras e operações do catálogo CineMark, usando SQLite."""

import json
import os
import re
from database import conectar, criar_tabelas

TIPOS = ("filme", "serie")
STATUS = ("assistido", "quero assistir")
criar_tabelas()


def normalizar_tipo(tipo):
    valor = str(tipo or "").strip().lower()
    if valor in ("filme", "movie"):
        return "filme"
    if valor in ("série", "serie", "tv"):
        return "serie"
    return valor


def normalizar_status(status):
    valor = str(status or "").strip().lower()
    if valor in ("assistido", "assistidos"):
        return "assistido"
    if valor in ("quero assistir", "não assistido", "nao assistido",
                 "não assistidos", "nao assistidos"):
        return "quero assistir"
    return valor


def status_interface(status):
    return "Assistidos" if normalizar_status(status) == "assistido" else "Não Assistidos"


def tipo_interface(tipo):
    return "Série" if normalizar_tipo(tipo) == "serie" else "Filme"


def _para_interface(linha):
    d = dict(linha)
    d["id_local"] = d["id"]
    d["id"] = d.get("api_id") or str(d["id"])
    d["titulo"] = d.pop("nome")
    d["tipo"] = tipo_interface(d["tipo"])
    d["status"] = status_interface(d["status"])
    d["ano"] = d.get("ano") or "----"
    d["genero"] = d.get("genero") or "Outros"
    d["poster"] = d.get("poster") or ""
    return d


def validar_titulo(nome, tipo, status, nota=None, duracao_min=None,
                   temporadas=None, episodios=None, id_titulo=None):
    nome = str(nome or "").strip()
    tipo, status = normalizar_tipo(tipo), normalizar_status(status)
    if not nome:
        return "O nome não pode ficar vazio."
    if tipo not in TIPOS:
        return "Tipo inválido. Escolha Filme ou Série."
    if status not in STATUS:
        return "Status inválido. Escolha Assistido ou Quero assistir."
    if nota is not None and (not isinstance(nota, (int, float)) or not 0 <= nota <= 10):
        return "A nota deve ser um número de 0 a 10."
    if duracao_min is not None and (not isinstance(duracao_min, int) or duracao_min < 0):
        return "A duração deve ser um número inteiro de minutos (0 ou mais)."
    if tipo == "serie":
        if temporadas is not None and (not isinstance(temporadas, int) or temporadas < 1):
            return "Temporadas deve ser um número inteiro de 1 ou mais."
        if episodios is not None and (not isinstance(episodios, int) or episodios < 1):
            return "Episódios deve ser um número inteiro de 1 ou mais."
    with conectar() as conn:
        repetido = conn.execute(
            "SELECT id FROM titulos WHERE nome = ? COLLATE NOCASE AND tipo = ? AND id != COALESCE(?, -1)",
            (nome, tipo, id_titulo)
        ).fetchone()
    if repetido:
        return "Já existe um título com esse nome e tipo."
    return None


def adicionar_titulo(nome, tipo, status, nota=None, duracao_min=None,
                     temporadas=None, episodios=None, ano=None, genero=None,
                     poster=None, api_id=None):
    tipo, status = normalizar_tipo(tipo), normalizar_status(status)
    erro = validar_titulo(nome, tipo, status, nota, duracao_min, temporadas, episodios)
    if erro:
        return None
    with conectar() as conn:
        cur = conn.execute("""
            INSERT INTO titulos
            (api_id, nome, tipo, status, nota, duracao_min, temporadas, episodios, ano, genero, poster)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (api_id, nome.strip(), tipo, status, nota, duracao_min,
              temporadas if tipo == "serie" else None,
              episodios if tipo == "serie" else None, ano, genero, poster))
        return cur.lastrowid


def salvar_titulo_api(filme):
    """Insere ou atualiza dados da TMDB sem sobrescrever status escolhido pelo usuário."""
    api_id = str(filme.get("id") or "").strip()
    if not api_id:
        return None
    nome = str(filme.get("titulo") or "").strip()
    tipo = normalizar_tipo(filme.get("tipo"))
    if not nome or tipo not in TIPOS:
        return None
    status = normalizar_status(filme.get("status", "quero assistir"))
    with conectar() as conn:
        existente = conn.execute("SELECT id, status FROM titulos WHERE api_id = ?", (api_id,)).fetchone()
        if existente:
            conn.execute("""
                UPDATE titulos SET nome=?, tipo=?, ano=?, genero=?, poster=? WHERE api_id=?
            """, (nome, tipo, filme.get("ano"), filme.get("genero"),
                  filme.get("poster") or "", api_id))
            return existente["id"]
        cur = conn.execute("""
            INSERT INTO titulos (api_id, nome, tipo, status, ano, genero, poster)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (api_id, nome, tipo, status, filme.get("ano"), filme.get("genero"),
              filme.get("poster") or ""))
        return cur.lastrowid


def listar_titulos():
    with conectar() as conn:
        linhas = conn.execute("SELECT * FROM titulos ORDER BY nome COLLATE NOCASE").fetchall()
    return [_para_interface(l) for l in linhas]


def obter_titulo(id_titulo):
    with conectar() as conn:
        linha = conn.execute("SELECT * FROM titulos WHERE id=? OR api_id=?", (id_titulo, str(id_titulo))).fetchone()
    return _para_interface(linha) if linha else None


def pesquisar_titulo(texto):
    termo = f"%{str(texto or '').strip()}%"
    with conectar() as conn:
        linhas = conn.execute(
            "SELECT * FROM titulos WHERE nome LIKE ? COLLATE NOCASE ORDER BY nome COLLATE NOCASE",
            (termo,)
        ).fetchall()
    return [_para_interface(l) for l in linhas]


def filtrar_titulos(tipo=None, status=None, genero=None):
    condicoes, params = [], []
    if tipo and tipo not in ("Todos", "Todos os Tipos"):
        condicoes.append("tipo = ?")
        params.append(normalizar_tipo(tipo))
    if status and status not in ("Todos", "Todos os Status"):
        condicoes.append("status = ?")
        params.append(normalizar_status(status))
    if genero and genero != "Todos os Gêneros":
        condicoes.append("genero = ?")
        params.append(genero)
    sql = "SELECT * FROM titulos"
    if condicoes:
        sql += " WHERE " + " AND ".join(condicoes)
    sql += " ORDER BY nome COLLATE NOCASE"
    with conectar() as conn:
        linhas = conn.execute(sql, params).fetchall()
    return [_para_interface(l) for l in linhas]


def editar_titulo(id_titulo, nome, tipo, status, nota=None, duracao_min=None,
                  temporadas=None, episodios=None, ano=None, genero=None, poster=None):
    tipo, status = normalizar_tipo(tipo), normalizar_status(status)
    with conectar() as conn:
        linha = conn.execute("SELECT id FROM titulos WHERE id=? OR api_id=?", (id_titulo, str(id_titulo))).fetchone()
        if not linha:
            return False
        id_local = linha["id"]
    erro = validar_titulo(nome, tipo, status, nota, duracao_min, temporadas,
                          episodios, id_local)
    if erro:
        return False
    with conectar() as conn:
        cur = conn.execute("""
            UPDATE titulos SET nome=?, tipo=?, status=?, nota=?, duracao_min=?,
                temporadas=?, episodios=?, ano=?, genero=?, poster=? WHERE id=?
        """, (nome.strip(), tipo, status, nota, duracao_min,
              temporadas if tipo == "serie" else None,
              episodios if tipo == "serie" else None, ano, genero, poster, id_local))
    return cur.rowcount > 0


def excluir_titulo(id_titulo):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM titulos WHERE id=? OR api_id=?", (id_titulo, str(id_titulo)))
    return cur.rowcount > 0


def alterar_status(id_titulo, novo_status=None):
    with conectar() as conn:
        linha = conn.execute("SELECT id, status FROM titulos WHERE id=? OR api_id=?",
                             (id_titulo, str(id_titulo))).fetchone()
        if not linha:
            return False
        status = normalizar_status(novo_status) if novo_status is not None else (
            "quero assistir" if linha["status"] == "assistido" else "assistido")
        if status not in STATUS:
            return False
        conn.execute("UPDATE titulos SET status=? WHERE id=?", (status, linha["id"]))
    return True


def importar_biblioteca_json(caminho):
    """Importa JSON legado uma única vez, sem duplicar IDs da TMDB."""
    if not caminho or not os.path.isfile(caminho):
        return 0
    with conectar() as conn:
        if conn.execute("SELECT COUNT(*) FROM titulos").fetchone()[0]:
            return 0
    try:
        with open(caminho, encoding="utf-8") as f:
            itens = json.load(f)
    except (OSError, json.JSONDecodeError):
        return 0
    importados = 0
    for item in itens if isinstance(itens, list) else []:
        tipo = normalizar_tipo(item.get("tipo"))
        status = normalizar_status(item.get("status"))
        if tipo not in TIPOS:
            continue
        resultado = adicionar_titulo(
            item.get("titulo", item.get("nome", "")), tipo, status,
            ano=item.get("ano"), genero=item.get("genero"),
            poster=item.get("poster"), api_id=item.get("id")
        )
        if resultado:
            importados += 1
    return importados


def obter_perfil():
    with conectar() as conn:
        linha = conn.execute("SELECT nome, foto, cor_destaque, membro_desde FROM perfil WHERE id=1").fetchone()
    return dict(linha) if linha else None


def editar_perfil(nome=None, foto=None, cor_destaque=None):
    campos, params = [], []
    if nome is not None:
        if not nome.strip():
            return False
        campos.append("nome=?"); params.append(nome.strip())
    if foto is not None:
        campos.append("foto=?"); params.append(foto)
    if cor_destaque is not None:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor_destaque):
            return False
        campos.append("cor_destaque=?"); params.append(cor_destaque)
    if not campos:
        return False
    with conectar() as conn:
        conn.execute(f"UPDATE perfil SET {', '.join(campos)} WHERE id=1", params)
    return True


def calcular_estatisticas():
    with conectar() as conn:
        r = conn.execute("""
            SELECT COUNT(*) total,
                   SUM(tipo='filme') filmes,
                   SUM(tipo='serie') series,
                   SUM(status='assistido') assistidos,
                   SUM(status='quero assistir') quero_assistir,
                   SUM(CASE WHEN tipo='filme' AND status='assistido' THEN 1 ELSE 0 END) filmes_assistidos,
                   SUM(CASE WHEN tipo='serie' AND status='assistido' THEN 1 ELSE 0 END) series_assistidas,
                   SUM(CASE WHEN status='assistido' THEN COALESCE(duracao_min,0) ELSE 0 END) minutos,
                   AVG(CASE WHEN status='assistido' THEN nota END) nota_media
            FROM titulos
        """).fetchone()

    return {
        "total": r["total"] or 0,
        "filmes": r["filmes"] or 0,
        "series": r["series"] or 0,
        "assistidos": r["assistidos"] or 0,
        "quero_assistir": r["quero_assistir"] or 0,
        "filmes_assistidos": r["filmes_assistidos"] or 0,
        "series_assistidas": r["series_assistidas"] or 0,
        "horas": round((r["minutos"] or 0) / 60, 1),
        "nota_media": round(r["nota_media"], 1) if r["nota_media"] is not None else None
    }

def importar_biblioteca_json(caminho):
    """Importa títulos do JSON sem duplicar registros existentes."""
    if not caminho or not os.path.isfile(caminho):
        return 0

    try:
        with open(caminho, encoding="utf-8") as f:
            itens = json.load(f)
    except (OSError, json.JSONDecodeError):
        return 0

    importados = 0

    for item in itens if isinstance(itens, list) else []:
        tipo = normalizar_tipo(item.get("tipo"))
        status = normalizar_status(item.get("status"))
        nome = str(item.get("titulo", item.get("nome", ""))).strip()
        api_id = str(item.get("id") or "").strip()

        if not nome or tipo not in TIPOS:
            continue

        with conectar() as conn:
            existente = conn.execute(
                "SELECT id FROM titulos WHERE api_id = ?",
                (api_id,)
            ).fetchone() if api_id else None

            if not existente:
                existente = conn.execute(
                    "SELECT id FROM titulos WHERE nome = ? COLLATE NOCASE AND tipo = ?",
                    (nome, tipo)
                ).fetchone()

        if existente:
            continue

        resultado = adicionar_titulo(
            nome, tipo, status,
            ano=item.get("ano"),
            genero=item.get("genero"),
            poster=item.get("poster"),
            api_id=api_id or None
        )

        if resultado:
            importados += 1

    return importados




