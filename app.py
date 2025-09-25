from flask import Flask, render_template, request, redirect, url_for, session, flash
import database
import hashlib

app = Flask(__name__)
app.secret_key = 'sua_chave_secreta_aqui'

# Cria tabelas se não existirem e migra dados
database.criar_tabelas()
database.migrar_usuarios_existentes()  # Adicione esta linha

def is_admin():
    return session.get('role') == 'admin'

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/home")
def home():
    if 'usuario' not in session:
        flash('Por favor, faça login para acessar esta página.', 'warning')
        return redirect(url_for('login'))
    
    jogos = database.listar_videogames()
    return render_template("home.html", jogos=jogos, is_admin=is_admin())

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]
        
        senha_hash = hashlib.sha256(senha.encode()).hexdigest()
        
        usuario_db = database.buscar_usuario(usuario)
        
        if usuario_db:
            # Verificar se o usuário tem role definido, se não, definir como 'user'
            role = usuario_db[4] if len(usuario_db) > 4 else 'user'
            
            # DEBUG: Mostrar informações para ajudar no diagnóstico
            print(f"Usuário encontrado: {usuario_db}")
            print(f"Senha digitada (hash): {senha_hash}")
            print(f"Senha no BD: {usuario_db[3]}")
            
            if usuario_db[3] == senha_hash:
                session['usuario'] = usuario_db[1]
                session['usuario_id'] = usuario_db[0]
                session['role'] = role
                session['email'] = usuario_db[2]
                
                flash(f'Login realizado com sucesso! Bem-vindo, {usuario_db[1]}!', 'success')
                
                if role == 'admin':
                    flash('🔧 Você está logado como Administrador', 'info')
                
                return redirect(url_for('home'))
            else:
                print("Senha não confere")
        else:
            print("Usuário não encontrado")
        
        flash('Usuário ou senha incorretos!', 'error')
    
    return render_template("login.html")

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if request.method == "POST":
        usuario = request.form["usuario"]
        email = request.form["email"]
        senha = request.form["senha"]
        confirmar_senha = request.form["confirmar_senha"]
        
        # Verificar se usuário já existe ANTES de processar
        usuario_existente = database.buscar_usuario(usuario)
        if usuario_existente:
            flash('Usuário ou e-mail já existem!', 'error')
            return render_template("cadastro.html")
        
        # Verificar se é um cadastro de admin por código secreto
        role = 'user'
        codigo_admin = request.form.get("codigo_admin", "")
        
        if codigo_admin == "ADMIN2025":  # Código secreto para virar admin
            role = 'admin'
        elif codigo_admin:  # Se digitou código errado
            flash('Código de administrador inválido!', 'error')
            return render_template("cadastro.html")
        
        if senha != confirmar_senha:
            flash('As senhas não coincidem!', 'error')
            return render_template("cadastro.html")
        
        if len(senha) < 6:
            flash('A senha deve ter pelo menos 6 caracteres!', 'error')
            return render_template("cadastro.html")
        
        senha_hash = hashlib.sha256(senha.encode()).hexdigest()
        
        if database.inserir_usuario(usuario, email, senha_hash, role):
            if role == 'admin':
                flash('🎉 Cadastro de administrador realizado com sucesso!', 'success')
            else:
                flash('Cadastro realizado com sucesso! Faça login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Erro ao criar usuário. Tente novamente.', 'error')
    
    return render_template("cadastro.html")
@app.route("/logout")
def logout():
    session.clear()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('index'))

@app.route("/adicionar", methods=["POST"])
def adicionar():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    if not is_admin():
        flash('Apenas administradores podem adicionar videogames!', 'error')
        return redirect(url_for('home'))
    
    nome = request.form["nome"]
    fabricante = request.form["fabricante"]
    ano = request.form["ano"]
    preco = request.form["preco"]
    unidades = request.form["unidades"]
    imagem = request.form["imagem"]

    database.inserir_videogame(nome, fabricante, ano, preco, unidades, imagem)
    flash('Videogame adicionado com sucesso!', 'success')
    return redirect(url_for("home"))

@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    if not is_admin():
        flash('Apenas administradores podem editar videogames!', 'error')
        return redirect(url_for('home'))
    
    if request.method == "POST":
        nome = request.form["nome"]
        fabricante = request.form["fabricante"]
        ano = request.form["ano"]
        preco = request.form["preco"]
        unidades = request.form["unidades"]
        imagem = request.form["imagem"]

        database.atualizar_videogame(id, nome, fabricante, ano, preco, unidades, imagem)
        flash('Videogame atualizado com sucesso!', 'success')
        return redirect(url_for("home"))

    jogo = database.buscar_videogame(id)
    return render_template("editar.html", jogo=jogo, is_admin=is_admin())

@app.route("/deletar/<int:id>", methods=["GET", "POST"])
def deletar(id):
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    if not is_admin():
        flash('Apenas administradores podem excluir videogames!', 'error')
        return redirect(url_for('home'))
    
    database.deletar_videogame(id)
    flash('Videogame deletado com sucesso!', 'success')
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)