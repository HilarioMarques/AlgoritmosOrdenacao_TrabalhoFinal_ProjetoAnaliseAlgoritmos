"""
ordenacao.py
============
Implementação dos algoritmos de ordenação vistos na Aula 12:

    Baseados em troca ....... Bubble Sort (simples e melhorado), Quick Sort
    Baseados em inserção .... Inserção Direta, Shell Sort
    Baseados em seleção ..... Seleção Direta, Heap Sort
    Baseados em intercalação  Merge Sort

Regras de todas as funções:
    * recebem uma lista `a` e a ORDENAM NO LUGAR (in-place);
    * não devolvem nada (exceto onde indicado) – quem chama deve passar uma CÓPIA
      se quiser preservar a lista original;
    * a ordem é crescente.
"""

import sys

# O Quick Sort e o Merge Sort são recursivos. Para entradas aleatórias a
# profundidade é pequena (~ log n), mas deixei uma folga por segurança.
sys.setrecursionlimit(10_000)


# =============================================================================
# 1) BUBBLE SORT (método da bolha)  –  O(n²)
# =============================================================================
def bubble_sort(a):
    """
    Percorre o vetor várias vezes comparando pares vizinhos e trocando-os
    se estiverem fora de ordem. A cada passada, o maior elemento "flutua"
    até o final (como uma bolha), por isso a parte final já fica ordenada.
    """
    n = len(a)
    for i in range(n - 1):                 # n-1 passadas
        for j in range(n - i - 1):         # a cauda (últimos i) já está pronta
            if a[j] > a[j + 1]:            # par fora de ordem?
                a[j], a[j + 1] = a[j + 1], a[j]   # troca


def bubble_sort_melhorado(a):
    """
    Usa uma flag `troca`. Se uma passada inteira não
    fez NENHUMA troca, o vetor já está ordenado e podemos parar.
    Melhor caso (vetor já ordenado): O(n). Em vetor aleatório, quase não ajuda.
    """
    n = len(a)
    troca = True
    i = 0
    while i < n - 1 and troca:
        troca = False                      # assume que não vai trocar nada
        for j in range(n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                troca = True               # houve troca -> precisa de outra passada
        i += 1


# =============================================================================
# 2) QUICK SORT  –  O(n log n) em média, O(n²) no pior caso
# =============================================================================
def _particao(a, lim_inf, lim_sup):
    """
    Particiona a[lim_inf..lim_sup] usando como PIVÔ o primeiro elemento
    (a[lim_inf]).

    Idéia: `baixo` sobe procurando um elemento MAIOR que o pivô e `alto` desce
    procurando um elemento MENOR OU IGUAL ao pivô; se baixo < alto, troca os dois.
    Quando os índices se cruzam, o pivô é colocado na posição `alto`, que é a
    sua posição definitiva: à esquerda ficam os menores, à direita os maiores.

    Devolve a posição final do pivô.
    """
    pivo = a[lim_inf]
    baixo = lim_inf + 1
    alto = lim_sup

    while True:
        while baixo <= alto and a[baixo] <= pivo:   # sobe no vetor
            baixo += 1
        while baixo <= alto and a[alto] > pivo:     # desce no vetor
            alto -= 1
        if baixo < alto:                            # achou um par fora de lugar
            a[baixo], a[alto] = a[alto], a[baixo]
        else:                                       # índices se cruzaram: fim
            break

    a[lim_inf], a[alto] = a[alto], a[lim_inf]       # pivô vai para o lugar certo
    return alto


def _quick_rec(a, lim_inf, lim_sup):
    """Versão recursiva."""
    if lim_sup > lim_inf:
        q = _particao(a, lim_inf, lim_sup)
        _quick_rec(a, lim_inf, q - 1)      # ordena a parte esquerda
        _quick_rec(a, q + 1, lim_sup)      # ordena a parte direita


def quick_sort(a):
    """Chamada inicial: quicksort(a, 0, N-1)."""
    _quick_rec(a, 0, len(a) - 1)


# =============================================================================
# 3) INSERÇÃO DIRETA (Insertion Sort)  –  O(n²)
# =============================================================================
def insercao_direta(a):
    """
    No passo k, o prefixo a[0..k-1] já está ordenado. Pegamos a[k] (a "chave")
    e deslocamos para a direita todos os elementos maiores que ela, abrindo
    espaço para inseri-la na posição correta.
    Melhor caso (já ordenado): O(n). Pior caso (ordem inversa): O(n²).
    """
    for k in range(1, len(a)):
        y = a[k]                           # elemento a inserir
        i = k - 1
        while i >= 0 and a[i] > y:         # desloca os maiores uma casa à direita
            a[i + 1] = a[i]
            i -= 1
        a[i + 1] = y                       # insere na posição certa


# =============================================================================
# 4) SHELL SORT  –  depende da sequência de incrementos (O(n^1,5) no pior caso com Knuth)
# =============================================================================
def shell_sort(a):
    """
    Melhoria da inserção direta: aplica inserção em subconjuntos de elementos
    separados por `h` posições (incremento). Com h grande, elementos andam
    longas distâncias de uma vez; h vai diminuindo até 1.
    """
    n = len(a)

    # 1) acha o maior h da sequência de Knuth que seja menor que n/3
    h = 1
    while h < n // 3:
        h = 3 * h + 1

    # 2) para cada h (decrescente), faz inserção direta nos subconjuntos
    while h > 0:
        for i in range(h, n):
            aux = a[i]
            j = i
            while j >= h and aux < a[j - h]:   # desloca de h em h posições
                a[j] = a[j - h]
                j -= h
            a[j] = aux
        h = (h - 1) // 3                       # próximo incremento (último é 1)


# =============================================================================
# 5) SELEÇÃO DIRETA (Straight Selection)  –  O(n²)
# =============================================================================
def selecao_direta(a):
    """
    Em cada passo i, procura o MENOR elemento em a[i..n-1] e o troca com a[i].
    Faz sempre ~n²/2 comparações, não importa como a entrada está; mas faz
    no máximo n-1 trocas (poucas movimentações).
    """
    n = len(a)
    for i in range(n - 1):
        k = i                              # índice do menor encontrado até agora
        x = a[i]
        for j in range(i + 1, n):
            if a[j] < x:
                k = j
                x = a[j]
        a[k] = a[i]                        # troca a[i] com o menor
        a[i] = x


# =============================================================================
# 6) HEAP SORT  –  sempre O(n log n)
# =============================================================================
def _max_heapify(a, i, tamanho):
    """
    Restaura a propriedade de HEAP MÁXIMO (pai >= filhos) na subárvore com
    raiz em `i`, assumindo que as subárvores dos filhos já são heaps.
    Faz o elemento a[i] "afundar" trocando com o maior filho até se acomodar.
    Vetor com raiz na posição 0: filhos de i são 2i+1 e 2i+2.
    """
    while True:
        esq = 2 * i + 1
        dir_ = 2 * i + 2
        maior = i
        if esq < tamanho and a[esq] > a[maior]:
            maior = esq
        if dir_ < tamanho and a[dir_] > a[maior]:
            maior = dir_
        if maior == i:                     # já está na posição correta
            return
        a[i], a[maior] = a[maior], a[i]
        i = maior                          # continua descendo


def _build_max_heap(a):
    """Transforma um vetor qualquer em heap máximo (de baixo para cima, O(n))."""
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):    # só os nós internos precisam afundar
        _max_heapify(a, i, n)


def heap_sort(a):
    """
    1) constrói um heap máximo (maior elemento na raiz);
    2) troca a raiz com o último elemento do heap (o maior vai para o fim);
    3) diminui o tamanho do heap em 1 e restaura o heap com max_heapify;
    4) repete n-1 vezes.
    """
    _build_max_heap(a)
    for fim in range(len(a) - 1, 0, -1):
        a[0], a[fim] = a[fim], a[0]        # maior vai para a posição final
        _max_heapify(a, 0, fim)            # heap agora tem `fim` elementos


# =============================================================================
# 7) MERGE SORT (intercalação)  –  sempre O(n log n), usa memória extra O(n)
# =============================================================================
def _intercala(a, aux, ini, meio, fim):
    """
    Intercala as duas metades JÁ ORDENADAS a[ini..meio] e a[meio+1..fim]
    usando o vetor auxiliar `aux`, e copia o resultado de volta para `a`.
    """
    i = ini            # percorre a metade esquerda
    j = meio + 1       # percorre a metade direita
    k = ini            # posição de escrita em aux

    while i <= meio and j <= fim:
        if a[i] <= a[j]:               # <= mantém a ordenação estável
            aux[k] = a[i]
            i += 1
        else:
            aux[k] = a[j]
            j += 1
        k += 1

    while i <= meio:                   # sobrou algo na esquerda
        aux[k] = a[i]
        i += 1
        k += 1
    while j <= fim:                    # sobrou algo na direita
        aux[k] = a[j]
        j += 1
        k += 1

    a[ini:fim + 1] = aux[ini:fim + 1]  # copia de volta


def _merge_rec(a, aux, ini, fim):
    if ini < fim:
        meio = (ini + fim) // 2
        _merge_rec(a, aux, ini, meio)          # ordena metade esquerda
        _merge_rec(a, aux, meio + 1, fim)      # ordena metade direita
        _intercala(a, aux, ini, meio, fim)     # junta as duas


def merge_sort(a):
    """Divide o vetor ao meio recursivamente, ordena cada metade e intercala."""
    aux = [0] * len(a)                 # vetor auxiliar (memória extra O(n))
    _merge_rec(a, aux, 0, len(a) - 1)


# =============================================================================
# Registro dos algoritmos (usado pelo benchmark)
#   nome -> (função, complexidade teórica de caso médio)
# =============================================================================
ALGORITMOS = {
    "Bubble Sort":            (bubble_sort,          "O(n²)"),
    "Bubble Sort melhorado":  (bubble_sort_melhorado, "O(n²)"),
    "Seleção Direta":         (selecao_direta,       "O(n²)"),
    "Inserção Direta":        (insercao_direta,      "O(n²)"),
    "Shell Sort":             (shell_sort,           "depende de h"),
    "Heap Sort":              (heap_sort,            "O(n log n)"),
    "Merge Sort":             (merge_sort,           "O(n log n)"),
    "Quick Sort":             (quick_sort,           "O(n log n)"),
}
