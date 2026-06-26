import random
import copy
import time
import matplotlib.pyplot as plt

#Horas por dia
HORAS_DISP = [2, 4, 6, 4, 1]
#prioridade seguindo as matérias
PRIORIDADE = [1, 1, 5, 4, 2]
MATERIAS = ['ISW', 'IA', 'PT', 'CALC', 'EST']

POPULACAO = 100
TAXA_MUTACAO = 0.05
GERACOES = 50
AVALIACOES_FITNESS = 0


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

        #Realização do corte em ponto aleatório 
        ponto_corte = random.randint(1, len(self.cromossomo) - 1)
        #pegando parte do pai e do parceiro e colocando no filho
        filho1 = copy.deepcopy( #deepcopy utilizado para acessar os dados dentro da lista aninhada. pegando totalmente a linha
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
                    
                    #validação para não repetir um número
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

#Seleção via torneio de pai
def seleciona_pai(populacao):
    torneio = random.sample(populacao, 3)
    torneio.sort(key=lambda x: x.fitness, reverse=True)
    return torneio[0]

#calculo de diversidade para representação final
def calcular_diversidade(populacao):

    cromossomos = set()

    for individuo in populacao:
        cromossomos.add(str(individuo.cromossomo))

    return len(cromossomos)



def executar():

    inicio = time.perf_counter()

    historico_melhor = []
    historico_medio = []
    historico_diversidade = []

    populacao = [cria_individuo() for _ in range(POPULACAO)]

    melhor_global = None

    geracao_convergencia = 1
    ultimo_melhor = -999999

    for geracao in range(1, GERACOES + 1):

        populacao.sort(key=lambda x: x.fitness, reverse=True)

        melhor = populacao[0]

        if melhor_global is None or melhor.fitness > melhor_global.fitness:
            melhor_global = copy.deepcopy(melhor)

        if melhor.fitness > ultimo_melhor:
            ultimo_melhor = melhor.fitness
            geracao_convergencia = geracao

        fitness_medio = sum(ind.fitness for ind in populacao) / len(populacao)

        diversidade = calcular_diversidade(populacao)

        historico_melhor.append(melhor.fitness)
        historico_medio.append(fitness_medio)
        historico_diversidade.append(diversidade)

        print(f"Geração {geracao}")
        print(f"Melhor Fitness: {melhor.fitness}")
        print(f"Fitness Médio: {fitness_medio:.2f}")
        print(f"Diversidade: {diversidade}")
        print("-" * 40)

        nova_pop = [copy.deepcopy(melhor)]

        while len(nova_pop) < POPULACAO:

            pai1 = seleciona_pai(populacao)
            pai2 = seleciona_pai(populacao)

            filho1, filho2 = pai1.cruzar(pai2)

            filho1.mutar()
            filho2.mutar()

            nova_pop.append(filho1)

            if len(nova_pop) < POPULACAO:
                nova_pop.append(filho2)

        populacao = nova_pop

    fim = time.perf_counter()

    tempo = fim - inicio

    print("\n========== RESULTADOS ==========")
    print("Melhor indivíduo encontrado:")
    print(melhor_global)
    print(f"Tempo de execução: {tempo:.4f} segundos")
    print(f"Geração da convergência: {geracao_convergencia}")
    print(f"Avaliações da função Fitness: {AVALIACOES_FITNESS}")
    print(f"Diversidade Final: {historico_diversidade[-1]}")
    print(f"Fitness Médio Final: {historico_medio[-1]:.2f}")

    plt.figure(figsize=(10,5))
    plt.plot(historico_melhor, label="Melhor Fitness")
    plt.plot(historico_medio, label="Fitness Médio")
    plt.title("Evolução do Fitness")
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