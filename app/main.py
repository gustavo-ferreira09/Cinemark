import os
from PIL import Image, ImageTk
import customtkinter as ctk
import threading
import queue
import api
import dados
import funcoes_logica as logica


# ==========================================
# CONFIGURAÇÕES
# ==========================================

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))

ctk.set_appearance_mode("dark")

GENEROS = [
    "Todos os Gêneros", "Ação", "Aventura", "Animação", "Comédia", "Crime",
    "Documentário", "Drama", "Fantasia", "Ficção Científica", "Guerra",
    "Musical", "Romance", "Suspense", "Terror"
]

STATUS = ["Todos os Status", "Assistidos", "Não Assistidos"]

COLUNAS = 5
LOTE = 30
estado = {"lista": [], "mostrados": 0, "card_w": 160}
timer_resize = None

FUNDO = "#101114"
MENU = "#1c1a1a"
CARD = "#202127"
DOURADO = "#D9A441"

botoes_menu = {}
icones_menu = {}

STATUS_TEXTO = {"Assistidos": "Assistido", "Não Assistidos": "Quero assistir"}
STATUS_COR = {"Assistidos": "#1FA84F", "Não Assistidos": "#E0A020"}

area_cards = None

# Migra a biblioteca JSON existente para o SQLite sem apagar dados.
for _item in dados.carregar():
    logica.salvar_titulo_api(_item)

BIBLIOTECA = logica.listar_titulos()

fila_api = queue.Queue()

CACHE_IMAGENS = {}

# ==========================================
# CARREGAMENTO
# ==========================================

def tela_carregamento():

    splash = ctk.CTkToplevel()
    splash.overrideredirect(True)
    splash.configure(fg_color="#101114")

    largura = 500
    altura = 350

    x = (splash.winfo_screenwidth() - largura) // 2
    y = (splash.winfo_screenheight() - altura) // 2

    splash.geometry(f"{largura}x{altura}+{x}+{y}")

    caminho_logo = os.path.join(
        PASTA_BASE,
        "icones",
        "carregamento.png"
    )

    imagem = Image.open(caminho_logo).convert("RGBA")
    imagem.thumbnail((250, 250))

    logo = ctk.CTkImage(
        light_image=imagem,
        dark_image=imagem,
        size=imagem.size
    )

    lbl_logo = ctk.CTkLabel(
        splash,
        text="",
        image=logo
    )

    lbl_logo.place(
        relx=0.5,
        rely=0.5,
        anchor="center"
    )

    progresso = ctk.CTkProgressBar(
        splash,
        width=250,
        height=5,
        corner_radius=10,
        fg_color="#2A2A2A",
        progress_color="#D9A441"
    )

    progresso.place(
        relx=0.5,
        rely=0.82,
        anchor="center"
    )

    progresso.set(0)

    return splash, progresso


def animar_progresso():

    valor = progresso.get()

    if valor < 0.9:
        progresso.set(valor + 0.02)
        janela.after(50, animar_progresso)


# ==========================================
# JANELA PRINCIPAL
# ==========================================

janela = ctk.CTk()
janela.title("CineMark - Gerenciamento de filmes")
janela.geometry("1200x800")
janela.configure(fg_color=FUNDO)

# Ícone da janela principal.
# O PNG é mantido como arquivo original e convertido automaticamente para ICO,
# formato nativo mais confiável para a barra de título do Windows.
caminho_icone_janela = os.path.join(PASTA_BASE, "icones", "icone_janela.png")
caminho_icone_ico = os.path.join(PASTA_BASE, "icones", "icone_janela.ico")

if os.path.exists(caminho_icone_janela):
    try:
        imagem_icone_janela = Image.open(caminho_icone_janela).convert("RGBA")

        # Gera/atualiza o ICO a partir do PNG, com tamanhos adequados ao Windows.
        imagem_icone_janela.save(
            caminho_icone_ico,
            format="ICO",
            sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        )

        # Aplica o ícone nativo à janela.
        janela.iconbitmap(default=caminho_icone_ico)

    except Exception as erro:
        print(f"[AVISO] Não foi possível carregar o ícone ICO: {erro}")

        # Alternativa usando diretamente o PNG, caso o ICO não possa ser aplicado.
        try:
            imagem_icone_janela = Image.open(caminho_icone_janela).convert("RGBA")
            janela._icone_janela = ImageTk.PhotoImage(
                imagem_icone_janela,
                master=janela
            )
            janela.iconphoto(True, janela._icone_janela)
        except Exception as erro_png:
            print(f"[AVISO] Também não foi possível carregar o PNG: {erro_png}")
else:
    print(f"[AVISO] Ícone da janela não encontrado: {caminho_icone_janela}")

# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def carregar_imagem(nome, tamanho):

    caminho = os.path.join(PASTA_BASE, "icones", nome)

    if not os.path.exists(caminho):
        print(f"[AVISO] Ícone não encontrado: {caminho}")
        return None

    imagem = Image.open(caminho)

    return ctk.CTkImage(
        light_image=imagem,
        dark_image=imagem,
        size=tamanho
    )


# ==========================================
# MENU LATERAL
# ==========================================

def menu_lateral():

    sidebar = ctk.CTkFrame(
        janela,
        width=220,
        fg_color=MENU,
        corner_radius=0
    )

    sidebar.pack(
        side="left",
        fill="y"
    )

    sidebar.pack_propagate(False)

    return sidebar


# ==========================================
# CONTEÚDO PRINCIPAL
# ==========================================

def criar_conteudo():

    conteudo = ctk.CTkFrame(
        janela,
        fg_color=FUNDO,
        corner_radius=0
    )

    conteudo.pack(
        side="right",
        expand=True,
        fill="both",
        padx=25,
        pady=25
    )

    return conteudo


# ==========================================
# TÍTULO DA BIBLIOTECA
# ==========================================

def titulo_biblioteca(parent):

    titulo = ctk.CTkFrame(
        parent,
        fg_color="transparent"
    )

    titulo.pack(
        fill="x",
        padx=20,
        pady=(20, 5)
    )

    img = carregar_imagem("house.png", (22, 22))

    texto = ctk.CTkLabel(
        titulo,
        text="  Minha Biblioteca",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=18,
            weight="bold"
        ),
        image=img,
        compound="left",
        text_color="white"
    )

    texto.pack(anchor="w")

    return titulo


# ==========================================
# FILTRO DE GÊNERO
# ==========================================

def combo_genero(master):

    caixa = ctk.CTkFrame(
        master,
        fg_color="#262626",
        corner_radius=8
    )

    caixa.pack(
        side="left",
        padx=(10, 0)
    )

    icone = carregar_imagem("movie.png", (16, 16))

    lbl_icone = ctk.CTkLabel(
        caixa,
        text="",
        image=icone,
        width=16
    )

    lbl_icone.pack(
        side="left",
        padx=(10, 0)
    )

    tipo_filme = ctk.CTkOptionMenu(
        caixa,
        values=GENEROS,
        width=110,
        height=34,
        corner_radius=8,
        fg_color="#262626",
        button_color="#262626",
        button_hover_color="#333333",
        text_color="#E0E0E0",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=13,
            weight="bold"
        ),
        dropdown_fg_color="#262626",
        dropdown_hover_color="#333333",
        dropdown_text_color="#E0E0E0",
        dropdown_font=ctk.CTkFont(
            family="Segoe UI",
            size=13,
            weight="bold"
        )
    )

    tipo_filme.pack(
        side="left",
        padx=(2, 4),
        pady=2
    )

    tipo_filme.set("Todos os Gêneros")

    return tipo_filme


# ==========================================
# BARRA DE PESQUISA
# ==========================================

def barra_pesquisa(parent):

    barra = ctk.CTkFrame(
        parent,
        fg_color="transparent"
    )

    barra.pack(
        fill="x",
        padx=20,
        pady=(15, 0)
    )

    caixa = ctk.CTkFrame(
        barra,
        fg_color="#2A2A2A",
        corner_radius=8
    )

    caixa.pack(
        side="left",
        fill="x"
    )

    icone_lupa = carregar_imagem("search.png", (16, 16))

    lupa = ctk.CTkLabel(
        caixa,
        text="",
        image=icone_lupa
    )

    lupa.pack(
        side="left",
        padx=(12, 6)
    )

    campo = ctk.CTkEntry(
        caixa,
        width=300,
        placeholder_text="Pesquisar por título...",
        placeholder_text_color="#8A8A8A",
        fg_color="#2A2A2A",
        border_width=0,
        text_color="white",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=14
        ),
        height=38
    )

    campo.pack(
        side="left",
        fill="x",
        expand=True,
        padx=(10, 10)
    )

    return barra, campo


# ==========================================
# FILTRO DE STATUS
# ==========================================

def criar_botao_assistidos(master):

    caixa = ctk.CTkFrame(
        master,
        fg_color="#262626",
        corner_radius=8
    )

    caixa.pack(
        side="left",
        padx=(10, 0)
    )

    icone = carregar_imagem("funnel.png", (16, 16))

    lbl_icone = ctk.CTkLabel(
        caixa,
        text="",
        image=icone,
        width=16
    )

    lbl_icone.pack(
        side="left",
        padx=(10, 0)
    )

    tipo_status = ctk.CTkOptionMenu(
        caixa,
        values=STATUS,
        width=110,
        height=34,
        corner_radius=8,
        fg_color="#262626",
        button_color="#262626",
        button_hover_color="#333333",
        text_color="#E0E0E0",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=13,
            weight="bold"
        ),
        dropdown_fg_color="#262626",
        dropdown_hover_color="#333333",
        dropdown_text_color="#E0E0E0",
        dropdown_font=ctk.CTkFont(
            family="Segoe UI",
            size=13,
            weight="bold"
        )
    )

    tipo_status.pack(
        side="left",
        padx=(2, 4),
        pady=2
    )

    tipo_status.set("Todos os Status")

    return tipo_status


# ==========================================
# BOTÃO ADICIONAR FILME
# ==========================================

def botao_adicionar_filme(master):

    icone = carregar_imagem("plus.png", (16, 16))

    botao = ctk.CTkButton(
        master,
        text=" Adicionar Título",
        compound="left",
        height=38,
        corner_radius=8,
        fg_color=DOURADO,
        hover_color="#E8B755",
        text_color="#101114",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=13,
            weight="bold"
        ),
        image=icone,
        command=abrir_form_titulo
    )

    botao.pack(side="right")

    return botao


# ==========================================
# FORMULÁRIO ADICIONAR TÍTULO
# ==========================================

def abrir_form_titulo():

    form = ctk.CTkToplevel(janela)

    form.title("Adicionar Título")
    form.geometry("420x520")
    form.configure(fg_color=FUNDO)
    form.resizable(False, False)

    form.transient(janela)
    form.after(100, form.grab_set)

    font_label = ctk.CTkFont(
        family="Segoe UI",
        size=13,
        weight="bold"
    )

    def campo(texto):

        ctk.CTkLabel(
            form,
            text=texto,
            font=font_label,
            text_color="#E0E0E0"
        ).pack(
            anchor="w",
            padx=30,
            pady=(15, 3)
        )

    campo("Título")

    entry_titulo = ctk.CTkEntry(
        form,
        height=38,
        fg_color="#2A2A2A",
        border_width=0,
        placeholder_text="Ex: Interestelar",
        text_color="white"
    )

    entry_titulo.pack(
        fill="x",
        padx=30
    )

    campo("Tipo")

    menu_tipo = ctk.CTkOptionMenu(
        form,
        values=["Filme", "Série"],
        height=34,
        fg_color="#2A2A2A",
        button_color="#2A2A2A",
        button_hover_color="#333333"
    )

    menu_tipo.pack(
        fill="x",
        padx=30
    )

    campo("Ano")

    entry_ano = ctk.CTkEntry(
        form,
        height=38,
        fg_color="#2A2A2A",
        border_width=0,
        placeholder_text="Ex: 2014",
        text_color="white"
    )

    entry_ano.pack(
        fill="x",
        padx=30
    )

    campo("Status")

    menu_status = ctk.CTkOptionMenu(
        form,
        values=STATUS[1:],
        height=34,
        fg_color="#2A2A2A",
        button_color="#2A2A2A",
        button_hover_color="#333333"
    )

    menu_status.pack(
        fill="x",
        padx=30
    )

    campo("Gênero")

    menu_genero = ctk.CTkOptionMenu(
        form,
        values=GENEROS[1:],
        height=34,
        fg_color="#2A2A2A",
        button_color="#2A2A2A",
        button_hover_color="#333333"
    )

    menu_genero.pack(
        fill="x",
        padx=30
    )

    def salvar():

        titulo = entry_titulo.get().strip()

        if not titulo:
            return

        resultado = logica.adicionar_titulo(
            nome=titulo,
            tipo=menu_tipo.get(),
            status=menu_status.get(),
            ano=entry_ano.get().strip() or "----",
            genero=menu_genero.get(),
            poster=""
        )

        if resultado is None:
            ctk.CTkLabel(
                form,
                text="Não foi possível cadastrar. Verifique se o título já existe.",
                text_color="#E05A5A"
            ).pack(pady=5)
            return

        global BIBLIOTECA
        BIBLIOTECA = logica.listar_titulos()
        form.destroy()
        if area_cards is not None:
            mostrar_cards(BIBLIOTECA)

    ctk.CTkButton(
        form,
        text="Salvar",
        height=40,
        corner_radius=8,
        fg_color=DOURADO,
        hover_color="#E8B755",
        text_color="#101114",
        font=font_label,
        command=salvar
    ).pack(
        fill="x",
        padx=30,
        pady=(25, 0)
    )

# ==========================================
# MESCLAR BIBLIOTECA
# ==========================================

def mesclar_biblioteca(filmes_api, biblioteca_atual):
    """Salva os títulos da TMDB no SQLite sem sobrescrever o status do usuário."""
    for filme in filmes_api:
        logica.salvar_titulo_api(filme)
    return logica.listar_titulos()


# ==========================================
# CARREGAR FILMES
# ==========================================

def carregar_filmes_api():

    try:
        print("[TMDB] Iniciando busca de filmes...")

        filmes = api.buscar_populares(paginas=1)

        print(f"[TMDB] {len(filmes)} títulos encontrados!")

        fila_api.put(("sucesso", filmes))

    except Exception as erro:
        print(f"[TMDB] ERRO: {erro}")
        fila_api.put(("erro", str(erro)))


def verificar_resultado_api():

    try:
        status, resultado = fila_api.get_nowait()

        if status == "sucesso":

            global BIBLIOTECA

            BIBLIOTECA = mesclar_biblioteca(resultado, BIBLIOTECA)
            mostrar_cards(BIBLIOTECA)

            print("Filmes carregados com sucesso!")

        else:
            print("Erro ao carregar filmes:", resultado)

            if not BIBLIOTECA:
                ctk.CTkLabel(
                    area_cards,
                    text="Não foi possível carregar os filmes.\nVerifique sua conexão e a API.",
                    text_color="white",
                    font=("Segoe UI", 15)
                ).pack(pady=40)

    except queue.Empty:
        pass

    janela.after(100, verificar_resultado_api)





# ==========================================
# IMAGENS DO MENU LATERAL
# ==========================================

def foto_lateral(sidebar):

    logo = carregar_imagem("logo.png", (220, 220))

    ctk.CTkLabel(
        sidebar,
        text="",
        image=logo
    ).pack(pady=(50, 5))

    bobina = carregar_imagem("bobina.png", (230, 220))

    ctk.CTkLabel(
        sidebar,
        text="",
        image=bobina
    ).pack(
        side="bottom",
        pady=(0, 20)
    )


# ==========================================
# TROCA DE TELAS
# ==========================================

def atualizar_estilo_botoes(tela_ativa):

    for chave, btn in botoes_menu.items():

        if chave == tela_ativa:

            img = icones_menu[chave]["ativo"] or icones_menu[chave]["normal"]

            btn.configure(
                fg_color=DOURADO,
                hover_color="#E8B755",
                text_color="#101114",
                image=img
            )

        else:

            img = icones_menu[chave]["normal"] or icones_menu[chave]["ativo"]

            btn.configure(
                fg_color="transparent",
                hover_color="#2A2727",
                text_color="#E0E0E0",
                image=img
            )


telas = {}

def trocar_tela(tela):

    # Esconde a tela atual
    for frame in telas.values():
        frame.place_forget()

    # Atualiza o estilo dos botões
    if tela in botoes_menu:
        atualizar_estilo_botoes(tela)

    # Cria a tela somente se ainda não existir
    if tela not in telas:

        frame = ctk.CTkFrame(
            conteudo,
            fg_color="transparent"
        )

        telas[tela] = frame

        if tela == "biblioteca":
            criar_biblioteca(frame)

        elif tela == "configuracoes":
            criar_configuracoes(frame)

        elif tela == "sobre":
            criar_sobre(frame)

    # Exibe a tela selecionada
    telas[tela].place(
        x=0,
        y=0,
        relwidth=1,
        relheight=1
    )


def criar_sobre(parent):

    # Título da página
    titulo = ctk.CTkLabel(
        parent,
        text="Sobre",
        font=("Arial", 28, "bold"),
        text_color="#FFFFFF"
    )
    titulo.place(x=35, y=30)

    subtitulo = ctk.CTkLabel(
        parent,
        text="Informações sobre o CineMark",
        font=("Arial", 13),
        text_color="#999999"
    )
    subtitulo.place(x=38, y=75)

    # Card principal
    card_principal = ctk.CTkFrame(
    parent,
    width=800,
    height=190,
    fg_color="#202127",
    corner_radius=15
)

    card_principal.place(
    x=35,
    y=125,
    relwidth=0.91
)

    nome = ctk.CTkLabel(
        card_principal,
        text="CineMark",
        font=("Arial", 34, "bold"),
        text_color="#D9A441"
    )
    nome.place(x=30, y=25)

    versao = ctk.CTkLabel(
        card_principal,
        text="VERSÃO 1.0.0",
        font=("Arial", 11, "bold"),
        text_color="#AAAAAA"
    )
    versao.place(x=32, y=75)

    descricao = ctk.CTkLabel(
        card_principal,
        text="Sua coleção de filmes e séries em um só lugar.\n"
             "Organize, acompanhe e gerencie tudo de forma simples.",
        font=("Arial", 14),
        text_color="#DDDDDD",
        justify="left"
    )
    descricao.place(x=32, y=110)

    # Sobre o projeto
    titulo_projeto = ctk.CTkLabel(
        parent,
        text="Sobre o projeto",
        font=("Arial", 19, "bold"),
        text_color="#D9A441"
    )
    titulo_projeto.place(x=35, y=345)

    texto_projeto = ctk.CTkLabel(
        parent,
        text="O CineMark é um aplicativo desktop desenvolvido para "
             "facilitar\na organização de filmes e séries. "
             "Com ele, é possível cadastrar,\n"
             "pesquisar, editar e acompanhar os títulos da sua coleção.",
        font=("Arial", 13),
        text_color="#CCCCCC",
        justify="left"
    )
    texto_projeto.place(x=38, y=385)

    # Card de desenvolvedores
    card_dev = ctk.CTkFrame(
    parent,
    width=400,
    height=125,
    fg_color="#202127",
    corner_radius=12
)

    card_dev.place(
    x=35,
    y=475,
    relwidth=0.43
)

    titulo_dev = ctk.CTkLabel(
        card_dev,
        text="Desenvolvedores",
        font=("Arial", 16, "bold"),
        text_color="#D9A441"
    )
    titulo_dev.place(x=20, y=15)

    nomes_dev = ctk.CTkLabel(
        card_dev,
        text="Gustavo Ferreira\nEmily Vitória",
        font=("Arial", 13),
        text_color="#FFFFFF",
        justify="left"
    )
    nomes_dev.place(x=20, y=50)

    # Card de tecnologias
    card_tec = ctk.CTkFrame(
    parent,
    width=400,
    height=125,
    fg_color="#202127",
    corner_radius=12
)

    card_tec.place(
    relx=0.51,
    y=475,
    relwidth=0.43
)

    titulo_tec = ctk.CTkLabel(
        card_tec,
        text="Tecnologias utilizadas",
        font=("Arial", 16, "bold"),
        text_color="#D9A441"
    )
    titulo_tec.place(x=20, y=15)

    tecnologias = ctk.CTkLabel(
        card_tec,
        text="Python\nCustomTkinter",
        font=("Arial", 13),
        text_color="#FFFFFF",
        justify="left"
    )
    tecnologias.place(x=20, y=50)

    # Rodapé
    rodape = ctk.CTkLabel(
        parent,
        text="CineMark © 2026 - Todos os direitos reservados.",
        font=("Arial", 11),
        text_color="#666666"
    )
    rodape.place(relx=0.5, y=650, anchor="center")



# ==========================================
# BOTÕES LATERAIS
# ==========================================

def botoes_laterais(sidebar):

    container_botoes = ctk.CTkFrame(
        sidebar,
        fg_color="transparent"
    )

    container_botoes.pack(
        expand=True,
        fill="x",
        pady=(45, 10)
    )

    itens = [
        ("biblioteca", "Minha Biblioteca", "biblioteca_ativa.png", "biblioteca.png"),
        ("configuracoes", "Configurações", "config.png", "config.png"),
        ("sobre", "Sobre", "sobre.png", "sobre.png"),
    ]

    for chave, texto, img_ativa, img_normal in itens:

        icone_ativo = carregar_imagem(img_ativa, (18, 18))
        icone_normal = carregar_imagem(img_normal, (18, 18))

        icones_menu[chave] = {
            "ativo": icone_ativo,
            "normal": icone_normal
        }

        img_inicial = icone_normal or icone_ativo

        btn = ctk.CTkButton(
            container_botoes,
            text=f"  {texto}",
            image=img_inicial,
            compound="left",
            anchor="w",
            height=42,
            corner_radius=8,
            fg_color="transparent",
            hover_color="#2A2727",
            text_color="#E0E0E0",
            font=ctk.CTkFont(
                family="Segoe UI",
                size=14,
                weight="bold"
            ),
            command=lambda t=chave: trocar_tela(t)
        )

        btn.pack(
            fill="x",
            padx=15,
            pady=6
        )

        botoes_menu[chave] = btn


def alternar_status(filme, botao):
    

    novo_status = "Não Assistidos" if filme["status"] == "Assistidos" else "Assistidos"

    if not logica.alterar_status(filme["id"], novo_status):
        return

    filme["status"] = novo_status

    botao.configure(
        text=STATUS_TEXTO[filme["status"]],
        fg_color=STATUS_COR[filme["status"]]
    )
# ==========================================
# CARDS DOS TÍTULOS
# ==========================================


def criar_card(master, filme, card_w):

    poster_w = card_w - 20
    poster_h = int(poster_w * 1.45)

    card = ctk.CTkFrame(
        master,
        width=card_w,
        height=poster_h + 105,
        fg_color=CARD,
        corner_radius=10
    )
    card.pack_propagate(False)

    caminho = os.path.join(
        PASTA_BASE,
        filme.get("poster", "")
    )

    if filme.get("poster") and os.path.exists(caminho):

        chave = (caminho, poster_w, poster_h)

        imagem = CACHE_IMAGENS.get(chave)

        if imagem is None:
            imagem_pil = Image.open(caminho).convert("RGB")

            imagem = ctk.CTkImage(
                light_image=imagem_pil,
                dark_image=imagem_pil,
                size=(poster_w, poster_h)
            )

            CACHE_IMAGENS[chave] = imagem

        ctk.CTkLabel(
            card,
            text="",
            image=imagem
        ).pack(pady=(10, 5))

    else:
        ctk.CTkLabel(
            card,
            text="Sem pôster",
            width=poster_w,
            height=poster_h,
            fg_color="#2A2A2A",
            corner_radius=8,
            text_color="#8A8A8A"
        ).pack(pady=(10, 5))

    ctk.CTkLabel(
        card,
        text=filme["titulo"],
        wraplength=poster_w,
        anchor="w",
        justify="left",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=12,
            weight="bold"
        ),
        text_color="white"
    ).pack(anchor="w", padx=10)

    ctk.CTkLabel(
        card,
        text=f'{filme["tipo"]} • {filme["ano"]}',
        font=ctk.CTkFont(
            family="Segoe UI",
            size=11
        ),
        text_color="#A0A0A0"
    ).pack(anchor="w", padx=10)

    botao_status = ctk.CTkButton(
        card,
        text=STATUS_TEXTO[filme["status"]],
        height=22,
        width=100,
        corner_radius=11,
        fg_color=STATUS_COR[filme["status"]],
        hover_color="#555555",
        text_color="white",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=11,
            weight="bold"
        )
    )

    botao_status.configure(
        command=lambda: alternar_status(
            filme,
            botao_status
        )
    )

    botao_status.pack(
        anchor="w",
        padx=10,
        pady=(5, 0)
    )

    return card



def criar_area_cards(parent):

    area = ctk.CTkScrollableFrame(
        parent,
        fg_color="transparent",
        scrollbar_button_color="#2A2A2A",
        scrollbar_button_hover_color="#3A3A3A"
    )
    area.pack(fill="both", expand=True, padx=10, pady=15)

    for coluna in range(COLUNAS):
        area.grid_columnconfigure(coluna, weight=1, uniform="col")

    return area


def calcular_largura_card():

    janela.update_idletasks()
    largura = area_cards.winfo_width()

    if largura < 200:
        largura = janela.winfo_width() - 220 - 100

    return max(130, largura // COLUNAS - 20)


def desenhar_lote():

    lista = estado["lista"]
    inicio = estado["mostrados"]
    fim = min(inicio + LOTE, len(lista))

    for i in range(inicio, fim):
        criar_card(area_cards, lista[i], estado["card_w"]).grid(
            row=i // COLUNAS, column=i % COLUNAS, padx=6, pady=6
        )

    estado["mostrados"] = fim

def mostrar_cards(lista):

    for widget in area_cards.winfo_children():
        widget.destroy()

    estado["lista"] = lista
    estado["mostrados"] = 0
    estado["card_w"] = calcular_largura_card()

    area_cards._parent_canvas.yview_moveto(0)
    desenhar_lote()

def verificar_scroll():

    try:
        if area_cards is not None and area_cards.winfo_exists():
            chegando_no_fim = area_cards._parent_canvas.yview()[1] > 0.85
            if chegando_no_fim and estado["mostrados"] < len(estado["lista"]):
                desenhar_lote()
    except Exception:
        pass

    janela.after(250, verificar_scroll)


def ao_redimensionar(event):

    global timer_resize

    if event.widget is not janela:
        return

    if timer_resize:
        janela.after_cancel(timer_resize)

    timer_resize = janela.after(300, refazer_cards)


def refazer_cards():

    if area_cards is not None and area_cards.winfo_exists():
        mostrar_cards(estado["lista"])

# ==========================================
# TELAS DO APLICATIVO
# ==========================================

def criar_biblioteca(parent):

    global area_cards

    titulo_biblioteca(parent)

    barra, campo_pesquisa = barra_pesquisa(parent)

    genero = combo_genero(barra)

    filtro_status = criar_botao_assistidos(barra)

    btn_adicionar = botao_adicionar_filme(barra)

    area_cards = criar_area_cards(parent)

    def aplicar_filtros(_valor=None):
        genero_selecionado = None if genero.get() == "Todos os Gêneros" else genero.get()
        status_selecionado = None if filtro_status.get() == "Todos os Status" else filtro_status.get()
        resultados = logica.filtrar_titulos(status=status_selecionado, genero=genero_selecionado)
        termo = campo_pesquisa.get().strip().lower()
        if termo:
            resultados = [item for item in resultados if termo in item["titulo"].lower()]
        mostrar_cards(resultados)

    genero.configure(command=aplicar_filtros)
    filtro_status.configure(command=aplicar_filtros)
    campo_pesquisa.bind("<KeyRelease>", aplicar_filtros)

    mostrar_cards(BIBLIOTECA)


def criar_configuracoes(parent):

    ctk.CTkLabel(
        parent,
        text="Configurações",
        font=ctk.CTkFont(
            family="Segoe UI",
            size=20,
            weight="bold"
        ),
        text_color="white"
    ).pack(
        anchor="w",
        padx=20,
        pady=20
    )







# ==========================================
# INICIALIZAÇÃO DO APLICATIVO
# ==========================================

splash, progresso = tela_carregamento()

sidebar = menu_lateral()

foto_lateral(sidebar)

botoes_laterais(sidebar)

conteudo = criar_conteudo()

trocar_tela("biblioteca")


def iniciar_carregamento():

    threading.Thread(
        target=carregar_filmes_api,
        daemon=True
    ).start()

    janela.after(100, verificar_resultado_api)

    janela.after(6000, finalizar_splash)

    animar_progresso()


def finalizar_splash():

    progresso.set(1)

    splash.destroy()
    janela.deiconify()


janela.withdraw()

janela.after(100, iniciar_carregamento)

janela.bind("<Configure>", ao_redimensionar)

verificar_scroll()

janela.mainloop()