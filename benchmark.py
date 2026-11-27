"""
benchmark.py
============
Mede o tempo de cada algoritmo de ordenação para vários tamanhos de entrada.

Enunciado:
    * tamanhos: 10, 100, 1.000, 10.000 e 100.000 elementos;
    * cada combinação (algoritmo, tamanho) é repetida no mínimo 10 vezes;
    * as entradas vêm de um gerador de números aleatórios (módulo `random`);
    * a repetição r de um tamanho n usa a MESMA lista de entrada para todos os
      algoritmos (a semente depende só de n e r) -> comparação justa e
      reprodutível: rodando de novo, você obtém as mesmas listas.

Saídas (pasta `resultados/`):
    * tempos.csv    -> uma linha por execução (algoritmo, n, repeticao, tempo_s)
    * contagem.csv  -> nº de comparações entre elementos (só n pequeno, 1 execução)

Uso:
    python benchmark.py                      # padrão do enunciado (pode demorar!)
    python benchmark.py --rapido             # só até 10.000 (poucos minutos)
    python benchmark.py --reps-100k-quadraticos 3   # menos repetições nos O(n²) com 100k
    python benchmark.py --workers-lentos 2   # usa 2 processos nos casos mais lentos
    python benchmark.py --retomar            # continua uma execução interrompida

ATENÇÃO: com 100.000 elementos, os algoritmos O(n²) (Bubble, Seleção, Inserção)
levam de ~2 a ~5 minutos POR EXECUÇÃO em Python. Com 10 repetições, o meu levou umas 2 a 3 horas. Por isso das opções acima para se caso a senhora quiser testar.
"""

import argparse
import csv
import gc
import os
import random
import time
from multiprocessing import Pool

from ordenacao import ALGORITMOS

TAMANHOS_PADRAO = [10, 100, 1_000, 10_000, 100_000]
SEMENTE_BASE = 2026                     # muda aqui para gerar outras listas
LIMITE_QUADRATICO = 100_000             # a partir deste n os O(n²) são "lentos"
PASTA_SAIDA = "resultados"


# -----------------------------------------------------------------------------
# Geração da entrada
# -----------------------------------------------------------------------------
def gerar_entrada(n, repeticao):
    """
    Lista de n inteiros aleatórios em [0, 1.000.000].
    A semente depende só de (n, repeticao): todos os algoritmos recebem a mesma
    lista na mesma repetição.
    """
    rng = random.Random(f"{SEMENTE_BASE}-{n}-{repeticao}")
    return [rng.randint(0, 1_000_000) for _ in range(n)]


# -----------------------------------------------------------------------------
# Uma medição
# -----------------------------------------------------------------------------
def medir(tarefa):
    """
    Executa UMA medição. `tarefa` = (nome_algoritmo, n, repeticao).
    Devolve (nome, n, repeticao, tempo_em_segundos).
    """
    nome, n, rep = tarefa
    funcao, _ = ALGORITMOS[nome]

    dados = gerar_entrada(n, rep)       # geração NÃO entra na medição
    esperado_ok = None

    gc.collect()
    gc.disable()                        # evita que o coletor de lixo interfira no tempo
    inicio = time.perf_counter()
    funcao(dados)                       # ordena no lugar
    tempo = time.perf_counter() - inicio
    gc.enable()

    # confere que realmente ficou ordenado (fora da medição)
    esperado_ok = all(dados[i] <= dados[i + 1] for i in range(len(dados) - 1))
    if not esperado_ok:
        raise RuntimeError(f"{nome} NÃO ordenou corretamente (n={n}, rep={rep})")

    return nome, n, rep, tempo


# -----------------------------------------------------------------------------
# Contagem de comparações 
# -----------------------------------------------------------------------------
class Contado:
    """
    Embrulha um inteiro e conta quantas vezes ele é comparado com outro.
    Como os algoritmos só usam <, <=, >, >=, basta sobrescrever esses métodos.
    """
    comparacoes = 0
    __slots__ = ("v",)

    def __init__(self, v):
        self.v = v

    def __lt__(self, o):
        Contado.comparacoes += 1
        return self.v < o.v

    def __le__(self, o):
        Contado.comparacoes += 1
        return self.v <= o.v

    def __gt__(self, o):
        Contado.comparacoes += 1
        return self.v > o.v

    def __ge__(self, o):
        Contado.comparacoes += 1
        return self.v >= o.v


def contar_comparacoes(tamanhos, caminho):
    linhas = []
    for n in tamanhos:
        base = gerar_entrada(n, 0)
        for nome, (funcao, _) in ALGORITMOS.items():
            dados = [Contado(v) for v in base]
            Contado.comparacoes = 0
            funcao(dados)
            linhas.append((nome, n, Contado.comparacoes))
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["algoritmo", "n", "comparacoes"])
        w.writerows(linhas)


# -----------------------------------------------------------------------------
# Registro do ambiente
# -----------------------------------------------------------------------------
def salvar_ambiente(pasta, parametros):
    """Grava em resultados/ambiente.txt onde e como o benchmark foi executado."""
    import platform
    cpu = platform.processor() or "desconhecida"
    try:                                # em Linux, /proc/cpuinfo tem o nome do processador
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            for lin in f:
                if lin.startswith("model name"):
                    cpu = lin.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    linhas = {
        "python": platform.python_version(),
        "sistema": f"{platform.system()} {platform.release()}",
        "cpu": cpu,
        "nucleos": str(os.cpu_count()),
        "semente_base": str(SEMENTE_BASE),
    }
    linhas.update({k: str(v) for k, v in parametros.items()})
    with open(os.path.join(pasta, "ambiente.txt"), "w", encoding="utf-8") as f:
        for k, v in linhas.items():
            f.write(f"{k}={v}\n")


# -----------------------------------------------------------------------------
# Programa principal
# -----------------------------------------------------------------------------
def montar_tarefas(tamanhos, reps, reps_100k_quad):
    """Separa as tarefas em 'normais' e 'lentas' (O(n²) com n >= 100.000)."""
    normais, lentas = [], []
    for n in tamanhos:
        for nome, (_, complexidade) in ALGORITMOS.items():
            lento = complexidade == "O(n²)" and n >= LIMITE_QUADRATICO
            qtd = reps_100k_quad if lento else reps
            for r in range(qtd):
                (lentas if lento else normais).append((nome, n, r))
    # as mais caras primeiro, para balancear os processos
    lentas.sort(key=lambda t: -t[1])
    return normais, lentas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rapido", action="store_true", help="só tamanhos até 10.000")
    ap.add_argument("--reps", type=int, default=10, help="repetições por (algoritmo, n); mínimo do enunciado = 10")
    ap.add_argument("--reps-100k-quadraticos", type=int, default=None,
                    help="repetições dos algoritmos O(n²) com 100.000 (padrão = --reps)")
    ap.add_argument("--workers-lentos", type=int, default=1,
                    help="nº de processos para as execuções lentas (O(n²) com 100.000)")
    ap.add_argument("--retomar", action="store_true",
                    help="continua de onde parou: mantém o tempos.csv existente e só roda o que falta")
    ap.add_argument("--saida", default=PASTA_SAIDA)
    args = ap.parse_args()

    tamanhos = [n for n in TAMANHOS_PADRAO if not (args.rapido and n > 10_000)]
    reps_q = args.reps if args.reps_100k_quadraticos is None else args.reps_100k_quadraticos

    os.makedirs(args.saida, exist_ok=True)
    salvar_ambiente(args.saida, {"reps": args.reps, "reps_100k_quadraticos": reps_q,
                                 "workers_lentos": args.workers_lentos})
    caminho_tempos = os.path.join(args.saida, "tempos.csv")
    caminho_contagem = os.path.join(args.saida, "contagem.csv")

    normais, lentas = montar_tarefas(tamanhos, args.reps, reps_q)

    # --retomar: descobre o que já foi medido e tira da lista de tarefas
    ja_feitas = set()
    if args.retomar and os.path.exists(caminho_tempos):
        with open(caminho_tempos, newline="", encoding="utf-8") as f:
            for lin in csv.DictReader(f):
                ja_feitas.add((lin["algoritmo"], int(lin["n"]), int(lin["repeticao"])))
        normais = [t for t in normais if t not in ja_feitas]
        lentas = [t for t in lentas if t not in ja_feitas]
        print(f"Retomando: {len(ja_feitas)} medições já existem; faltam {len(normais) + len(lentas)}.")
    else:
        ja_feitas = set()

    total = len(normais) + len(lentas)
    feitas = 0
    t0 = time.perf_counter()

    modo = "a" if ja_feitas else "w"             # "a" = acrescenta ao arquivo existente
    with open(caminho_tempos, modo, newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if modo == "w":
            w.writerow(["algoritmo", "n", "repeticao", "tempo_s"])

        def registrar(res):
            nonlocal feitas
            nome, n, rep, tempo = res
            w.writerow([nome, n, rep, f"{tempo:.9f}"])
            f.flush()                    # grava já: se interromper, não perde tudo
            feitas += 1
            print(f"[{feitas}/{total}] {nome:<22} n={n:<7} rep={rep:<2} {tempo:10.4f}s "
                  f"(decorrido {time.perf_counter() - t0:7.0f}s)", flush=True)

        # Fase A: tarefas normais, UM processo por vez (medição mais "limpa")
        for tarefa in normais:
            registrar(medir(tarefa))

        # Fase B: tarefas lentas (O(n²) com 100.000), opcionalmente em paralelo
        if lentas:
            if args.workers_lentos > 1:
                with Pool(args.workers_lentos) as pool:
                    for res in pool.imap_unordered(medir, lentas):
                        registrar(res)
            else:
                for tarefa in lentas:
                    registrar(medir(tarefa))

    contar_comparacoes([n for n in tamanhos if n <= 1_000], caminho_contagem)
    print(f"\nPronto! Resultados em '{caminho_tempos}' e '{caminho_contagem}'.")


if __name__ == "__main__":
    main()
