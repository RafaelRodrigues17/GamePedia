from flask import Flask, render_template, request, redirect, url_for
import database

app = Flask(__name__)

# Cria tabelas se não existirem
database.criar_tabelas()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/home")
def home():
    jogos = database.listar_videogames()
    return render_template("home.html", jogos=jogos)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        # aqui valida usuário e senha
        return redirect(url_for("home"))
    return render_template("login.html")

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        # aqui salva novo usuário no banco
        return redirect(url_for("login"))
    return render_template("cadastro.html")

@app.route("/adicionar", methods=["POST"])
def adicionar():
    nome = request.form["nome"]
    fabricante = request.form["fabricante"]
    ano = request.form["ano"]
    preco = request.form["preco"]
    unidades = request.form["unidades"]
    imagem = request.form["imagem"]

    database.inserir_videogame(nome, fabricante, ano, preco, unidades, imagem)
    return redirect(url_for("home"))

@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if request.method == "POST":
        nome = request.form["nome"]
        fabricante = request.form["fabricante"]
        ano = request.form["ano"]
        preco = request.form["preco"]
        unidades = request.form["unidades"]
        imagem = request.form["imagem"]

        database.atualizar_videogame(id, nome, fabricante, ano, preco, unidades, imagem)
        return redirect(url_for("home"))

    # Se for GET, carrega os dados do jogo e mostra o formulário
    jogo = database.buscar_videogame(id)
    return render_template("editar.html", jogo=jogo)


@app.route("/deletar/<int:id>", methods=["GET", "POST"])
def deletar(id):
    database.deletar_videogame(id)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
