"""
Simulador de Triagem de Pronto-Socorro
Protocolo de Manchester — Fila de Prioridade
Persistência do histórico em arquivo de texto
"""

from datetime import datetime

ARQUIVO_HISTORICO = "historico_atendimentos.txt"

# Mapeamento de cores do Protocolo de Manchester
CORES = {
    1: ("EMERGÊNCIA", "Vermelho"),
    2: ("URGENTE", "Amarelo"),
    3: ("POUCO URGENTE", "Verde"),
    4: ("NÃO URGENTE", "Azul"),
}

# Tempo médio fictício de espera em minutos por nível (para simulação)
TEMPO_ESPERA_FICTICIO = {
    1: 0,    # Emergência: atendimento imediato
    2: 15,   # Urgente: até 15 min
    3: 60,   # Pouco urgente: até 1h
    4: 120,  # Não urgente: até 2h
}

# Contador global para ordem de chegada (garante desempate FIFO)
contador_chegada = 0


# ═══════════════════════════════════════════════════════════
#  FILA DE PRIORIDADE (Implementação manual)
# ═══════════════════════════════════════════════════════════

class FilaDePrioridade:
    """
    Fila de prioridade implementada manualmente.
    Inserção ordenada: menor nível de urgência = maior prioridade.
    Desempate: ordem de chegada (quem chegou primeiro vai na frente).
    """

    def __init__(self):
        self.fila = []

    def esta_vazia(self):
        return len(self.fila) == 0

    def tamanho(self):
        return len(self.fila)

    def inserir(self, paciente):
        """
        Insere o paciente na posição correta da fila.
        Percorre a fila e encontra a posição onde o paciente deve entrar,
        mantendo a ordenação por prioridade e por ordem de chegada.
        """
        posicao = len(self.fila)  # por padrão, insere no final

        for i in range(len(self.fila)):
            paciente_fila = self.fila[i]

            # Se o novo paciente tem prioridade MAIOR (número menor)
            if paciente["urgencia"] < paciente_fila["urgencia"]:
                posicao = i
                break

            # Mesmo nível: quem chegou primeiro fica na frente (já está certo)
            # Então o novo paciente vai DEPOIS dos que já estavam — continua buscando

        self.fila.insert(posicao, paciente)

    def chamar_proximo(self):
        """Remove e retorna o paciente do topo (maior prioridade)."""
        if self.esta_vazia():
            return None
        return self.fila.pop(0)

    def listar(self):
        """Retorna uma cópia da fila para visualização."""
        return list(self.fila)


# ═══════════════════════════════════════════════════════════
#  FUNÇÕES DO SISTEMA
# ═══════════════════════════════════════════════════════════

def dar_entrada(fila):
    """Registra a entrada de um novo paciente na triagem."""
    global contador_chegada

    print("\n" + "─" * 55)
    print("DAR ENTRADA EM PACIENTE")
    print("─" * 55)

    # --- Nome ---
    nome = input("  Nome do paciente: ").strip()
    if not nome:
        print("\nO nome do paciente não pode ser vazio!")
        return

    # --- Sintoma ---
    sintoma = input("Sintoma principal: ").strip()
    if not sintoma:
        print("\n O sintoma não pode ser vazio!")
        return

    # --- Grau de Urgência ---
    print("\n Classificação de Urgência (Protocolo de Manchester):")
    print("    1 - Emergência (Risco imediato de morte)")
    print("    2 - Urgente (Atendimento rápido)")
    print("    3 - Pouco Urgente (Pode aguardar)")
    print("    4 - Não Urgente (Caso ambulatorial)")

    try:
        urgencia = int(input("\n  Grau de urgência (1-4): "))
    except ValueError:
        print("\n  Valor inválido! Digite um número de 1 a 4.")
        return

    if urgencia not in CORES:
        print("\n  Grau de urgência inválido! Deve ser de 1 a 4.")
        return

    contador_chegada += 1
    hora_entrada = datetime.now()

    paciente = {
        "nome": nome,
        "sintoma": sintoma,
        "urgencia": urgencia,
        "ordem_chegada": contador_chegada,
        "hora_entrada": hora_entrada,
    }

    fila.inserir(paciente)

    classificacao, cor = CORES[urgencia]
    print(f"\n  Paciente registrado com sucesso!")
    print(f"    Nome:           {nome}")
    print(f"    Sintoma:        {sintoma}")
    print(f"    Classificação:  {cor} — {classificacao}")
    print(f"    Hora de entrada: {hora_entrada.strftime('%H:%M:%S')}")
    print(f"    Posição na fila: {fila.tamanho()}")

    if urgencia == 1:
        print("\n  ATENÇÃO: Paciente de EMERGÊNCIA! Atendimento IMEDIATO necessário!")


def chamar_proximo(fila, atendidos):
    """Chama o próximo paciente da fila de prioridade."""
    print("\n" + "─" * 55)
    print("  CHAMAR PRÓXIMO PACIENTE")
    print("─" * 55)

    paciente = fila.chamar_proximo()

    if paciente is None:
        print("\n  Fila de espera VAZIA! Nenhum paciente aguardando.")
        return

    hora_atendimento = datetime.now()
    classificacao, cor = CORES[paciente["urgencia"]]

    # Calcular tempo de espera real
    espera = hora_atendimento - paciente["hora_entrada"]
    minutos_espera = int(espera.total_seconds() // 60)
    segundos_espera = int(espera.total_seconds() % 60)

    # Tempo fictício para a simulação
    tempo_ficticio = TEMPO_ESPERA_FICTICIO[paciente["urgencia"]]

    paciente["hora_atendimento"] = hora_atendimento
    paciente["tempo_espera_ficticio"] = tempo_ficticio
    paciente["tempo_espera_real"] = espera.total_seconds()

    atendidos.append(paciente)

    print(f"\n CHAMANDO PACIENTE PARA ATENDIMENTO:")
    print(f"  {'═' * 45}")
    print(f"  │  Nome:            {paciente['nome']}")
    print(f"  │  Sintoma:         {paciente['sintoma']}")
    print(f"  │  Classificação:   {cor} — {classificacao}")
    print(f"  │  Hora entrada:    {paciente['hora_entrada'].strftime('%H:%M:%S')}")
    print(f"  │  Hora atendimento: {hora_atendimento.strftime('%H:%M:%S')}")
    print(f"  │  Tempo de espera: {minutos_espera}min {segundos_espera}s")
    print(f"  │  (Espera fictícia estimada: ~{tempo_ficticio}min)")
    print(f"  {'═' * 45}")
    print(f"\n  Restam {fila.tamanho()} paciente(s) na fila.")


def visualizar_fila(fila):
    """Exibe a fila de espera completa."""
    print("\n" + "═" * 75)
    print("    FILA DE ESPERA ATUAL")
    print("═" * 75)

    pacientes = fila.listar()

    if not pacientes:
        print("\n  A fila está vazia! Nenhum paciente aguardando atendimento.")
        print("═" * 75)
        return

    print(f"\n  Total de pacientes aguardando: {len(pacientes)}\n")
    print(f"  {'Pos':>4} │ {'Nome':<25} │ {'Sintoma':<20} │ {'Prioridade':<18} │ {'Entrada':>8}")
    print(f"  {'─' * 82}")

    for i, p in enumerate(pacientes, 1):
        classificacao, cor = CORES[p["urgencia"]]
        hora = p["hora_entrada"].strftime("%H:%M:%S")
        indicador = " ← PRÓXIMO" if i == 1 else ""
        print(f"  {i:>4} │ {p['nome']:<25} │ {p['sintoma']:<20} │ {cor:<18} │ {hora:>8}{indicador}")

    print(f"  {'─' * 82}")
    print("═" * 75)


def relatorio_estatisticas(atendidos):
    """Exibe o relatório de atendimentos e estatísticas."""
    print("\n" + "═" * 65)
    print("  RELATÓRIO DE ATENDIMENTO E ESTATÍSTICAS")
    print("═" * 65)

    if not atendidos:
        print("\n   Nenhum paciente foi atendido ainda neste turno.")
        print("═" * 65)
        return

    # Contadores por nível
    contagem = {1: 0, 2: 0, 3: 0, 4: 0}
    soma_espera_ficticia = {1: 0, 2: 0, 3: 0, 4: 0}

    for p in atendidos:
        nivel = p["urgencia"]
        contagem[nivel] += 1
        soma_espera_ficticia[nivel] += p["tempo_espera_ficticio"]

    total = len(atendidos)

    print(f"\n  Total de pacientes atendidos: {total}\n")
    print(f"  {'Nível':<22} │ {'Cor':<14} │ {'Atendidos':>10} │ {'% do Total':>10} │ {'Espera Média':>14}")
    print(f"  {'─' * 78}")

    for nivel in range(1, 5):
        classificacao, cor = CORES[nivel]
        qtd = contagem[nivel]
        percentual = (qtd / total * 100) if total > 0 else 0

        if qtd > 0:
            media_ficticia = soma_espera_ficticia[nivel] / qtd
        else:
            media_ficticia = 0

        print(
            f"  {classificacao:<22} │ {cor:<14} │ {qtd:>10} │ {percentual:>9.1f}% │ {media_ficticia:>11.0f} min"
        )

    print(f"  {'─' * 78}")

    # Tempo médio geral fictício
    media_geral = sum(p["tempo_espera_ficticio"] for p in atendidos) / total
    print(f"\n   Tempo médio fictício geral de espera: {media_geral:.0f} minutos")

    # Tempo real médio
    media_real = sum(p["tempo_espera_real"] for p in atendidos) / total
    if media_real < 60:
        print(f"   Tempo médio real de espera (sessão): {media_real:.0f} segundos")
    else:
        print(f"   Tempo médio real de espera (sessão): {media_real / 60:.1f} minutos")

    print("═" * 65)


def salvar_historico(atendidos, fila):
    """Salva o histórico de atendimentos em arquivo de texto para auditoria."""
    print("\n" + "─" * 55)
    print("  ENCERRANDO TURNO — SALVANDO DADOS")
    print("─" * 55)

    data_turno = datetime.now().strftime("%d/%m/%Y")
    hora_encerramento = datetime.now().strftime("%H:%M:%S")

    with open(ARQUIVO_HISTORICO, "a", encoding="utf-8") as f:
        f.write("=" * 70 + "\n")
        f.write(f"  RELATÓRIO DE TURNO — {data_turno}\n")
        f.write(f"  Encerrado às {hora_encerramento}\n")
        f.write("=" * 70 + "\n\n")

        f.write(f"  Total de pacientes atendidos: {len(atendidos)}\n")

        pacientes_restantes = fila.listar()
        f.write(f"  Pacientes ainda na fila ao encerrar: {len(pacientes_restantes)}\n\n")

        if atendidos:
            f.write("  --- PACIENTES ATENDIDOS ---\n\n")
            for i, p in enumerate(atendidos, 1):
                classificacao, cor_nome = CORES[p["urgencia"]]
                f.write(f"  {i}. {p['nome']}\n")
                f.write(f"     Sintoma:        {p['sintoma']}\n")
                f.write(f"     Classificação:  {classificacao} (Nível {p['urgencia']})\n")
                f.write(f"     Entrada:        {p['hora_entrada'].strftime('%H:%M:%S')}\n")
                f.write(f"     Atendimento:    {p['hora_atendimento'].strftime('%H:%M:%S')}\n")
                f.write(f"     Espera fictícia: ~{p['tempo_espera_ficticio']} min\n")
                f.write("\n")

        if pacientes_restantes:
            f.write("  --- PACIENTES NÃO ATENDIDOS (restaram na fila) ---\n\n")
            for i, p in enumerate(pacientes_restantes, 1):
                classificacao, _ = CORES[p["urgencia"]]
                f.write(f"  {i}. {p['nome']} — {classificacao} — {p['sintoma']}\n")
            f.write("\n")

        # Estatísticas resumidas
        contagem = {1: 0, 2: 0, 3: 0, 4: 0}
        for p in atendidos:
            contagem[p["urgencia"]] += 1

        f.write("  --- ESTATÍSTICAS DO TURNO ---\n\n")
        for nivel in range(1, 5):
            classificacao, _ = CORES[nivel]
            f.write(f"  {classificacao}: {contagem[nivel]} atendimento(s)\n")

        f.write("\n" + "=" * 70 + "\n\n")

    print(f"\n   Histórico salvo em '{ARQUIVO_HISTORICO}'.")
    print(f"     Pacientes atendidos: {len(atendidos)}")
    print(f"     Pacientes restantes na fila: {len(pacientes_restantes)}")

    if pacientes_restantes:
        print(f"\n  ATENÇÃO: {len(pacientes_restantes)} paciente(s) ainda aguardavam na fila!")


# ═══════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ═══════════════════════════════════════════════════════════

def exibir_menu():
    """Exibe o menu principal."""
    print()
    print("╔═══════════════════════════════════════════════════════╗")
    print("║        TRIAGEM DE PRONTO-SOCORRO                      ║")
    print("║        Protocolo de Manchester                        ║")
    print("╠═══════════════════════════════════════════════════════╣")
    print("║  1. Dar Entrada em Paciente                           ║")
    print("║  2. Chamar Próximo Paciente                           ║")
    print("║  3. Visualizar Fila de Espera                         ║")
    print("║  4. Relatório de Atendimento e Estatísticas           ║")
    print("║  5. Encerrar Turno (Salvar Dados)                     ║")
    print("╚═══════════════════════════════════════════════════════╝")


def main():
    """Loop principal do sistema."""
    print()
    print("═" * 58)
    print("  Simulador de Triagem — Pronto-Socorro")
    print("  Protocolo de Manchester | Fila de Prioridade")
    print("═" * 58)
    print(f"  Turno iniciado em {datetime.now().strftime('%d/%m/%Y às %H:%M:%S')}")

    fila = FilaDePrioridade()
    atendidos = []

    while True:
        exibir_menu()
        opcao = input("\n Escolha uma opção: ").strip()

        if opcao == "1":
            dar_entrada(fila)
        elif opcao == "2":
            chamar_proximo(fila, atendidos)
        elif opcao == "3":
            visualizar_fila(fila)
        elif opcao == "4":
            relatorio_estatisticas(atendidos)
        elif opcao == "5":
            salvar_historico(atendidos, fila)
            print("\n Turno encerrado. Bom descanso!\n")
            break
        else:
            print("\n Opção inválida! Digite um número de 1 a 5.")


if __name__ == "__main__":
    main()
