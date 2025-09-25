import sqlite3
import hashlib

def conectar():
    return sqlite3.connect("banco.db")

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()

    # Tabela de usuários (com verificação de colunas existentes)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    # Tabela de videogames
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS videogames (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            fabricante TEXT NOT NULL,
            ano INTEGER NOT NULL,
            preco TEXT NOT NULL,
            unidades TEXT NOT NULL,
            imagem TEXT NOT NULL
        )
    """)

    # Verificar se a coluna 'role' existe, se não, adicionar
    try:
        cursor.execute("SELECT role FROM usuarios LIMIT 1")
    except sqlite3.OperationalError:
        # A coluna role não existe, então adicionamos
        cursor.execute("ALTER TABLE usuarios ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")

    # Criar usuário admin padrão se não existir
    cursor.execute("SELECT * FROM usuarios WHERE usuario = 'admin'")
    if not cursor.fetchone():
        senha_hash = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute("""
            INSERT INTO usuarios (usuario, email, senha, role)
            VALUES (?, ?, ?, ?)
        """, ("admin", "admin@gamepedia.com", senha_hash, "admin"))

    conn.commit()
    conn.close()

def migrar_usuarios_existentes():
    """Migra usuários existentes para terem role 'user'"""
    conn = conectar()
    cursor = conn.cursor()
    
    try:
        # Atualiza todos os usuários existentes para ter role 'user'
        cursor.execute("UPDATE usuarios SET role = 'user' WHERE role IS NULL OR role = ''")
        conn.commit()
    except sqlite3.OperationalError:
        # Se a coluna não existir ainda, será criada na próxima execução
        pass
    finally:
        conn.close()

def inserir_usuario(usuario, email, senha, role='user'):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO usuarios (usuario, email, senha, role)
            VALUES (?, ?, ?, ?)
        """, (usuario, email, senha, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def buscar_usuario(usuario_ou_email):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE usuario = ? OR email = ?", (usuario_ou_email, usuario_ou_email))
    usuario = cursor.fetchone()
    conn.close()
    return usuario

def verificar_usuario_existe(usuario, email):
    """Verifica se usuário ou email já existem"""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE usuario = ? OR email = ?", (usuario, email))
    existe = cursor.fetchone() is not None
    conn.close()
    return existe

def inserir_videogame(nome, fabricante, ano, preco, unidades, imagem):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO videogames (nome, fabricante, ano, preco, unidades, imagem)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (nome, fabricante, ano, preco, unidades, imagem))
    conn.commit()
    conn.close()

def listar_videogames():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM videogames ORDER BY ano ASC")
    jogos = cursor.fetchall()
    conn.close()
    return jogos

def atualizar_videogame(id, nome, fabricante, ano, preco, unidades, imagem):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE videogames
        SET nome=?, fabricante=?, ano=?, preco=?, unidades=?, imagem=?
        WHERE id=?
    """, (nome, fabricante, ano, preco, unidades, imagem, id))
    conn.commit()
    conn.close()

def deletar_videogame(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM videogames WHERE id=?", (id,))
    conn.commit()
    conn.close()

def buscar_videogame(id):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM videogames WHERE id = ?", (id,))
    jogo = cursor.fetchone()
    conn.close()
    return jogo