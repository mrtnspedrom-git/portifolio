"""
Sistema de Controle de Estoque e Ponto de Reposição
Almoxarifado de Tecnologia da Faculdade
Persistência em arquivo CSV (estoque.csv)
Ordenação com Bubble Sort implementado manualmente
"""

import os
import csv

ARQUIVO_CSV = "estoque.csv"


# ═══════════════════════════════════════════════════════════
#  PERSISTÊNCIA (Carregar / Salvar CSV)
# ═══════════════════════════════════════════════════════════

def carregar_estoque():
    """Carrega os produtos do arquivo CSV. Retorna lista vazia se não existir."""
    produtos = []
    if not os.path.exists(ARQUIVO_CSV):
        print("\n📂 Arquivo 'estoque.csv' não encontrado. Iniciando estoque vazio.")
        return produtos

    try:
        with open(ARQUIVO_CSV, "r", encoding="utf-8", newline="") as f:
            leitor = csv.reader(f)
            cabecalho = next(leitor, None)  # pula o cabeçalho
            for linha in leitor:
                if len(linha) < 5:
                    continue
                produto = {
                    "id": int(linha[0]),
                    "nome": linha[1].strip(),
                    "quantidade": int(linha[2]),
                    "estoque_minimo": int(linha[3]),
                    "preco": float(linha[4]),
                }
                produtos.append(produto)
        print(f"\n✅ Estoque carregado de '{ARQUIVO_CSV}' — {len(produtos)} produto(s) encontrado(s).")
    except Exception as e:
        print(f"\n⚠️  Erro ao ler '{ARQUIVO_CSV}': {e}")
        print("    Iniciando com estoque vazio.")
        produtos = []
    return produtos


def salvar_estoque(produtos):
    """Salva a lista de produtos no arquivo CSV."""
    with open(ARQUIVO_CSV, "w", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["id", "nome", "quantidade", "estoque_minimo", "preco"])
        for p in produtos:
            escritor.writerow([p["id"], p["nome"], p["quantidade"], p["estoque_minimo"], p["preco"]])


# ═══════════════════════════════════════════════════════════
#  ORDENAÇÃO — Bubble Sort (implementação manual)
# ═══════════════════════════════════════════════════════════

def bubble_sort(lista, chave):
    """
    Ordena uma lista de dicionários usando Bubble Sort.
    'chave' pode ser 'nome' (ordena alfabeticamente) ou 'id' (ordena por código).
    Retorna uma CÓPIA ordenada para não alterar a lista original.
    """
    copia = list(lista)  # cria cópia rasa
    n = len(copia)
    for i in range(n - 1):
        trocou = False
        for j in range(n - 1 - i):
            # Para comparação de nomes, usa .lower() para ignorar maiúsculas
            val_a = copia[j][chave]
            val_b = copia[j + 1][chave]
            if isinstance(val_a, str):
                val_a = val_a.lower()
                val_b = val_b.lower()
            if val_a > val_b:
                copia[j], copia[j + 1] = copia[j + 1], copia[j]
                trocou = True
        if not trocou:
            break  # já está ordenado, sai mais cedo
    return copia


# ═══════════════════════════════════════════════════════════
#  BUSCA por ID
# ═══════════════════════════════════════════════════════════

def buscar_por_id(produtos, codigo):
    """Busca um produto pelo ID. Retorna o produto ou None."""
    for produto in produtos:
        if produto["id"] == codigo:
            return produto
    return None


# ═══════════════════════════════════════════════════════════
#  FUNÇÕES DO MENU
# ═══════════════════════════════════════════════════════════

def cadastrar_produto(produtos):
    """Cadastra um novo produto com validações."""
    print("\n" + "─" * 50)
    print("  📦  CADASTRAR NOVO PRODUTO")
    print("─" * 50)

    # --- ID ---
    try:
        codigo = int(input("  Código ID (inteiro): "))
    except ValueError:
        print("\n  ❌ ID inválido! Deve ser um número inteiro.")
        return

    if buscar_por_id(produtos, codigo) is not None:
        print(f"\n  ❌ Já existe um produto com o ID {codigo}! IDs duplicados não são permitidos.")
        return

    # --- Nome ---
    nome = input("  Nome do Produto: ").strip()
    if not nome:
        print("\n  ❌ O nome do produto não pode ser vazio!")
        return

    # --- Quantidade ---
    try:
        quantidade = int(input("  Quantidade Atual: "))
        if quantidade < 0:
            print("\n  ❌ A quantidade não pode ser negativa!")
            return
    except ValueError:
        print("\n  ❌ Quantidade inválida! Deve ser um número inteiro.")
        return

    # --- Estoque Mínimo ---
    try:
        estoque_minimo = int(input("  Estoque Mínimo (alerta): "))
        if estoque_minimo < 0:
            print("\n  ❌ O estoque mínimo não pode ser negativo!")
            return
    except ValueError:
        print("\n  ❌ Valor inválido! Deve ser um número inteiro.")
        return

    # --- Preço ---
    try:
        preco = float(input("  Preço Unitário (R$): "))
        if preco < 0:
            print("\n  ❌ O preço não pode ser negativo!")
            return
    except ValueError:
        print("\n  ❌ Preço inválido! Use ponto como separador decimal (ex: 59.90).")
        return

    produto = {
        "id": codigo,
        "nome": nome,
        "quantidade": quantidade,
        "estoque_minimo": estoque_minimo,
        "preco": preco,
    }
    produtos.append(produto)

    print(f"\n  ✅ Produto '{nome}' (ID: {codigo}) cadastrado com sucesso!")

    # Alerta imediato se já estiver abaixo do mínimo
    if quantidade <= estoque_minimo:
        print(f"  🚨 ATENÇÃO: Este produto já está em nível de alerta! ({quantidade} ≤ {estoque_minimo})")


def registrar_movimentacao(produtos):
    """Registra entrada ou saída de estoque."""
    print("\n" + "─" * 50)
    print("  📋  REGISTRAR MOVIMENTAÇÃO")
    print("─" * 50)

    if not produtos:
        print("\n  ⚠️  Nenhum produto cadastrado ainda.")
        return

    # --- Buscar produto ---
    try:
        codigo = int(input("  ID do Produto: "))
    except ValueError:
        print("\n  ❌ ID inválido! Deve ser um número inteiro.")
        return

    produto = buscar_por_id(produtos, codigo)
    if produto is None:
        print(f"\n  ❌ Produto com ID {codigo} não encontrado no estoque!")
        return

    print(f"\n  📦 Produto encontrado: {produto['nome']}")
    print(f"     Quantidade atual: {produto['quantidade']} unidades")

    # --- Tipo de movimentação ---
    tipo = input("\n  Tipo de movimentação — [E]ntrada ou [S]aída: ").strip().upper()

    if tipo not in ("E", "S"):
        print("\n  ❌ Opção inválida! Digite 'E' para entrada ou 'S' para saída.")
        return

    # --- Quantidade ---
    try:
        qtd = int(input("  Quantidade: "))
        if qtd <= 0:
            print("\n  ❌ A quantidade deve ser um número positivo!")
            return
    except ValueError:
        print("\n  ❌ Quantidade inválida!")
        return

    # --- Processar ---
    if tipo == "E":
        produto["quantidade"] += qtd
        print(f"\n  ✅ ENTRADA registrada! +{qtd} unidades de '{produto['nome']}'.")
    else:
        if qtd > produto["quantidade"]:
            print(f"\n  ❌ Estoque insuficiente! Você tem apenas {produto['quantidade']} unidade(s).")
            print(f"     Não é possível retirar {qtd}. O estoque não pode ficar negativo.")
            return
        produto["quantidade"] -= qtd
        print(f"\n  ✅ SAÍDA registrada! -{qtd} unidades de '{produto['nome']}'.")

    print(f"     Estoque atualizado: {produto['quantidade']} unidades")

    # Alerta automático pós-movimentação
    if produto["quantidade"] <= produto["estoque_minimo"]:
        print(f"\n  🚨 ALERTA DE REPOSIÇÃO: '{produto['nome']}' está com estoque baixo!")
        print(f"     Atual: {produto['quantidade']} | Mínimo: {produto['estoque_minimo']}")


def relatorio_geral(produtos):
    """Exibe o relatório geral com opção de ordenação via Bubble Sort."""
    print("\n" + "═" * 90)
    print("  📊  RELATÓRIO GERAL DO ESTOQUE")
    print("═" * 90)

    if not produtos:
        print("\n  ⚠️  Nenhum produto cadastrado.")
        print("═" * 90)
        return

    print("\n  Ordenar por:")
    print("    [1] Nome (A → Z)")
    print("    [2] Código ID (crescente)")
    opcao = input("  Escolha: ").strip()

    if opcao == "1":
        lista_ordenada = bubble_sort(produtos, "nome")
        criterio = "Nome (A → Z)"
    elif opcao == "2":
        lista_ordenada = bubble_sort(produtos, "id")
        criterio = "ID (crescente)"
    else:
        lista_ordenada = list(produtos)
        criterio = "ordem de cadastro"

    print(f"\n  📌 Ordenação: {criterio}")
    print(f"  {'─' * 86}")
    print(f"  {'ID':>6}  │ {'Nome':<30} │ {'Qtd':>6} │ {'Mín':>6} │ {'Preço (R$)':>12} │ {'Valor Total':>12} │ Status")
    print(f"  {'─' * 86}")

    valor_total_estoque = 0.0

    for p in lista_ordenada:
        valor_item = p["quantidade"] * p["preco"]
        valor_total_estoque += valor_item

        if p["quantidade"] <= p["estoque_minimo"]:
            status = "🚨 ALERTA"
        else:
            status = "✅ OK"

        print(
            f"  {p['id']:>6}  │ {p['nome']:<30} │ {p['quantidade']:>6} │ "
            f"{p['estoque_minimo']:>6} │ {p['preco']:>12.2f} │ {valor_item:>12.2f} │ {status}"
        )

    print(f"  {'─' * 86}")
    print(f"  {'Total de produtos:':>40} {len(lista_ordenada)}")
    print(f"  {'Valor total em estoque:':>40} R$ {valor_total_estoque:,.2f}")
    print("═" * 90)


def painel_alertas(produtos):
    """Lista apenas os produtos em estado de alerta (quantidade <= estoque mínimo)."""
    print("\n" + "═" * 70)
    print("  🚨  PAINEL DE ALERTAS DE REPOSIÇÃO")
    print("═" * 70)

    alertas = []
    for p in produtos:
        if p["quantidade"] <= p["estoque_minimo"]:
            alertas.append(p)

    if not alertas:
        print("\n  ✅ Nenhum produto em estado de alerta. Tudo em ordem!")
        print("═" * 70)
        return

    # Ordena alertas pelo mais crítico (menor quantidade relativa ao mínimo)
    alertas = bubble_sort_criticidade(alertas)

    print(f"\n  ⚠️  {len(alertas)} produto(s) precisam de reposição:\n")
    print(f"  {'ID':>6}  │ {'Nome':<30} │ {'Atual':>6} │ {'Mínimo':>6} │ {'Faltam':>6}")
    print(f"  {'─' * 72}")

    for p in alertas:
        faltam = p["estoque_minimo"] - p["quantidade"]
        if faltam < 0:
            faltam = 0
        print(
            f"  {p['id']:>6}  │ {p['nome']:<30} │ {p['quantidade']:>6} │ "
            f"{p['estoque_minimo']:>6} │ {faltam:>6}"
        )

    print(f"  {'─' * 72}")
    print("═" * 70)


def bubble_sort_criticidade(lista):
    """
    Bubble Sort para ordenar alertas por criticidade.
    Quanto menor a quantidade em relação ao mínimo, mais crítico (aparece primeiro).
    """
    copia = list(lista)
    n = len(copia)
    for i in range(n - 1):
        trocou = False
        for j in range(n - 1 - i):
            # Diferença: quanto mais negativa, mais crítico
            dif_a = copia[j]["quantidade"] - copia[j]["estoque_minimo"]
            dif_b = copia[j + 1]["quantidade"] - copia[j + 1]["estoque_minimo"]
            if dif_a > dif_b:
                copia[j], copia[j + 1] = copia[j + 1], copia[j]
                trocou = True
        if not trocou:
            break
    return copia


# ═══════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ═══════════════════════════════════════════════════════════

def exibir_menu():
    """Exibe o menu principal."""
    print()
    print("╔═══════════════════════════════════════════════════╗")
    print("║   📦  SISTEMA DE CONTROLE DE ESTOQUE              ║")
    print("║       Almoxarifado de Tecnologia                  ║")
    print("╠═══════════════════════════════════════════════════╣")
    print("║  1. Cadastrar Novo Produto                        ║")
    print("║  2. Registrar Movimentação (Entrada/Saída)        ║")
    print("║  3. Relatório Geral do Estoque                    ║")
    print("║  4. Painel de Alertas de Reposição                ║")
    print("║  5. Salvar e Sair                                 ║")
    print("╚═══════════════════════════════════════════════════╝")


def main():
    """Loop principal do sistema."""
    print()
    print("=" * 55)
    print("  📦 Sistema de Controle de Estoque v1.0")
    print("  Almoxarifado de Tecnologia da Faculdade")
    print("=" * 55)

    produtos = carregar_estoque()

    while True:
        exibir_menu()
        opcao = input("\n  👉 Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_produto(produtos)
        elif opcao == "2":
            registrar_movimentacao(produtos)
        elif opcao == "3":
            relatorio_geral(produtos)
        elif opcao == "4":
            painel_alertas(produtos)
        elif opcao == "5":
            salvar_estoque(produtos)
            print(f"\n  💾 Estoque salvo em '{ARQUIVO_CSV}' com sucesso!")
            print("  👋 Sistema encerrado. Até a próxima!\n")
            break
        else:
            print("\n  ❌ Opção inválida! Digite um número de 1 a 5.")


if __name__ == "__main__":
    main()
