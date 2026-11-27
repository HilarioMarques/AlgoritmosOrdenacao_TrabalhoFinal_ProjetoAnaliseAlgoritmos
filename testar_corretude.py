"""
testar_corretude.py
===================
Verifica se TODOS os algoritmos ordenam corretamente, comparando o resultado
com a função embutida `sorted()` do Python, em vários tipos de entrada
(aleatória, vazia, 1 elemento, já ordenada, inversa, com muitos repetidos).

Execute:  python testar_corretude.py
"""

import random

from ordenacao import ALGORITMOS


def casos_de_teste():
    rng = random.Random(123)
    yield "vazia", []
    yield "1 elemento", [42]
    yield "2 elementos", [2, 1]
    yield "ordenada", list(range(200))
    yield "inversa", list(range(200, 0, -1))
    yield "todos iguais", [7] * 50
    yield "muitos repetidos", [rng.randint(0, 5) for _ in range(300)]
    for n in (10, 100, 1000):
        for _ in range(20):
            yield f"aleatória n={n}", [rng.randint(0, 10 * n) for _ in range(n)]


def main():
    falhas = 0
    for nome, (funcao, _) in ALGORITMOS.items():
        total = 0
        for descricao, entrada in casos_de_teste():
            copia = list(entrada)          # nunca altera a entrada original
            funcao(copia)
            total += 1
            if copia != sorted(entrada):
                falhas += 1
                print(f"[FALHA] {nome} em '{descricao}'")
        print(f"[ok] {nome:<24} {total} casos")
    print("\nTodos os algoritmos passaram." if falhas == 0 else f"\n{falhas} falha(s)!")
    raise SystemExit(1 if falhas else 0)


if __name__ == "__main__":
    main()
