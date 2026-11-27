# Análise de desempenho de algoritmos de ordenação

Trabalho de **Projeto e Análise de Algoritmos** (Ciência da Computação, UESPI – Floriano).
Implementa em Python os algoritmos de ordenação, mede o tempo de cada um com entradas aleatórias de 10 a 100.000 elementos e compara os resultados em um relatório em PDF.

## O que foi feito

| Arquivo | Função |
|---|---|
| `ordenacao.py` | Os algoritmos, todos comentados passo a passo |
| `testar_corretude.py` | Confere cada algoritmo contra o `sorted()` do Python em vários tipos de lista |
| `benchmark.py` | Roda os testes de tempo e grava os CSVs em `resultados/` |
| `resultados/` | `tempos.csv`, `contagem.csv`, `ambiente.txt` (dados do benchmark), gráficos `.png` e o `relatorio.pdf` com a análise |

### Algoritmos (8 versões)

| Família | Algoritmo | Função em `ordenacao.py` | Caso médio |
|---|---|---|---|
| Troca | Bubble Sort | `bubble_sort` | O(n²) |
| Troca | Bubble Sort melhorado (com flag de troca) | `bubble_sort_melhorado` | O(n²) |
| Troca | Quick Sort (pivô = 1º elemento) | `quick_sort` | O(n log n) |
| Inserção | Inserção Direta | `insercao_direta` | O(n²) |
| Inserção | Shell Sort (incrementos de Knuth: 1, 4, 13, 40…) | `shell_sort` | depende dos incrementos |
| Seleção | Seleção Direta | `selecao_direta` | O(n²) |
| Seleção | Heap Sort | `heap_sort` | O(n log n) |
| Intercalação | Merge Sort | `merge_sort` | O(n log n) |

Todas as funções ordenam a lista **no lugar** e não devolvem nada. Para preservar a lista original, passe uma cópia: `lista2 = list(lista); merge_sort(lista2)`.

### Metodologia (o que o enunciado pede)

- **Tamanhos:** 10, 100, 1.000, 10.000 e 100.000 elementos.
- **Gerador aleatório:** módulo `random` do Python, inteiros em [0, 1.000.000].
- **Repetições:** 10 por combinação (algoritmo, tamanho), em todos os tamanhos.
- **Comparação justa e reprodutível:** a lista da repetição *r* com *n* elementos é a mesma para todos os algoritmos (a semente depende só de *n* e *r*; para trocar as listas, mude `SEMENTE_BASE` em `benchmark.py`).
- **Medição:** `time.perf_counter()` só em volta da chamada de ordenação, com o coletor de lixo desligado. O resultado de cada execução é conferido (a lista tem que sair ordenada).
- **Extra:** contagem de comparações entre elementos (n ≤ 1.000).

### Execução entregue

Os resultados em `resultados/` vêm de uma execução completa do `python benchmark.py` com **10 repetições em todas as combinações**, inclusive os algoritmos O(n²) com 100.000 elementos, um processo por vez, em Python 3.14.4 (Linux, Intel Core i7-1255U; detalhes em `resultados/ambiente.txt`).

## Como executar

Requisito: **Python 3.8 ou superior**. Nenhuma biblioteca externa é necessária (só a biblioteca padrão).

Todos os comandos devem ser executados dentro da pasta do projeto. No Windows, use `python` (ou `py`); no Linux/macOS, `python3`.

```bash
# 1) (opcional, rápido) confirmar que todos os algoritmos ordenam certo
python testar_corretude.py

# 2) rodar o benchmark
python benchmark.py                          # padrão do enunciado: 10 repetições em tudo (várias horas)
python benchmark.py --rapido                 # só até 10.000 elementos (~2 min)
python benchmark.py --reps-100k-quadraticos 3        # 3 repetições nos O(n²) com 100.000 (mais rápido, mas abaixo do enunciado)
```

Os dados ficam em `resultados/tempos.csv` (uma linha por execução) e `resultados/contagem.csv`. A análise desses dados está em `resultados/relatorio.pdf`.

Opções do `benchmark.py`:

| Opção | Efeito |
|---|---|
| `--reps N` | repetições por (algoritmo, n); padrão 10 |
| `--reps-100k-quadraticos N` | repetições só dos O(n²) com 100.000 (padrão = `--reps`) |
| `--workers-lentos N` | nº de processos paralelos nas execuções lentas (padrão 1; mais de 1 pode distorcer um pouco os tempos) |
| `--rapido` | pula o tamanho 100.000 |
| `--retomar` | continua uma execução interrompida: mantém o `tempos.csv` e só mede o que falta |
| `--saida PASTA` | pasta de saída (padrão `resultados`) |

O `benchmark.py` grava cada medição no CSV assim que termina, então, se você interromper com Ctrl+C, o que já foi medido não se perde.

## Repetir o experimento completo (passo a passo)

Rode sempre o benchmark **completo**, não só o 100.000: assim todos os tamanhos vêm da mesma máquina e o relatório fica consistente. Os tamanhos até 10.000 levam só ~2 minutos; o tempo vai quase todo nos O(n²) com 100.000 (estimativa: 2 a 3 horas).

1. Deixe o computador ligado na tomada, com a suspensão automática desativada, e feche outros programas pesados (navegador, jogos). Mexer no computador durante o teste distorce os tempos.
2. Abra um terminal na pasta do projeto e rode:
   ```bash
   python benchmark.py
   ```
   Ele mostra o progresso (`[n/total] algoritmo n=... tempo`). Isso **substitui** o `resultados/tempos.csv` atual.
3. Se interromper (Ctrl+C, queda de energia), continue de onde parou com:
   ```bash
   python benchmark.py --retomar
   ```
4. Ao terminar, os arquivos novos estão em `resultados/`: `tempos.csv`, `contagem.csv` e `ambiente.txt` (este registra Python, sistema e processador da máquina). Eles substituem os que acompanham o trabalho, e o `relatorio.pdf` passa a não corresponder mais a eles (os tempos e, em alguns casos, o ranking entre algoritmos mudam de máquina para máquina).

Use o padrão (um processo por vez). `--workers-lentos 2` encurta o tempo, mas os dois processos disputam cache e memória e podem inflar as medições.

## Resultados (resumo)

Tempo médio de 10 repetições (Python 3.14.4, Intel Core i7-1255U):

| Algoritmo | 1.000 | 10.000 | 100.000 |
|---|---|---|---|
| Bubble Sort | 18,91 ms | 1,93 s | 3,42 min |
| Bubble Sort melhorado | 18,36 ms | 1,98 s | 3,54 min |
| Seleção Direta | 6,57 ms | 680,18 ms | 1,28 min |
| Inserção Direta | 6,73 ms | 742,62 ms | 1,46 min |
| Shell Sort | 554,9 µs | 10,74 ms | 162,51 ms |
| Heap Sort | 742,5 µs | 10,33 ms | 137,69 ms |
| Merge Sort | 694,7 µs | 8,19 ms | 104,91 ms |
| Quick Sort | 452,4 µs | 5,55 ms | 71,80 ms |

O relatório completo (tabelas, desvio-padrão, gráficos, expoentes de crescimento e análise) está em `resultados/relatorio.pdf`. Os principais pontos:

- Os O(n²) multiplicam o tempo por ~100 a 110 a cada 10× de entrada; Quick, Merge e Heap por 12,8 a 13,3×.
- Quick Sort foi o mais rápido a partir de 1.000 elementos. Heap Sort ficou 1,6× a 1,9× mais lento que ele.
- Shell Sort vence o Heap Sort para n pequeno, empata com ele em 10.000 e perde (18% mais lento) com 100.000.
- A melhoria do Bubble Sort não ajuda em listas aleatórias (45 comparações a menos com n = 1.000; 3,7% mais lento com 100.000).
- **Divergência dos slides:** a aula afirma que a Inserção Direta é melhor que a Seleção Direta em arranjos aleatórios. Em número de comparações isso se confirma (253.120 contra 499.500 com n = 1.000), mas em **tempo** as duas empatam até 1.000 e a Seleção é mais rápida a partir de 10.000 (9% com 10.000, 14% com 100.000).
