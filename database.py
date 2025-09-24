import sqlite3

def conectar():
    return sqlite3.connect("banco.db")

def criar_tabelas():
    conn = conectar()
    cursor = conn.cursor()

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

    conn.commit()
    conn.close()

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
