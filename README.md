# CineMark

Aplicativo de catálogo de filmes e séries com CustomTkinter, SQLite e integração com a API TMDB.

## Executar

1. Instale o Python 3.10 ou superior.
2. Abra o terminal nesta pasta (`app`).
3. Instale as dependências:

   ```powershell
   py -m pip install -r requirements.txt
   ```

4. Configure a API TMDB:
   - Faça uma cópia de `.env.example` com o nome `.env`.
   - Abra `.env` e substitua o texto de exemplo pela sua chave de leitura da API TMDB.
   - Não envie o arquivo `.env` ao GitHub.

5. Inicie o aplicativo:

   ```powershell
   py main.py
   ```

## Dados

- `catalogo.db` guarda a biblioteca e o perfil no SQLite.
- A biblioteca antiga `dados/biblioteca.json` é importada automaticamente para o banco na primeira inicialização e sincronizada sem sobrescrever o status escolhido pelo usuário.
- Os pôsteres ficam em `posters/`.

## Testes da lógica

Na pasta `app`, execute:

```powershell
py teste.py
```

O teste usa um banco temporário e não altera o `catalogo.db`.
