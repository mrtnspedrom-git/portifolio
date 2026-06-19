"""
Sistema de Bilheteria - Teatro da Universidade
10 fileiras (A-J) × 15 assentos (1-15)
Persistência em arquivo teatro.txt
"""

import os

FILEIRAS = list("ABCDEFGHIJ")
NUM_ASSENTOS = 15
PRECO_INGRESSO = 40.00
ARQUIVO = "teatro.txt"


def criar_sala_vazia():
    """Cria a matriz 10x15 com todos os assentos livres ('.')."""
    return {fileira: ["." for _ in range(NUM_ASSENTOS)] for fileira in FILEIRAS}


def carregar_sala():
    """Tenta carregar o estado do arquivo. Se não existir, retorna sala vazia."""
    if not os.path.exists(ARQUIVO):
        print("\n📂 Arquivo 'teatro.txt' não encontrado. Iniciando teatro vazio.")
        return criar_sala_vazia()

    sala = {}
    try:
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if not linha:
                    continue
                partes = linha.split(":")
                fileira = partes[0].strip().upper()
                assentos = partes[1].strip().split()
                if fileira in FILEIRAS and len(assentos) == NUM_ASSENTOS:
                    sala[fileira] = assentos
        # Verifica se todas as fileiras foram carregadas
        for fil in FILEIRAS:
            if fil not in sala:
                sala[fil] = ["." for _ in range(NUM_ASSENTOS)]
        print("\n✅ Mapa de assentos carregado de 'teatro.txt' com sucesso!")
    except Exception:
        print("\n⚠️  Erro ao ler 'teatro.txt'. Iniciando teatro vazio.")
        sala = criar_sala_vazia()
    return sala


def salvar_sala(sala):
    """Salva o estado atual no arquivo teatro.txt."""
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        for fileira in FILEIRAS:
            f.write(f"{fileira}: {' '.join(sala[fileira])}\n")


def exibir_mapa(sala):
    """Exibe o mapa visual da sala no terminal."""
    print()
    print("=" * 58)
    print("              🎭  MAPA DO TEATRO  🎭")
    print("=" * 58)
    print()

    # Cabeçalho das colunas
    header = "     " + "".join(f"{i:>4}" for i in range(1, NUM_ASSENTOS + 1))
    print(header)
    print("     " + "─" * (NUM_ASSENTOS * 4))

    for fileira in FILEIRAS:
        assentos_str = ""
        for assento in sala[fileira]:
            if assento == "X":
                assentos_str += " [X]"
            else:
                assentos_str += " [ ]"
        print(f"  {fileira}  {assentos_str}")

    print("     " + "─" * (NUM_ASSENTOS * 4))
    print()
    print("  Legenda:  [ ] = Livre    [X] = Ocupado")
    print("=" * 58)


def validar_entrada(entrada):
    """
    Valida a entrada no formato 'F-N' (ex: C-12).
    Retorna (fileira, indice) ou (None, mensagem_erro).
    """
    entrada = entrada.strip().upper()

    if "-" not in entrada:
        return None, "Formato inválido! Use o formato FILEIRA-ASSENTO (ex: C-12)."

    partes = entrada.split("-", 1)

    if len(partes) != 2:
        return None, "Formato inválido! Use o formato FILEIRA-ASSENTO (ex: C-12)."

    fileira = partes[0].strip()
    num_str = partes[1].strip()

    if fileira not in FILEIRAS:
        return None, f"Fileira '{fileira}' não existe! As fileiras vão de A a J."

    try:
        num = int(num_str)
    except ValueError:
        return None, f"'{num_str}' não é um número válido de assento!"

    if num < 1 or num > NUM_ASSENTOS:
        return None, f"Assento {num} não existe! Os assentos vão de 1 a {NUM_ASSENTOS}."

    return (fileira, num - 1), None  # índice 0-based


def reservar_assento(sala):
    """Realiza a reserva de um assento."""
    print("\n--- 🎟️  RESERVAR ASSENTO ---")
    entrada = input("Digite o assento (ex: C-12): ")

    resultado, erro = validar_entrada(entrada)
    if erro:
        print(f"\n❌ {erro}")
        return

    fileira, idx = resultado
    num_assento = idx + 1

    if sala[fileira][idx] == "X":
        print(f"\n⚠️  O assento {fileira}-{num_assento} já está OCUPADO! Escolha outro.")
        return

    sala[fileira][idx] = "X"
    print(f"\n✅ Assento {fileira}-{num_assento} reservado com sucesso!")


def cancelar_reserva(sala):
    """Cancela a reserva de um assento."""
    print("\n--- 🔄 CANCELAR RESERVA ---")
    entrada = input("Digite o assento para cancelar (ex: C-12): ")

    resultado, erro = validar_entrada(entrada)
    if erro:
        print(f"\n❌ {erro}")
        return

    fileira, idx = resultado
    num_assento = idx + 1

    if sala[fileira][idx] == ".":
        print(f"\n⚠️  O assento {fileira}-{num_assento} já está LIVRE! Não há reserva para cancelar.")
        return

    sala[fileira][idx] = "."
    print(f"\n✅ Reserva do assento {fileira}-{num_assento} cancelada com sucesso!")


def relatorio_ocupacao(sala):
    """Exibe o relatório de ocupação e receita."""
    total = len(FILEIRAS) * NUM_ASSENTOS
    ocupados = sum(1 for f in FILEIRAS for a in sala[f] if a == "X")
    livres = total - ocupados
    receita = ocupados * PRECO_INGRESSO
    percentual = (ocupados / total) * 100

    print()
    print("=" * 45)
    print("        📊  RELATÓRIO DE OCUPAÇÃO")
    print("=" * 45)
    print(f"  Total de assentos:    {total}")
    print(f"  Assentos ocupados:    {ocupados}")
    print(f"  Assentos livres:      {livres}")
    print(f"  Taxa de ocupação:     {percentual:.1f}%")
    print(f"  Receita total:        R$ {receita:,.2f}")
    print("=" * 45)


def exibir_menu():
    """Exibe o menu principal."""
    print()
    print("╔══════════════════════════════════════════╗")
    print("║   🎭  BILHETERIA - TEATRO UNIVERSITÁRIO  ║")
    print("╠══════════════════════════════════════════╣")
    print("║  1. Visualizar Mapa de Assentos          ║")
    print("║  2. Reservar Assento                     ║")
    print("║  3. Cancelar Reserva                     ║")
    print("║  4. Relatório de Ocupação                ║")
    print("║  5. Salvar e Sair                        ║")
    print("╚══════════════════════════════════════════╝")


def main():
    """Loop principal do sistema."""
    print("\n🎭 Bem-vindo ao Sistema de Bilheteria do Teatro Universitário!")
    sala = carregar_sala()

    while True:
        exibir_menu()
        opcao = input("\n👉 Escolha uma opção: ").strip()

        if opcao == "1":
            exibir_mapa(sala)
        elif opcao == "2":
            reservar_assento(sala)
        elif opcao == "3":
            cancelar_reserva(sala)
        elif opcao == "4":
            relatorio_ocupacao(sala)
        elif opcao == "5":
            salvar_sala(sala)
            print("\n💾 Dados salvos em 'teatro.txt' com sucesso!")
            print("👋 Obrigado por usar o sistema. Até a próxima!\n")
            break
        else:
            print("\n❌ Opção inválida! Digite um número de 1 a 5.")


if __name__ == "__main__":
    main()
