import json
import os

ARQUIVO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "dados", "biblioteca.json"
)


def carregar():

    if not os.path.exists(ARQUIVO):
        return []

    try:
        with open(ARQUIVO, encoding="utf-8") as f:
            conteudo = f.read().strip()

            if not conteudo:
                return []

            return json.loads(conteudo)

    except json.JSONDecodeError:
        print("Erro: biblioteca.json está inválido.")
        return []


def salvar(lista):
    os.makedirs(os.path.dirname(ARQUIVO), exist_ok=True)
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=2)