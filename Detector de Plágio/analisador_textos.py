"""
Analisador Estatístico de Textos e Detecção de Plágio Estilístico
Extrai métricas linguísticas e compara estilos de escrita entre autores.
Persistência da base de dados em JSON.
"""

import os
import json
import string
import math
from datetime import datetime

ARQUIVO_BASE = "base_autores.json"

# Stop words comuns do Português
STOP_WORDS = {
    "a", "o", "e", "de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas",
    "um", "uma", "uns", "umas", "por", "para", "com", "sem", "sob", "sobre",
    "que", "se", "não", "mais", "muito", "como", "mas", "ao", "aos", "às",
    "ou", "já", "eu", "tu", "ele", "ela", "nós", "vós", "eles", "elas",
    "me", "te", "lhe", "nos", "vos", "lhes", "meu", "minha", "teu", "tua",
    "seu", "sua", "este", "esta", "esse", "essa", "aquele", "aquela",
    "isto", "isso", "aquilo", "foi", "ser", "ter", "há", "são", "está",
    "era", "tem", "foi", "bem", "quando", "mesmo", "depois", "entre",
    "até", "também", "onde", "então", "ainda", "porque", "pois", "nem",
    "todo", "toda", "todos", "todas", "cada", "qual", "quem", "seus", "suas",
    "num", "numa", "pelo", "pela", "pelos", "pelas", "essa", "esse",
    "às", "à", "é", "os", "as", "lo", "la", "los", "las",
}


# ═══════════════════════════════════════════════════════════
#  MOTOR DE ANÁLISE — PROCESSAMENTO DO TEXTO
# ═══════════════════════════════════════════════════════════

def limpar_texto(texto):
    """Remove caracteres especiais e converte para minúsculas."""
    texto = texto.lower()
    # Substitui quebras de linha por espaço
    texto = texto.replace("\n", " ").replace("\r", " ")
    return texto


def extrair_frases(texto_limpo):
    """
    Detecta frases usando os delimitadores '.', '!' e '?'.
    Retorna uma lista de frases não vazias.
    """
    frases = []
    frase_atual = ""

    for char in texto_limpo:
        frase_atual += char
        if char in ".!?":
            frase_limpa = frase_atual.strip()
            if len(frase_limpa) > 1:  # ignora frases vazias
                frases.append(frase_limpa)
            frase_atual = ""

    # Última frase sem pontuação final
    if frase_atual.strip():
        frases.append(frase_atual.strip())

    return frases


def extrair_palavras(texto_limpo):
    """
    Remove pontuação e extrai todas as palavras do texto.
    Retorna lista de palavras limpas.
    """
    # Remove toda pontuação
    sem_pontuacao = ""
    for char in texto_limpo:
        if char in string.punctuation or char in "«»""''—–…":
            sem_pontuacao += " "
        else:
            sem_pontuacao += char

    # Separa em palavras e filtra vazias e numéricas
    palavras = []
    for p in sem_pontuacao.split():
        p = p.strip()
        if len(p) > 0 and not p.isdigit():
            palavras.append(p)

    return palavras


def contar_frequencias(palavras):
    """
    Conta a frequência de cada palavra.
    Implementação manual sem usar Counter.
    """
    frequencias = {}
    for palavra in palavras:
        if palavra in frequencias:
            frequencias[palavra] += 1
        else:
            frequencias[palavra] = 1
    return frequencias


def ordenar_frequencias(frequencias, top_n=10):
    """
    Ordena as palavras por frequência (decrescente) usando Bubble Sort.
    Retorna as top_n mais frequentes como lista de tuplas (palavra, contagem).
    """
    itens = list(frequencias.items())
    n = len(itens)

    # Bubble Sort decrescente por contagem
    for i in range(min(n - 1, top_n + 10)):  # otimiza: não precisa ordenar tudo
        trocou = False
        for j in range(n - 1 - i):
            if itens[j][1] < itens[j + 1][1]:
                itens[j], itens[j + 1] = itens[j + 1], itens[j]
                trocou = True
        if not trocou:
            break

    return itens[:top_n]


def calcular_metricas(texto_original):
    """
    Calcula todas as métricas estilísticas de um texto.
    Retorna um dicionário com as métricas.
    """
    texto_limpo = limpar_texto(texto_original)
    palavras = extrair_palavras(texto_limpo)
    frases = extrair_frases(texto_limpo)
    frequencias = contar_frequencias(palavras)

    total_palavras = len(palavras)
    total_frases = len(frases)

    if total_palavras == 0:
        return None

    # 1. Tamanho médio das palavras
    soma_caracteres_palavras = sum(len(p) for p in palavras)
    tamanho_medio_palavras = soma_caracteres_palavras / total_palavras

    # 2. Relação Type-Token (Diversidade Lexical)
    palavras_unicas = len(frequencias)
    type_token_ratio = palavras_unicas / total_palavras

    # 3. Razão Hapax Legomena (palavras que aparecem exatamente 1 vez)
    hapax = sum(1 for contagem in frequencias.values() if contagem == 1)
    hapax_ratio = hapax / total_palavras

    # 4. Tamanho médio das frases (em palavras)
    if total_frases > 0:
        tamanho_medio_frases = total_palavras / total_frases
    else:
        tamanho_medio_frases = total_palavras

    # 5. Frequência de Stop Words
    contagem_stop = sum(1 for p in palavras if p in STOP_WORDS)
    frequencia_stop_words = contagem_stop / total_palavras * 100

    # Total de caracteres (para info)
    total_caracteres = len(texto_original)

    metricas = {
        "total_caracteres": total_caracteres,
        "total_palavras": total_palavras,
        "total_frases": total_frases,
        "palavras_unicas": palavras_unicas,
        "hapax_legomena": hapax,
        "tamanho_medio_palavras": round(tamanho_medio_palavras, 4),
        "type_token_ratio": round(type_token_ratio, 4),
        "hapax_ratio": round(hapax_ratio, 4),
        "tamanho_medio_frases": round(tamanho_medio_frases, 4),
        "frequencia_stop_words": round(frequencia_stop_words, 4),
    }

    return metricas


# ═══════════════════════════════════════════════════════════
#  BASE DE DADOS (Persistência em JSON)
# ═══════════════════════════════════════════════════════════

def carregar_base():
    """Carrega a base de dados de autores do arquivo JSON."""
    if not os.path.exists(ARQUIVO_BASE):
        return []

    try:
        with open(ARQUIVO_BASE, "r", encoding="utf-8") as f:
            base = json.load(f)
        return base
    except Exception:
        return []


def salvar_base(base):
    """Salva a base de dados no arquivo JSON."""
    with open(ARQUIVO_BASE, "w", encoding="utf-8") as f:
        json.dump(base, f, ensure_ascii=False, indent=2)


def adicionar_registro(base, nome_autor, nome_obra, arquivo, metricas):
    """Adiciona um novo registro de análise à base."""
    registro = {
        "autor": nome_autor,
        "obra": nome_obra,
        "arquivo": arquivo,
        "data_analise": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "metricas": metricas,
    }
    base.append(registro)
    salvar_base(base)
    return registro


# ═══════════════════════════════════════════════════════════
#  COMPARAÇÃO DE TEXTOS — SIMILARIDADE ESTILÍSTICA
# ═══════════════════════════════════════════════════════════

def calcular_similaridade(metricas_a, metricas_b):
    """
    Calcula a similaridade entre dois textos com base nas métricas estilísticas.
    Retorna uma nota de 0 a 100 (100 = estilos idênticos).

    Método: Distância Euclidiana normalizada entre os 5 traços estilísticos.
    """
    # Pesos para cada métrica (importância relativa na análise estilística)
    pesos = {
        "tamanho_medio_palavras": 1.0,
        "type_token_ratio": 1.5,     # diversidade lexical é muito relevante
        "hapax_ratio": 1.2,
        "tamanho_medio_frases": 1.0,
        "frequencia_stop_words": 1.3,
    }

    # Valores de referência para normalização (intervalos típicos)
    normalizacao = {
        "tamanho_medio_palavras": 3.0,     # varia tipicamente de ~3 a ~6
        "type_token_ratio": 0.5,           # varia de ~0.1 a ~0.6
        "hapax_ratio": 0.4,               # varia de ~0.1 a ~0.5
        "tamanho_medio_frases": 30.0,      # varia de ~5 a ~35
        "frequencia_stop_words": 30.0,     # varia de ~20% a ~50%
    }

    soma_quadrados = 0.0
    soma_pesos = 0.0
    detalhes = {}

    for chave, peso in pesos.items():
        val_a = metricas_a[chave]
        val_b = metricas_b[chave]
        norma = normalizacao[chave]

        # Diferença normalizada (entre 0 e ~1)
        diferenca = abs(val_a - val_b) / norma
        diferenca_ponderada = diferenca * peso

        soma_quadrados += diferenca_ponderada ** 2
        soma_pesos += peso

        detalhes[chave] = {
            "valor_a": val_a,
            "valor_b": val_b,
            "diferenca": abs(val_a - val_b),
            "diferenca_normalizada": round(diferenca, 4),
        }

    # Distância euclidiana normalizada
    distancia = math.sqrt(soma_quadrados / soma_pesos)

    # Converte para nota de similaridade (0-100)
    # Quanto menor a distância, maior a similaridade
    similaridade = max(0, 100 * (1 - distancia))
    similaridade = round(similaridade, 1)

    return similaridade, detalhes


# ═══════════════════════════════════════════════════════════
#  FUNÇÕES DO MENU
# ═══════════════════════════════════════════════════════════

def analisar_texto(base):
    """Opção 1: Analisa um novo arquivo de texto."""
    print("\n" + "═" * 65)
    print("  📄  ANALISAR NOVO TEXTO")
    print("═" * 65)

    caminho = input("\n  Caminho do arquivo .txt: ").strip()

    # Remove aspas que o Windows pode adicionar ao arrastar arquivo
    caminho = caminho.strip('"').strip("'")

    if not os.path.exists(caminho):
        print(f"\n  ❌ Arquivo não encontrado: '{caminho}'")
        return

    if not caminho.lower().endswith(".txt"):
        print("\n  ⚠️  O arquivo não tem extensão .txt. Tentando ler mesmo assim...")

    try:
        # Tenta diferentes encodings
        texto = None
        for enc in ["utf-8", "latin-1", "cp1252"]:
            try:
                with open(caminho, "r", encoding=enc) as f:
                    texto = f.read()
                break
            except UnicodeDecodeError:
                continue

        if texto is None or len(texto.strip()) == 0:
            print("\n  ❌ Arquivo vazio ou não foi possível ler!")
            return

    except Exception as e:
        print(f"\n  ❌ Erro ao ler o arquivo: {e}")
        return

    # Informações do registro
    nome_autor = input("  Nome do autor (ex: Machado de Assis): ").strip()
    if not nome_autor:
        nome_autor = "Desconhecido"

    nome_obra = input("  Nome da obra (ex: Dom Casmurro - Cap. 1): ").strip()
    if not nome_obra:
        nome_obra = os.path.basename(caminho)

    print("\n  ⏳ Processando texto...")

    metricas = calcular_metricas(texto)

    if metricas is None:
        print("\n  ❌ Não foi possível extrair palavras do texto!")
        return

    # Salva na base
    registro = adicionar_registro(base, nome_autor, nome_obra, caminho, metricas)

    # Exibe relatório
    print("\n  " + "─" * 60)
    print(f"  📊  RELATÓRIO ESTATÍSTICO")
    print(f"  Autor: {nome_autor}")
    print(f"  Obra:  {nome_obra}")
    print("  " + "─" * 60)
    print(f"  │ Total de caracteres:       {metricas['total_caracteres']:>12,}")
    print(f"  │ Total de palavras:         {metricas['total_palavras']:>12,}")
    print(f"  │ Total de frases:           {metricas['total_frases']:>12,}")
    print(f"  │ Palavras únicas:           {metricas['palavras_unicas']:>12,}")
    print(f"  │ Hapax Legomena (freq=1):   {metricas['hapax_legomena']:>12,}")
    print("  " + "─" * 60)
    print(f"  │ 📏 Tam. médio das palavras:  {metricas['tamanho_medio_palavras']:>10.2f} caracteres")
    print(f"  │ 📚 Type-Token Ratio (TTR):   {metricas['type_token_ratio']:>10.4f}  ({metricas['type_token_ratio'] * 100:.1f}%)")
    print(f"  │ 🔤 Razão Hapax Legomena:      {metricas['hapax_ratio']:>10.4f}  ({metricas['hapax_ratio'] * 100:.1f}%)")
    print(f"  │ 📝 Tam. médio das frases:     {metricas['tamanho_medio_frases']:>10.2f} palavras")
    print(f"  │ 🔗 Freq. de Stop Words:       {metricas['frequencia_stop_words']:>10.2f}%")
    print("  " + "─" * 60)

    # Interpretação automática
    print("\n  💡 Interpretação:")
    ttr = metricas["type_token_ratio"]
    if ttr > 0.5:
        print("     • Vocabulário MUITO RICO (TTR alto) — texto variado e sofisticado.")
    elif ttr > 0.3:
        print("     • Vocabulário moderado — equilíbrio entre diversidade e repetição.")
    else:
        print("     • Vocabulário repetitivo (TTR baixo) — comum em textos longos ou simples.")

    tmf = metricas["tamanho_medio_frases"]
    if tmf > 25:
        print("     • Frases LONGAS — estilo rebuscado ou acadêmico.")
    elif tmf > 15:
        print("     • Frases de tamanho médio — estilo equilibrado.")
    else:
        print("     • Frases CURTAS — estilo direto e objetivo.")

    print(f"\n  💾 Análise salva na base de dados ('{ARQUIVO_BASE}').")

    # Ranking de palavras
    palavras = extrair_palavras(limpar_texto(texto))
    frequencias = contar_frequencias(palavras)

    # Armazena temporariamente para usar na opção 2
    global _ultimo_texto_frequencias
    _ultimo_texto_frequencias = frequencias

    print("═" * 65)


def ranking_palavras(base):
    """Opção 2: Exibe o ranking das palavras mais frequentes."""
    print("\n" + "═" * 65)
    print("  📊  RANKING DE PALAVRAS MAIS FREQUENTES")
    print("═" * 65)

    global _ultimo_texto_frequencias

    # Verifica se existe análise recente ou pede para selecionar da base
    usar_ultimo = False
    frequencias = None

    if "_ultimo_texto_frequencias" in dir() or "_ultimo_texto_frequencias" in globals():
        if _ultimo_texto_frequencias is not None:
            usar_ultimo = True

    if not usar_ultimo and not base:
        print("\n  ⚠️  Nenhum texto foi analisado ainda!")
        print("  Use a opção 1 para analisar um texto primeiro.")
        return

    if not usar_ultimo:
        # Pede para o usuário analisar um texto primeiro
        print("\n  ⚠️  Analise um texto primeiro (opção 1) para ver o ranking.")
        return

    frequencias = _ultimo_texto_frequencias

    # Ranking sem stop words
    freq_sem_stop = {}
    for palavra, contagem in frequencias.items():
        if palavra not in STOP_WORDS:
            freq_sem_stop[palavra] = contagem

    print("\n  🏆 TOP 10 — Todas as palavras:\n")
    top_todas = ordenar_frequencias(frequencias, 10)
    exibir_histograma(top_todas)

    print("\n  🏆 TOP 10 — Sem stop words (palavras de conteúdo):\n")
    top_conteudo = ordenar_frequencias(freq_sem_stop, 10)
    exibir_histograma(top_conteudo)

    print("═" * 65)


def exibir_histograma(top_palavras):
    """Exibe um histograma visual no terminal."""
    if not top_palavras:
        print("  (nenhuma palavra encontrada)")
        return

    max_freq = top_palavras[0][1] if top_palavras else 1
    max_barra = 30  # comprimento máximo da barra

    print(f"  {'Pos':>4} │ {'Palavra':<20} │ {'Freq':>6} │ Histograma")
    print(f"  {'─' * 70}")

    for i, (palavra, contagem) in enumerate(top_palavras, 1):
        tamanho_barra = int((contagem / max_freq) * max_barra)
        if tamanho_barra < 1:
            tamanho_barra = 1
        barra = "█" * tamanho_barra
        print(f"  {i:>4} │ {palavra:<20} │ {contagem:>6} │ {barra}")

    print(f"  {'─' * 70}")


def comparar_textos(base):
    """Opção 3: Compara dois textos da base de dados."""
    print("\n" + "═" * 70)
    print("  🔍  COMPARAÇÃO DE TEXTOS — DETECÇÃO DE SIMILARIDADE ESTILÍSTICA")
    print("═" * 70)

    if len(base) < 2:
        print(f"\n  ⚠️  São necessários pelo menos 2 textos na base para comparar.")
        print(f"     Textos na base atual: {len(base)}")
        print("     Use a opção 1 para adicionar mais textos.")
        return

    # Lista textos disponíveis
    print("\n  📚 Textos disponíveis na base:\n")
    for i, reg in enumerate(base, 1):
        print(f"    {i}. \"{reg['obra']}\" — {reg['autor']} ({reg['data_analise']})")

    # Seleção dos dois textos
    try:
        print()
        idx_a = int(input("  Número do PRIMEIRO texto:  ")) - 1
        idx_b = int(input("  Número do SEGUNDO texto:   ")) - 1
    except ValueError:
        print("\n  ❌ Entrada inválida!")
        return

    if idx_a < 0 or idx_a >= len(base) or idx_b < 0 or idx_b >= len(base):
        print("\n  ❌ Índice fora do intervalo!")
        return

    if idx_a == idx_b:
        print("\n  ⚠️  Você selecionou o mesmo texto! Escolha dois textos diferentes.")
        return

    reg_a = base[idx_a]
    reg_b = base[idx_b]
    metricas_a = reg_a["metricas"]
    metricas_b = reg_b["metricas"]

    print(f"\n  ⏳ Comparando estilos...")
    print(f"     Texto A: \"{reg_a['obra']}\" ({reg_a['autor']})")
    print(f"     Texto B: \"{reg_b['obra']}\" ({reg_b['autor']})")

    similaridade, detalhes = calcular_similaridade(metricas_a, metricas_b)

    # Relatório de comparação
    print("\n  " + "─" * 66)
    print(f"  {'Métrica':<30} │ {'Texto A':>10} │ {'Texto B':>10} │ {'Diferença':>10}")
    print(f"  {'─' * 66}")

    nomes_metricas = {
        "tamanho_medio_palavras": "Tam. médio palavras",
        "type_token_ratio": "Type-Token Ratio (TTR)",
        "hapax_ratio": "Razão Hapax Legomena",
        "tamanho_medio_frases": "Tam. médio frases",
        "frequencia_stop_words": "Freq. Stop Words (%)",
    }

    for chave, nome in nomes_metricas.items():
        d = detalhes[chave]
        print(
            f"  {nome:<30} │ {d['valor_a']:>10.4f} │ {d['valor_b']:>10.4f} │ {d['diferenca']:>10.4f}"
        )

    print(f"  {'─' * 66}")

    # Nota final de similaridade
    print(f"\n  {'═' * 50}")
    print(f"  📊  NOTA DE SIMILARIDADE ESTILÍSTICA: {similaridade:.1f}/100")
    print(f"  {'═' * 50}")

    # Interpretação
    if similaridade >= 85:
        print("  🔴 ALTA SIMILARIDADE — Estilos muito parecidos!")
        print("     Forte indicativo de mesmo autor ou plágio estilístico.")
    elif similaridade >= 65:
        print("  🟡 SIMILARIDADE MODERADA — Alguns traços em comum.")
        print("     Possível influência estilística ou gênero similar.")
    elif similaridade >= 40:
        print("  🟢 BAIXA SIMILARIDADE — Estilos distintos.")
        print("     Provavelmente autores diferentes com estilos próprios.")
    else:
        print("  🔵 ESTILOS MUITO DIFERENTES — Quase nenhuma semelhança.")
        print("     Autores com perfis linguísticos completamente distintos.")

    print("═" * 70)


def listar_base(base):
    """Exibe todos os registros da base de dados."""
    print("\n" + "═" * 80)
    print("  📚  BASE DE DADOS DE AUTORES ANALISADOS")
    print("═" * 80)

    if not base:
        print("\n  ⚠️  Base vazia. Nenhum texto foi analisado ainda.")
        print("═" * 80)
        return

    print(f"\n  Total de registros: {len(base)}\n")
    print(f"  {'#':>3} │ {'Autor':<25} │ {'Obra':<25} │ {'Palavras':>9} │ {'TTR':>6} │ {'Data':>16}")
    print(f"  {'─' * 92}")

    for i, reg in enumerate(base, 1):
        m = reg["metricas"]
        print(
            f"  {i:>3} │ {reg['autor']:<25} │ {reg['obra']:<25} │ "
            f"{m['total_palavras']:>9,} │ {m['type_token_ratio']:>6.3f} │ {reg['data_analise']:>16}"
        )

    print(f"  {'─' * 92}")
    print("═" * 80)


# ═══════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ═══════════════════════════════════════════════════════════

# Variável global para armazenar as frequências do último texto analisado
_ultimo_texto_frequencias = None


def exibir_menu():
    """Exibe o menu principal."""
    print()
    print("╔══════════════════════════════════════════════════════════╗")
    print("║   📊  ANALISADOR DE TEXTOS & DETECTOR DE PLÁGIO         ║")
    print("║       Análise Estilística e Linguística                  ║")
    print("╠══════════════════════════════════════════════════════════╣")
    print("║  1. Analisar Novo Texto (.txt)                           ║")
    print("║  2. Ranking de Palavras Mais Frequentes                  ║")
    print("║  3. Comparar Dois Textos (Similaridade)                  ║")
    print("║  4. Ver Base de Dados de Autores                         ║")
    print("║  5. Sair                                                 ║")
    print("╚══════════════════════════════════════════════════════════╝")


def main():
    """Loop principal."""
    print()
    print("═" * 60)
    print("  📊 Analisador Estatístico de Textos v1.0")
    print("  Detecção de Plágio Estilístico")
    print("═" * 60)

    base = carregar_base()
    if base:
        print(f"\n  ✅ Base carregada: {len(base)} registro(s) encontrado(s).")
    else:
        print(f"\n  📂 Iniciando com base vazia.")

    while True:
        exibir_menu()
        opcao = input("\n  👉 Escolha uma opção: ").strip()

        if opcao == "1":
            analisar_texto(base)
        elif opcao == "2":
            ranking_palavras(base)
        elif opcao == "3":
            comparar_textos(base)
        elif opcao == "4":
            listar_base(base)
        elif opcao == "5":
            print(f"\n  💾 Base de dados salva em '{ARQUIVO_BASE}'.")
            print("  👋 Até a próxima!\n")
            break
        else:
            print("\n  ❌ Opção inválida! Digite um número de 1 a 5.")


if __name__ == "__main__":
    main()
