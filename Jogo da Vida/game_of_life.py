"""
Jogo da Vida de Conway — Simulador de Autômatos Celulares
Grade configurável, padrões famosos, simulação contínua e passo a passo.
Persistência de estado em arquivo de texto.
"""

import os
import time
import random
import copy

ARQUIVO_ESTADO = "game_of_life_estado.txt"

# ═══════════════════════════════════════════════════════════
#  PADRÕES FAMOSOS (coordenadas relativas ao centro)
# ═══════════════════════════════════════════════════════════

PADROES = {
    "glider": {
        "nome": "Glider (Planador)",
        "desc": "Se desloca diagonalmente pela grade.",
        "celulas": [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    },
    "blinker": {
        "nome": "Blinker (Piscante)",
        "desc": "Oscila entre horizontal e vertical (período 2).",
        "celulas": [(0, 0), (0, 1), (0, 2)],
    },
    "toad": {
        "nome": "Toad (Sapo)",
        "desc": "Oscilador de período 2.",
        "celulas": [(0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)],
    },
    "beacon": {
        "nome": "Beacon (Farol)",
        "desc": "Oscilador de período 2 formado por dois blocos.",
        "celulas": [(0, 0), (0, 1), (1, 0), (1, 1), (2, 2), (2, 3), (3, 2), (3, 3)],
    },
    "lwss": {
        "nome": "LWSS (Nave Espacial Leve)",
        "desc": "Se desloca horizontalmente pela grade.",
        "celulas": [
            (0, 1), (0, 4),
            (1, 0),
            (2, 0), (2, 4),
            (3, 0), (3, 1), (3, 2), (3, 3),
        ],
    },
    "pulsar": {
        "nome": "Pulsar",
        "desc": "Oscilador de período 3, um dos mais bonitos.",
        "celulas": [
            # Quadrante superior esquerdo (replicado por simetria)
            (-6, -4), (-6, -3), (-6, -2),
            (-4, -6), (-3, -6), (-2, -6),
            (-4, -1), (-3, -1), (-2, -1),
            (-1, -4), (-1, -3), (-1, -2),
            # Quadrante superior direito
            (-6, 2), (-6, 3), (-6, 4),
            (-4, 1), (-3, 1), (-2, 1),
            (-4, 6), (-3, 6), (-2, 6),
            (-1, 2), (-1, 3), (-1, 4),
            # Quadrante inferior esquerdo
            (1, -4), (1, -3), (1, -2),
            (2, -6), (3, -6), (4, -6),
            (2, -1), (3, -1), (4, -1),
            (6, -4), (6, -3), (6, -2),
            # Quadrante inferior direito
            (1, 2), (1, 3), (1, 4),
            (2, 1), (3, 1), (4, 1),
            (2, 6), (3, 6), (4, 6),
            (6, 2), (6, 3), (6, 4),
        ],
    },
    "glider_gun": {
        "nome": "Gosper Glider Gun",
        "desc": "Gera Gliders infinitamente! Precisa de grade >= 40x40.",
        "celulas": [
            # Bloco esquerdo
            (5, 1), (5, 2), (6, 1), (6, 2),
            # Parte esquerda do canhão
            (5, 11), (6, 11), (7, 11),
            (4, 12), (8, 12),
            (3, 13), (9, 13),
            (3, 14), (9, 14),
            (6, 15),
            (4, 16), (8, 16),
            (5, 17), (6, 17), (7, 17),
            (6, 18),
            # Parte direita do canhão
            (3, 21), (4, 21), (5, 21),
            (3, 22), (4, 22), (5, 22),
            (2, 23), (6, 23),
            (1, 25), (2, 25), (6, 25), (7, 25),
            # Bloco direito
            (3, 35), (4, 35), (3, 36), (4, 36),
        ],
    },
}


# ═══════════════════════════════════════════════════════════
#  FUNÇÕES DA GRADE
# ═══════════════════════════════════════════════════════════

def criar_grade(linhas, colunas):
    """Cria uma grade vazia (todas as células mortas)."""
    return [[0 for _ in range(colunas)] for _ in range(linhas)]


def contar_vizinhos(grade, linha, coluna):
    """
    Conta quantos vizinhos vivos uma célula tem.
    Verifica as 8 células adjacentes (horizontal, vertical, diagonal).
    """
    linhas = len(grade)
    colunas = len(grade[0])
    contagem = 0

    for dl in range(-1, 2):       # -1, 0, +1
        for dc in range(-1, 2):   # -1, 0, +1
            if dl == 0 and dc == 0:
                continue  # pula a própria célula

            nl = linha + dl
            nc = coluna + dc

            # Verifica se está dentro dos limites da grade
            if 0 <= nl < linhas and 0 <= nc < colunas:
                contagem += grade[nl][nc]

    return contagem


def proxima_geracao(grade):
    """
    Calcula a próxima geração aplicando as regras de Conway.
    IMPORTANTE: Usa uma cópia da grade para que o cálculo de cada célula
    se baseie no estado ATUAL, não no estado já modificado.
    """
    linhas = len(grade)
    colunas = len(grade[0])

    # Cria uma nova grade (cópia independente) para o próximo estado
    nova_grade = criar_grade(linhas, colunas)

    for l in range(linhas):
        for c in range(colunas):
            vizinhos = contar_vizinhos(grade, l, c)
            celula_atual = grade[l][c]

            if celula_atual == 1:
                # Regra 1 - Subpopulação: < 2 vizinhos → morre
                # Regra 2 - Sobrevivência: 2 ou 3 vizinhos → sobrevive
                # Regra 3 - Superpopulação: > 3 vizinhos → morre
                if vizinhos == 2 or vizinhos == 3:
                    nova_grade[l][c] = 1
                else:
                    nova_grade[l][c] = 0
            else:
                # Regra 4 - Reprodução: exatamente 3 vizinhos → nasce
                if vizinhos == 3:
                    nova_grade[l][c] = 1

    return nova_grade


def contar_vivas(grade):
    """Conta o total de células vivas na grade."""
    total = 0
    for linha in grade:
        for celula in linha:
            total += celula
    return total


# ═══════════════════════════════════════════════════════════
#  EXIBIÇÃO
# ═══════════════════════════════════════════════════════════

def limpar_tela():
    """Limpa o terminal."""
    os.system("cls" if os.name == "nt" else "clear")


def exibir_grade(grade, geracao, vivas):
    """Exibe a grade no terminal com cabeçalhos."""
    linhas = len(grade)
    colunas = len(grade[0])

    print(f"  🦠 Jogo da Vida de Conway │ Geração: {geracao} │ Células vivas: {vivas}")
    print(f"  {'─' * (colunas * 4 + 4)}")

    # Cabeçalho de colunas
    header = "     "
    for c in range(colunas):
        header += f"{c:>3} "
    print(header)

    for l in range(linhas):
        linha_str = f"  {l:>2} "
        for c in range(colunas):
            if grade[l][c] == 1:
                linha_str += " [#]"
            else:
                linha_str += " [ ]"
        print(linha_str)

    print(f"  {'─' * (colunas * 4 + 4)}")


# ═══════════════════════════════════════════════════════════
#  INICIALIZAÇÃO
# ═══════════════════════════════════════════════════════════

def inicializacao_manual(grade):
    """Permite ao usuário inserir coordenadas manualmente."""
    linhas = len(grade)
    colunas = len(grade[0])

    print(f"\n  Grade: {linhas}x{colunas}")
    print(f"  Linhas: 0 a {linhas - 1} │ Colunas: 0 a {colunas - 1}")
    print("  Digite as coordenadas no formato: LINHA,COLUNA (ex: 5,7)")
    print("  Digite 'ok' para finalizar.\n")

    while True:
        entrada = input("  Coordenada (ou 'ok'): ").strip().lower()
        if entrada == "ok":
            break

        try:
            partes = entrada.split(",")
            l = int(partes[0].strip())
            c = int(partes[1].strip())
        except (ValueError, IndexError):
            print("  ❌ Formato inválido! Use LINHA,COLUNA (ex: 5,7)")
            continue

        if l < 0 or l >= linhas or c < 0 or c >= colunas:
            print(f"  ❌ Fora dos limites! Linha: 0-{linhas - 1}, Coluna: 0-{colunas - 1}")
            continue

        if grade[l][c] == 1:
            print(f"  ⚠️  Célula ({l},{c}) já está viva.")
        else:
            grade[l][c] = 1
            print(f"  ✅ Célula ({l},{c}) agora está viva.")

    return grade


def inicializacao_padrao(grade):
    """Permite escolher um padrão famoso."""
    linhas = len(grade)
    colunas = len(grade[0])
    centro_l = linhas // 2
    centro_c = colunas // 2

    print("\n  📚 Padrões Famosos Disponíveis:\n")
    lista_padroes = list(PADROES.keys())
    for i, chave in enumerate(lista_padroes, 1):
        p = PADROES[chave]
        print(f"    {i}. {p['nome']}")
        print(f"       {p['desc']}\n")

    try:
        escolha = int(input("  Escolha o número do padrão: "))
    except ValueError:
        print("  ❌ Opção inválida!")
        return grade

    if escolha < 1 or escolha > len(lista_padroes):
        print("  ❌ Opção inválida!")
        return grade

    chave = lista_padroes[escolha - 1]
    padrao = PADROES[chave]

    # Coloca o padrão centralizado na grade
    celulas_colocadas = 0
    for (dl, dc) in padrao["celulas"]:
        nl = centro_l + dl
        nc = centro_c + dc
        if 0 <= nl < linhas and 0 <= nc < colunas:
            grade[nl][nc] = 1
            celulas_colocadas += 1

    print(f"\n  ✅ Padrão '{padrao['nome']}' carregado! ({celulas_colocadas} células vivas)")

    if celulas_colocadas < len(padrao["celulas"]):
        fora = len(padrao["celulas"]) - celulas_colocadas
        print(f"  ⚠️  {fora} célula(s) ficaram fora dos limites da grade.")
        print("     Considere usar uma grade maior para este padrão.")

    return grade


def inicializacao_aleatoria(grade):
    """Preenche a grade aleatoriamente."""
    linhas = len(grade)
    colunas = len(grade[0])

    try:
        densidade = int(input("  Densidade de células vivas (% de 1 a 80): "))
        if densidade < 1 or densidade > 80:
            print("  ⚠️  Usando densidade padrão de 30%.")
            densidade = 30
    except ValueError:
        print("  ⚠️  Usando densidade padrão de 30%.")
        densidade = 30

    total_celulas = linhas * colunas
    celulas_vivas = int(total_celulas * densidade / 100)

    # Gera posições aleatórias sem repetição
    posicoes = []
    for l in range(linhas):
        for c in range(colunas):
            posicoes.append((l, c))

    random.shuffle(posicoes)

    for i in range(celulas_vivas):
        l, c = posicoes[i]
        grade[l][c] = 1

    print(f"\n  ✅ Grade preenchida aleatoriamente! {celulas_vivas} células vivas ({densidade}%).")
    return grade


def carregar_de_arquivo(grade):
    """Carrega o estado de um arquivo de texto salvo anteriormente."""
    nome_arquivo = input("  Nome do arquivo (ex: game_of_life_estado.txt): ").strip()
    if not nome_arquivo:
        nome_arquivo = ARQUIVO_ESTADO

    if not os.path.exists(nome_arquivo):
        print(f"\n  ❌ Arquivo '{nome_arquivo}' não encontrado!")
        return grade, False

    try:
        with open(nome_arquivo, "r", encoding="utf-8") as f:
            linhas_arq = f.readlines()

        nova_grade = []
        for linha in linhas_arq:
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            fila = []
            for char in linha.split():
                fila.append(int(char))
            nova_grade.append(fila)

        if len(nova_grade) > 0 and len(nova_grade[0]) > 0:
            vivas = sum(sum(fila) for fila in nova_grade)
            print(f"\n  ✅ Estado carregado de '{nome_arquivo}'!")
            print(f"     Grade: {len(nova_grade)}x{len(nova_grade[0])} │ Células vivas: {vivas}")
            return nova_grade, True
        else:
            print("\n  ❌ Arquivo vazio ou formato inválido!")
            return grade, False

    except Exception as e:
        print(f"\n  ❌ Erro ao carregar: {e}")
        return grade, False


# ═══════════════════════════════════════════════════════════
#  SALVAR ESTADO
# ═══════════════════════════════════════════════════════════

def salvar_estado(grade, geracao):
    """Salva o estado atual da grade em arquivo de texto."""
    with open(ARQUIVO_ESTADO, "w", encoding="utf-8") as f:
        f.write(f"# Jogo da Vida de Conway — Geração {geracao}\n")
        f.write(f"# Grade: {len(grade)}x{len(grade[0])}\n")
        f.write(f"# Células vivas: {contar_vivas(grade)}\n")
        for fila in grade:
            f.write(" ".join(str(c) for c in fila) + "\n")

    print(f"\n  💾 Estado salvo em '{ARQUIVO_ESTADO}' (Geração {geracao}).")


# ═══════════════════════════════════════════════════════════
#  MODOS DE SIMULAÇÃO
# ═══════════════════════════════════════════════════════════

def simulacao_continua(grade, geracao_inicial):
    """Executa a simulação automaticamente com pausa entre gerações."""
    try:
        velocidade = float(input("  Velocidade (segundos entre gerações, ex: 0.3): "))
        if velocidade <= 0:
            velocidade = 0.3
    except ValueError:
        velocidade = 0.3

    try:
        max_geracoes = int(input("  Máximo de gerações (0 = infinito): "))
        if max_geracoes < 0:
            max_geracoes = 0
    except ValueError:
        max_geracoes = 0

    geracao = geracao_inicial
    print("\n  ▶️  Simulação contínua iniciada! Pressione Ctrl+C para parar.\n")
    time.sleep(1)

    try:
        while True:
            limpar_tela()
            vivas = contar_vivas(grade)
            exibir_grade(grade, geracao, vivas)
            print(f"\n  ⏱️  Velocidade: {velocidade}s │ Pressione Ctrl+C para parar")

            if vivas == 0:
                print("\n  💀 Todas as células morreram! Simulação encerrada.")
                break

            if max_geracoes > 0 and geracao >= geracao_inicial + max_geracoes:
                print(f"\n  🏁 Limite de {max_geracoes} gerações atingido!")
                break

            grade = proxima_geracao(grade)
            geracao += 1
            time.sleep(velocidade)

    except KeyboardInterrupt:
        print("\n\n  ⏸️  Simulação pausada pelo usuário.")

    return grade, geracao


def simulacao_passo_a_passo(grade, geracao_inicial):
    """Avança uma geração por vez, esperando o Enter do usuário."""
    geracao = geracao_inicial
    print("\n  ⏯️  Modo passo a passo. Pressione Enter para avançar ou 'q' para voltar ao menu.\n")
    time.sleep(0.5)

    while True:
        limpar_tela()
        vivas = contar_vivas(grade)
        exibir_grade(grade, geracao, vivas)

        if vivas == 0:
            print("\n  💀 Todas as células morreram!")
            input("  Pressione Enter para voltar ao menu...")
            break

        entrada = input("\n  [Enter] Próxima geração │ [S] Salvar │ [Q] Voltar ao menu: ").strip().lower()

        if entrada == "q":
            break
        elif entrada == "s":
            salvar_estado(grade, geracao)
            input("  Pressione Enter para continuar...")
        else:
            grade = proxima_geracao(grade)
            geracao += 1

    return grade, geracao


# ═══════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ═══════════════════════════════════════════════════════════

def menu_inicializacao():
    """Menu para configurar a grade inicial."""
    print("\n" + "═" * 55)
    print("  🦠  JOGO DA VIDA DE CONWAY")
    print("  Simulador de Autômatos Celulares")
    print("═" * 55)

    # Tamanho da grade
    print("\n  📐 Configuração da Grade:")
    try:
        linhas = int(input("  Número de linhas (padrão 20): ") or "20")
        colunas = int(input("  Número de colunas (padrão 20): ") or "20")
        if linhas < 5:
            linhas = 5
        if colunas < 5:
            colunas = 5
        if linhas > 50:
            linhas = 50
        if colunas > 50:
            colunas = 50
    except ValueError:
        linhas, colunas = 20, 20
        print("  ⚠️  Usando tamanho padrão 20x20.")

    grade = criar_grade(linhas, colunas)
    print(f"\n  ✅ Grade {linhas}x{colunas} criada.")

    # Modo de inicialização
    print("\n  🎮 Como deseja inicializar o universo?")
    print("    1. Inserir coordenadas manualmente")
    print("    2. Carregar padrão famoso (Glider, Blinker, etc.)")
    print("    3. Gerar mapa aleatório")
    print("    4. Carregar de arquivo salvo")

    opcao = input("\n  Escolha (1-4): ").strip()

    if opcao == "1":
        grade = inicializacao_manual(grade)
    elif opcao == "2":
        grade = inicializacao_padrao(grade)
    elif opcao == "3":
        grade = inicializacao_aleatoria(grade)
    elif opcao == "4":
        grade, sucesso = carregar_de_arquivo(grade)
        if not sucesso:
            print("  Usando grade vazia.")
    else:
        print("  ❌ Opção inválida. Usando grade vazia.")

    return grade


def menu_simulacao(grade):
    """Menu principal de simulação."""
    geracao = 0

    while True:
        print()
        print("╔═══════════════════════════════════════════════════╗")
        print("║    🦠  JOGO DA VIDA — MENU DE SIMULAÇÃO           ║")
        print("╠═══════════════════════════════════════════════════╣")
        print("║  1. Iniciar Simulação Contínua (automática)       ║")
        print("║  2. Avançar Passo a Passo                         ║")
        print("║  3. Visualizar Estado Atual                       ║")
        print("║  4. Salvar Estado Atual                           ║")
        print("║  5. Resetar / Sair                                ║")
        print("╚═══════════════════════════════════════════════════╝")
        print(f"  📊 Geração atual: {geracao} │ Células vivas: {contar_vivas(grade)}")

        opcao = input("\n  👉 Escolha: ").strip()

        if opcao == "1":
            grade, geracao = simulacao_continua(grade, geracao)
        elif opcao == "2":
            grade, geracao = simulacao_passo_a_passo(grade, geracao)
        elif opcao == "3":
            limpar_tela()
            exibir_grade(grade, geracao, contar_vivas(grade))
            input("\n  Pressione Enter para voltar ao menu...")
        elif opcao == "4":
            salvar_estado(grade, geracao)
        elif opcao == "5":
            salvar_opcao = input("\n  Deseja salvar antes de sair? (S/N): ").strip().upper()
            if salvar_opcao == "S":
                salvar_estado(grade, geracao)
            print("\n  👋 Simulação encerrada. Até a próxima!\n")
            break
        else:
            print("\n  ❌ Opção inválida! Digite um número de 1 a 5.")


def main():
    """Ponto de entrada principal."""
    grade = menu_inicializacao()
    menu_simulacao(grade)


if __name__ == "__main__":
    main()
