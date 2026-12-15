import os
import requests

BASE = "https://api.themoviedb.org/3"
IMG = "https://image.tmdb.org/t/p/w500"
TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJmZTRjYWMzMmRmNDZlNTJiMmViZGM4YTY2ZTQxNjVlMyIsIm5iZiI6MTc5NzM1OTg0Ny4xNzcsInN1YiI6IjZiMjE4OGU3NWFhYzYwNjE5YWZjZTBjMCIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.CFUme1DsruaZs-1IE_S9i3VprJZ4DKsXpPmZ4P0FX58"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "accept": "application/json"}

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
PASTA_POSTERS = os.path.join(PASTA_BASE, "posters")


def _get(caminho, **params):
    params.setdefault("language", "pt-BR")
    r = requests.get(f"{BASE}{caminho}", headers=HEADERS, params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def carregar_generos():
    generos = {}
    for tipo in ("movie", "tv"):
        for g in _get(f"/genre/{tipo}/list")["genres"]:
            generos[g["id"]] = g["name"]
    return generos


def baixar_poster(caminho_api, nome):
    if not caminho_api:
        return ""

    os.makedirs(PASTA_POSTERS, exist_ok=True)
    destino = os.path.join(PASTA_POSTERS, f"{nome}.jpg")

    if not os.path.exists(destino):
        r = requests.get(IMG + caminho_api, timeout=15)
        r.raise_for_status()
        with open(destino, "wb") as arquivo:
            arquivo.write(r.content)

    return f"posters/{nome}.jpg"



def buscar_populares(paginas=3):
    if not TOKEN:
        raise RuntimeError("TMDB_TOKEN não encontrada.")

    generos = carregar_generos()
    biblioteca = {}

    # Categorias de filmes e séries
    consultas = [
        ("movie", "popular", "Filme"),
        ("movie", "now_playing", "Filme"),
        ("movie", "upcoming", "Filme"),
        ("movie", "top_rated", "Filme"),
        ("tv", "popular", "Série"),
    ]

    for tipo, categoria, rotulo in consultas:

        for pagina in range(1, paginas + 1):

            parametros = {"page": pagina}

            if categoria in ("now_playing", "upcoming"):
                parametros["region"] = "BR"

            dados = _get(
                f"/{tipo}/{categoria}",
                **parametros
            )

            for item in dados.get("results", []):

                chave = f"{tipo}_{item['id']}"

                # Evita filmes e séries duplicados
                if chave in biblioteca:
                    continue

                data = (
                    item.get("release_date")
                    or item.get("first_air_date")
                    or ""
                )

                ids = item.get("genre_ids", [])

                biblioteca[chave] = {
                    "id": chave,
                    "titulo": (
                        item.get("title")
                        or item.get("name")
                    ),
                    "tipo": rotulo,
                    "ano": data[:4] or "----",
                    "genero": (
                        generos.get(ids[0], "Outros")
                        if ids else "Outros"
                    ),
                    "status": "Não Assistidos",
                    "poster": baixar_poster(
                        item.get("poster_path"),
                        chave
                    )
                }

    return list(biblioteca.values())
