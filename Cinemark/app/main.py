
import os
from PIL import Image, ImageTk
import customtkinter as ctk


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

FUNDO = "#101114"
MENU = "#1c1a1a"
CARD = "#202127"
DOURADO = "#D9A441"

botoes_menu = {}
icones_menu = {}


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

        print(
            entry_titulo.get(),
            menu_tipo.get(),
            menu_genero.get(),
            entry_ano.get(),
            menu_status.get()
        )

        form.destroy()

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


def trocar_tela(tela):

    for widget in conteudo.winfo_children():
        widget.destroy()

    if tela in botoes_menu:
        atualizar_estilo_botoes(tela)

    if tela == "biblioteca":

        criar_biblioteca(conteudo)

    elif tela == "configuracoes":

        criar_configuracoes(conteudo)

    elif tela == "sobre":

        criar_sobre(conteudo)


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


# ==========================================
# TELAS DO APLICATIVO
# ==========================================

def criar_biblioteca(parent):

    titulo_biblioteca(parent)

    barra, campo_pesquisa = barra_pesquisa(parent)

    genero = combo_genero(barra)

    filtro_status = criar_botao_assistidos(barra)

    btn_adicionar = botao_adicionar_filme(barra)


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


def criar_sobre(parent):

    ctk.CTkLabel(
        parent,
        text="Sobre",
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

sidebar = menu_lateral()

foto_lateral(sidebar)

botoes_laterais(sidebar)

conteudo = criar_conteudo()

trocar_tela("biblioteca")

janela.mainloop()
