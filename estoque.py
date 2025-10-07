import sqlite3
from sqlite3 import IntegrityError

DB_FILENAME = "estoque.db"

def get_connection():
    conn = sqlite3.connect(DB_FILENAME)
    conn.row_factory = sqlite3.Row
    return conn

def criar_tabela(conn):
    sql = """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL UNIQUE,
        quantidade INTEGER NOT NULL,
        preco REAL NOT NULL
    );
    """
    conn.execute(sql)
    conn.commit()

def criar_produto(conn, nome: str, quantidade: int, preco: float) -> int:
    if not nome:
        raise ValueError("Nome vazio não permitido.")
    if nome.isdigit():
        raise ValueError("O nome do produto não pode conter apenas números.")
    if quantidade <= 0:
        raise ValueError("A quantidade deve ser maior que zero.")
    if preco <= 0:
        raise ValueError("O preço deve ser maior que zero.")

    try:
        cur = conn.execute(
            "INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)",
            (nome, quantidade, preco),
        )
        conn.commit()
        return cur.lastrowid
    except IntegrityError:
        raise ValueError("Já existe um produto com esse nome.")

def listar_produtos(conn):
    cur = conn.execute("SELECT id, nome, quantidade, preco FROM produtos ORDER BY id")
    return cur.fetchall()

def obter_produto_por_id(conn, produto_id: int):
    cur = conn.execute("SELECT id, nome, quantidade, preco FROM produtos WHERE id = ?", (produto_id,))
    return cur.fetchone()

def atualizar_produto(conn, produto_id: int, nova_quantidade: int, novo_preco: float) -> bool:
    if obter_produto_por_id(conn, produto_id) is None:
        return False
    if nova_quantidade <= 0 or novo_preco <= 0:
        print("❌ A quantidade e o preço devem ser maiores que zero.")
        return False

    conn.execute(
        "UPDATE produtos SET quantidade = ?, preco = ? WHERE id = ?",
        (nova_quantidade, novo_preco, produto_id),
    )
    conn.commit()
    return True

def deletar_produto(conn, produto_id: int) -> bool:
    cur = conn.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))
    conn.commit()
    return cur.rowcount > 0

def ler_string_nao_vazia(prompt: str) -> str:
    while True:
        s = input(prompt).strip()
        if not s:
            print("Entrada vazia. Tente novamente.")
            continue
        if s.isdigit():
            print("❌ O nome do produto não pode conter apenas números.")
            continue
        return s

def ler_inteiro(prompt: str) -> int:
    while True:
        s = input(prompt).strip()
        try:
            val = int(s)
            if val <= 0:
                print("❌ O valor deve ser maior que zero.")
                continue
            return val
        except ValueError:
            print("Por favor digite um número inteiro válido.")

def ler_float(prompt: str) -> float:
    while True:
        s = input(prompt).strip()
        try:
            val = float(s)
            if val <= 0:
                print("❌ O preço deve ser maior que zero.")
                continue
            return val
        except ValueError:
            print("Por favor digite um número decimal válido.")

def mostrar_menu():
    print("\n" + "═" * 50)
    print("📦  GERENCIADOR DE ESTOQUE".center(50))
    print("═" * 50)
    print(" [1] Criar novo produto")
    print(" [2] Listar todos os produtos")
    print(" [3] Atualizar quantidade e preço de um produto")
    print(" [4] Deletar um produto por ID")
    print(" [5] Sair")
    print("═" * 50)

def formato_tabela(rows):
    if not rows:
        return "⚠️  Nenhum produto cadastrado."
    linhas = []
    linhas.append("┌────┬────────────────────────────┬──────┬──────────┐")
    linhas.append("│ ID │ NOME                       │ QTD  │  PREÇO   │")
    linhas.append("├────┼────────────────────────────┼──────┼──────────┤")
    for r in rows:
        nome_formatado = (r['nome'][:23] + "...") if len(r['nome']) > 26 else r['nome']
        linhas.append(f"│ {r['id']:>2} │ {nome_formatado:<26} │ {r['quantidade']:>4} │ R$ {r['preco']:>6.2f} │")
    linhas.append("└────┴────────────────────────────┴──────┴──────────┘")
    return "\n".join(linhas)

def main():
    conn = get_connection()
    criar_tabela(conn)

    try:
        while True:
            mostrar_menu()
            opc = input("Escolha uma opção (1-5): ").strip()
            if opc == "1":
                try:
                    nome = ler_string_nao_vazia("Nome do produto: ")
                    quantidade = ler_inteiro("Quantidade (inteiro > 0): ")
                    preco = ler_float("Preço (ex.: 12.50): ")
                    novo_id = criar_produto(conn, nome, quantidade, preco)
                    print(f"\n✅ Produto criado com sucesso! ID = {novo_id}")
                except ValueError as e:
                    print(f"Erro: {e}")

            elif opc == "2":
                rows = listar_produtos(conn)
                print("\n" + formato_tabela(rows))

            elif opc == "3":
                produto_id = ler_inteiro("ID do produto a atualizar: ")
                produto = obter_produto_por_id(conn, produto_id)
                if produto is None:
                    print("❌ ID não encontrado.")
                else:
                    print(f"Produto atual: {produto['nome']} | Qtd: {produto['quantidade']} | Preço: R$ {produto['preco']:.2f}")
                    nova_qtd = ler_inteiro("Nova quantidade (>0): ")
                    novo_preco = ler_float("Novo preço (>0): ")
                    ok = atualizar_produto(conn, produto_id, nova_qtd, novo_preco)
                    if ok:
                        print("✅ Produto atualizado com sucesso.")
                    else:
                        print("❌ Falha ao atualizar (valores inválidos ou ID não existe).")

            elif opc == "4":
                produto_id = ler_inteiro("ID do produto a deletar: ")
                produto = obter_produto_por_id(conn, produto_id)
                if produto is None:
                    print("❌ ID não encontrado. Nada foi deletado.")
                else:
                    confirmado = input(f"Confirma exclusão do produto '{produto['nome']}' (ID {produto_id})? (s/N): ").strip().lower()
                    if confirmado == "s":
                        ok = deletar_produto(conn, produto_id)
                        if ok:
                            print("🗑️  Produto deletado com sucesso.")
                        else:
                            print("❌ Falha ao deletar.")
                    else:
                        print("Operação cancelada.")

            elif opc == "5":
                print("👋 Saindo do sistema... Até logo!")
                break
            else:
                print("❌ Opção inválida. Digite um número de 1 a 5.")

    except KeyboardInterrupt:
        print("\nInterrompido pelo usuário. Saindo...")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
