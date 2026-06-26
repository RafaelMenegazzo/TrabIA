import random
import copy
import time
import matplotlib.pyplot as plt
HORAS_DISP = [2, 4, 6, 4, 1]
PRIORIDADE = [1, 1, 5, 4, 2]
MATERIAS = ['ISW', 'IA', 'PT', 'CALC', 'EST']
AVALIACOES_FITNESS = 0
POPULACAO = 100
TAXA_MUTACAO = 0.05
GERACOES = 50

NUM_ILHAS = 4
TAMANHO_POPULACAO_POR_ILHA = 100
INTEVALO_MIGRACAO = 10
TAXA_MIGRACAO = 4

class GuiaEstudo:

    def __init__(self, cromossomo):
        self.cromossomo = cromossomo
        self.fitness = self.calcularFitness()

    def calcularFitness(self):

        global AVALIACOES_FITNESS
        AVALIACOES_FITNESS += 1

        nota = 0

        # 1 - Prioridade das matérias
        for i, dia in enumerate(self.cromossomo):

            total_horas = sum(dia)

            for materia, horas in enumerate(dia):
                nota += horas * PRIORIDADE[materia]

            # 2 - Aproveitamento das horas do dia
            if total_horas <= HORAS_DISP[i]:
                nota += total_horas * 2
            else:
                excesso = total_horas - HORAS_DISP[i]
                nota -= excesso * 15

        # 3 - Penaliza matérias nunca estudadas
        for materia in range(len(MATERIAS)):

            horas_semana = 0

            for dia in self.cromossomo:
                horas_semana += dia[materia]

            if horas_semana == 0:
                nota -= 25

        # 4 - Bonifica distribuição entre matérias
        for materia in range(len(MATERIAS)):

            horas_semana = sum(dia[materia] for dia in self.cromossomo)

            if 2 <= horas_semana <= 6:
                nota += 8
            elif horas_semana > 10:
                nota -= 8

        # 5 - Penaliza estudar a mesma matéria muitos dias seguidos
        for materia in range(len(MATERIAS)):

            consecutivos = 1

            for dia in range(1, len(self.cromossomo)):

                if self.cromossomo[dia][materia] > 0 and self.cromossomo[dia-1][materia] > 0:

                    consecutivos += 1

                    if consecutivos >= 3:
                        nota -= 5

                else:
                    consecutivos = 1

        return nota
    def cruzar(self, parceiro):

        ponto_corte = random.randint(1, len(self.cromossomo) - 1)
        filho1 = copy.deepcopy(
            self.cromossomo[:ponto_corte] +
            parceiro.cromossomo[ponto_corte:]
        )

        filho2 = copy.deepcopy(
            parceiro.cromossomo[:ponto_corte] +
            self.cromossomo[ponto_corte:]
        )

        return GuiaEstudo(filho1), GuiaEstudo(filho2)

    def mutar(self):
        for dia in range(len(self.cromossomo)):
            for materia in range(len(self.cromossomo[dia])):
                
                if random.random() < TAXA_MUTACAO:
                    valor_atual = self.cromossomo[dia][materia]
                    novo_valor = random.randint(0, 2)
                    
                    while novo_valor == valor_atual:
                        novo_valor = random.randint(0, 2)

                    self.cromossomo[dia][materia] = novo_valor

        self.fitness = self.calcularFitness()

    def __str__(self):
        return f"Fitness: {self.fitness}\n{self.cromossomo}"


def cria_individuo():

    cromossomo = []

    for i in range(len(HORAS_DISP)):

        restante = HORAS_DISP[i]

        dia = [0] * len(MATERIAS)

        while restante > 0:

            materia = random.randint(0, len(MATERIAS)-1)

            dia[materia] += 1

            restante -= 1

        cromossomo.append(dia)

    return GuiaEstudo(cromossomo)

def seleciona_pai(populacao):
    torneio = random.sample(populacao, 3)
    torneio.sort(key=lambda x: x.fitness, reverse=True)
    return torneio[0]

class Ilha():
    def __init__(self, id_ilha):
        self.id_ilha = id_ilha
        self.populacao = [cria_individuo() for _ in range(TAMANHO_POPULACAO_POR_ILHA)]
        self.melhor_historico = self.populacao[0]
    
    def evoluir_geracao(self):
        self.populacao.sort(key=lambda x: x.fitness, reverse=True)
        melhor_atual = self.populacao[0]
        
        if melhor_atual.fitness > self.melhor_historico.fitness:
         self.melhor_historico = copy.deepcopy(melhor_atual)
                
        nova_pop = [melhor_atual]
        
        while len(nova_pop) < TAMANHO_POPULACAO_POR_ILHA:
            pai1 = seleciona_pai(self.populacao)
            pai2 = seleciona_pai(self.populacao)
            
            filho1, filho2 = pai1.cruzar(pai2)
            
            filho1.mutar()
            filho2.mutar()
            
            nova_pop.append(filho1)
            if len(nova_pop) < TAMANHO_POPULACAO_POR_ILHA:
                nova_pop.append(filho2)
        self.populacao = nova_pop
    
    def exportar_emigrantes(self, qtd):
        self.populacao.sort(key=lambda x: x.fitness, reverse=True)
        return copy.deepcopy(self.populacao[:qtd])
    
    def importar_imigrantes(self, imigrantes):
        self.populacao.sort(key=lambda x: x.fitness, reverse=True)
        
        self.populacao = self.populacao[:-len(imigrantes)] + imigrantes
        

def calcular_diversidade(arquipelago):

    cromossomos = set()

    for ilha in arquipelago:
        for individuo in ilha.populacao:
            cromossomos.add(
                tuple(tuple(dia) for dia in individuo.cromossomo)
            )

    return len(cromossomos)


def executar():

    global AVALIACOES_FITNESS
    AVALIACOES_FITNESS = 0

    inicio = time.perf_counter()

    arquipelago = [Ilha(i) for i in range(NUM_ILHAS)]

    historico_melhor = []
    historico_medio = []
    historico_diversidade = []

    melhor_global = None

    ultimo_melhor = -999999
    geracao_convergencia = 1

    for geracao in range(1, GERACOES + 1):

        for ilha in arquipelago:
            ilha.evoluir_geracao()

        if geracao % INTEVALO_MIGRACAO == 0:

            emigrantes = []

            for ilha in arquipelago:
                emigrantes.append(
                    ilha.exportar_emigrantes(TAXA_MIGRACAO)
                )

            for i in range(NUM_ILHAS):

                destino = (i + 1) % NUM_ILHAS

                arquipelago[destino].importar_imigrantes(
                    copy.deepcopy(emigrantes[i])
                )

        melhor_geracao = -999999

        soma_fitness = 0
        total_individuos = 0

        for ilha in arquipelago:

            ilha.populacao.sort(
                key=lambda x: x.fitness,
                reverse=True
            )

            melhor = ilha.populacao[0]

            if melhor.fitness > melhor_geracao:
                melhor_geracao = melhor.fitness

            if melhor_global is None or melhor.fitness > melhor_global.fitness:
                melhor_global = copy.deepcopy(melhor)

            soma_fitness += sum(ind.fitness for ind in ilha.populacao)
            total_individuos += len(ilha.populacao)

        fitness_medio = soma_fitness / total_individuos

        diversidade = calcular_diversidade(arquipelago)

        historico_melhor.append(melhor_geracao)
        historico_medio.append(fitness_medio)
        historico_diversidade.append(diversidade)

        if melhor_geracao > ultimo_melhor:
            ultimo_melhor = melhor_geracao
            geracao_convergencia = geracao

        print(f"Geração {geracao}")
        print(f"Melhor Fitness: {melhor_geracao}")
        print(f"Fitness Médio: {fitness_medio:.2f}")
        print(f"Diversidade: {diversidade}")
        print("-" * 40)

    fim = time.perf_counter()

    tempo = fim - inicio

    print("\n========== RESULTADOS ==========")
    print("Melhor indivíduo encontrado")
    print(melhor_global)
    print(f"Tempo: {tempo:.4f} segundos")
    print(f"Geração da convergência: {geracao_convergencia}")
    print(f"Avaliações da função Fitness: {AVALIACOES_FITNESS}")
    print(f"Diversidade Final: {historico_diversidade[-1]}")
    print(f"Fitness Médio Final: {historico_medio[-1]:.2f}")

    plt.figure(figsize=(10,5))
    plt.plot(historico_melhor, label="Melhor Fitness")
    plt.plot(historico_medio, label="Fitness Médio")
    plt.title("Evolução do Fitness - AG por Ilhas")
    plt.xlabel("Geração")
    plt.ylabel("Fitness")
    plt.grid(True)
    plt.legend()
    plt.show()

    plt.figure(figsize=(10,5))
    plt.plot(historico_diversidade)
    plt.title("Diversidade Genética")
    plt.xlabel("Geração")
    plt.ylabel("Número de Cromossomos Diferentes")
    plt.grid(True)
    plt.show()

    return {
        "tempo": tempo,
        "melhor": melhor_global,
        "historico_melhor": historico_melhor,
        "historico_medio": historico_medio,
        "historico_diversidade": historico_diversidade,
        "avaliacoes": AVALIACOES_FITNESS,
        "geracao_convergencia": geracao_convergencia
    }

executar()