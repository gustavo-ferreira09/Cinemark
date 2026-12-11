import os
from PIL import Image
import customtkinter as ctk

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("gold")


#cores

FUNDO = "#101114"
MENU = "#1c1a1a"
CARD = "#202127"
DOURADO = "#D9A441"


#janela principal

janela = ctk.CTk()
janela.title("Cinemark - Gerenciamento de filmes")
janela.geometry("1200x800")
janela.configure(fg_color="#101114")  # Cor de fundo da janela

def menu_lateral():
    sidebar = ctk.CTkFrame(
        janela,
        width=220,
        fg_color=MENU,
        corner_radius=0
    )
    sidebar.pack(
        side="left", 
        fill="y",
        
    )
    sidebar.pack_propagate(False)  # Mantém a largura fixa de 220px
    
    return sidebar

def criar_conteudo():
    conteudo = ctk.CTkFrame(
        janela,
        fg_color=FUNDO,
        corner_radius=0
    )
    conteudo.pack(
        side="right",
        expand=True,
        fill = "both",
        padx = 25,
        pady = 25
    )

    return conteudo


#titulo biblioteca
def titulo_biblioteca():
    titulo = ctk.CTkFrame(
        conteudo, 
        fg_color= "transparent")
    titulo.pack(
        fill="x",
        padx=20,
        pady=(20, 5)
    )
    
    img = ctk.CTkImage(
        Image.open(os.path.join(PASTA_BASE, "icones", "house.png")),
        size=(22, 22)
    )

    texto = ctk.CTkLabel(
        titulo,
        text="  Minha Biblioteca",
        font=(ctk.CTkFont(family="Segoe UI", size=18, weight="bold")),
        image=img,
        compound="left",
        text_color="white"
    )
    texto.pack(anchor="w")
            
    return titulo

#genero filme
def combo_genero(master):

    caixa = ctk.CTkFrame(master, fg_color="#262626", corner_radius=8)
    caixa.pack(side="left", padx=(10, 0))

    icone = ctk.CTkImage(
        Image.open(os.path.join(PASTA_BASE, "icones", "movie.png")),
        size=(16, 16)
    )
    lbl_icone = ctk.CTkLabel(caixa, text="", image=icone, width=16)
    lbl_icone.pack(side="left", padx=(10, 0))

    tipo_filme = ctk.CTkOptionMenu(
        caixa,
        values=["Todos", "Ação", "Comédia", "Drama", "Ficção Científica", "Romance", "Terror"],
        width=110,
        height=34,
        corner_radius=8,
        fg_color="#262626",
        button_color="#262626",
        button_hover_color="#333333",
        text_color="#E0E0E0",
        font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
        dropdown_fg_color="#262626",
        dropdown_hover_color="#333333",
        dropdown_text_color="#E0E0E0",
        dropdown_font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold")
)
    tipo_filme.pack(
        side="left", padx=(2, 4), pady=2)
    tipo_filme.set("Todos")


    return tipo_filme

def barra_pesquisa():
    barra = ctk.CTkFrame(conteudo, fg_color="transparent")
    barra.pack(fill="x", padx=20, pady=(15, 0))

#caixa de pesquisa 

    caixa = ctk.CTkFrame(barra, fg_color="#2A2A2A", corner_radius=8)
    caixa.pack(side="left", fill="x")

    icone_lupa = ctk.CTkImage(
        Image.open(os.path.join(PASTA_BASE, "icones", "search.png")),
        size=(16, 16)
    )
    lupa = ctk.CTkLabel(caixa, text="", image=icone_lupa)
    lupa.pack(side="left", padx=(12, 6))

    campo = ctk.CTkEntry(
        caixa,
            width=300,
            placeholder_text="Pesquisar por título...",
            placeholder_text_color="#8A8A8A",
            fg_color="#2A2A2A",
            border_width=0,
            text_color="white",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            height=38
    )
    campo.pack(side="left", fill="x", expand=True, padx=(10, 10))

    return barra, campo
    
    

sidebar = menu_lateral()
conteudo = criar_conteudo()
barra, campo_pesquisa = barra_pesquisa()
genero = combo_genero(barra)
texto_Principal = titulo_biblioteca()

janela.mainloop()




