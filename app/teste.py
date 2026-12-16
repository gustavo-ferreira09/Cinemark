
"""Testes rápidos no terminal. Usa um banco temporário (não mexe no catalogo.db)."""
import os

import database

database.DB_Catalogo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DB_teste.db")   # precisa vir ANTES de importar funcoes
if os.path.exists(database.DB_Catalogo):
    os.remove(database.DB_Catalogo)

import funcoes_logica as f  # noqa: E402


def checar(descricao, condicao):
    print(("OK    " if condicao else "FALHOU"), descricao)
    if not condicao:
        raise SystemExit(1)


# adicionar / listar
id1 = f.adicionar_titulo("Interestelar", "filme", "assistido", 9.5, 169)
id2 = f.adicionar_titulo("Dark", "serie", "quero assistir", None, 1500, 3, 26)
id3 = f.adicionar_titulo("Matrix", "filme", "assistido", 8.5, 136)

print("ID1:", id1)
print("ID2:", id2)
print("ID3:", id3)

checar("adicionar retorna id", None not in (id1, id2, id3))
checar("listar retorna 3 títulos", len(f.listar_titulos()) == 3)

# validações
checar("nome vazio é recusado", f.adicionar_titulo("", "filme", "assistido") is None)
checar("tipo inválido é recusado", f.adicionar_titulo("X", "livro", "assistido") is None)
checar("nota 11 é recusada", f.adicionar_titulo("X", "filme", "assistido", 11) is None)

# temporadas e episódios
dark = f.pesquisar_titulo("Dark")[0]
checar("série guarda temporadas e episódios", (dark["temporadas"], dark["episodios"]) == (3, 26))
checar("temporadas 0 é recusada", f.adicionar_titulo("X", "serie", "assistido", None, None, 0, 5) is None)
checar("episódios negativos recusados", f.adicionar_titulo("X", "serie", "assistido", None, None, 1, -2) is None)
idf = f.adicionar_titulo("Filme Teste", "filme", "assistido", 7, 100, 5, 50)
filme = f.pesquisar_titulo("Filme Teste")[0]
checar("filme ignora temporadas/episódios", (filme["temporadas"], filme["episodios"]) == (None, None))
f.excluir_titulo(idf)

# repetidos e busca por id
checar("título repetido é recusado", f.adicionar_titulo("dark", "serie", "assistido") is None)
id_dark_filme = f.adicionar_titulo("Dark", "filme", "assistido")
checar("mesmo nome em outro tipo é permitido", id_dark_filme is not None)
f.excluir_titulo(id_dark_filme)
checar("obter_titulo por id", f.obter_titulo(id1)["titulo"] == "Interestelar")
checar("obter_titulo inexistente = None", f.obter_titulo(999) is None)

# pesquisar
checar("pesquisar 'mat' acha Matrix", [t["titulo"] for t in f.pesquisar_titulo("mat")] == ["Matrix"])
checar("pesquisar inexistente retorna []", f.pesquisar_titulo("zzz") == [])

# filtrar
checar("filtrar por filme = 2", len(f.filtrar_titulos(tipo="filme")) == 2)
checar("filtrar por status quero assistir = 1", len(f.filtrar_titulos(status="quero assistir")) == 1)
checar("filtrar serie + assistido = 0", len(f.filtrar_titulos("serie", "assistido")) == 0)
checar("sem filtros = todos", len(f.filtrar_titulos()) == 3)

# editar
checar("editar funciona", f.editar_titulo(id2, "Dark (2017)", "serie", "quero assistir", None, 1600, 3, 26))
checar("editar refletiu", f.pesquisar_titulo("Dark")[0]["titulo"] == "Dark (2017)")
checar("editar id inexistente = False", f.editar_titulo(999, "A", "filme", "assistido") is False)

# alterar status
checar("alterna status", f.alterar_status(id2))
checar("status virou assistido", f.filtrar_titulos(status="assistido").__len__() == 3)
checar("status explícito", f.alterar_status(id2, "quero assistir"))
checar("status inválido = False", f.alterar_status(id2, "talvez") is False)

# perfil
checar("perfil padrão", f.obter_perfil()["nome"] == "Usuário")
checar("editar perfil", f.editar_perfil(nome="Ana", foto="fotos/ana.png", cor_destaque="#ff0000"))
p = f.obter_perfil()
checar("perfil salvo", (p["nome"], p["foto"], p["cor_destaque"]) == ("Ana", "fotos/ana.png", "#ff0000"))
checar("perfil tem membro_desde", bool(p["membro_desde"]) and len(p["membro_desde"]) == 10)
checar("cor inválida é recusada", f.editar_perfil(cor_destaque="vermelho") is False)

# estatísticas (assistidos: Interestelar 169 + Matrix 136 = 305 min)
e = f.calcular_estatisticas()
print(e)
checar("total 3", e["total"] == 3)
checar("filmes 2 / series 1", (e["filmes"], e["series"]) == (2, 1))
checar("filmes assistidos 2 / séries assistidas 0", (e["filmes_assistidos"], e["series_assistidas"]) == (2, 0))
checar("horas 5.1", e["horas"] == 5.1)
checar("nota média 9.0", e["nota_media"] == 9.0)

# excluir
checar("excluir funciona", f.excluir_titulo(id3))
checar("excluir de novo = False", f.excluir_titulo(id3) is False)
checar("sobraram 2", len(f.listar_titulos()) == 2)

if os.path.exists(database.DB_Catalogo):
    os.remove(database.DB_Catalogo)

print("\nTudo certo!")
