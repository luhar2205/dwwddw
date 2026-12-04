"""registro.py - memória dos sites feitos, para o próximo não sair parecido.

  python3 registro.py ver [--n 5]                       # últimos sites e o que mais se repete
  python3 registro.py checar filme,anel clash-display '#1E8A4C'   # avisa o que já saiu nos 3 últimos
  python3 registro.py add "pet shop Lambida" --pecas filme,caminho,sons --fontes chubbo,quicksand \\
        --acento '#F2A33A' --movimento brincalhona --esqueleto "herói centro, nav pílula, rodapé grande"
"""
import sys, os, json, datetime
from collections import Counter

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'registro.json')


def carregar():
    return json.load(open(ARQ)) if os.path.exists(ARQ) else []


def opt(a, k, d=''):
    return a[a.index(k) + 1] if k in a else d


def lista(s):
    return [x.strip().lower() for x in s.split(',') if x.strip()]


def ver(n):
    reg = carregar()
    if not reg:
        print('nenhum site registrado ainda'); return
    for r in reg[-n:]:
        print(f"{r['data']}  {r['nome']}\n   peças {', '.join(r['pecas'])} | fontes {', '.join(r['fontes'])} | "
              f"acento {r['acento']} | {r['movimento']} | {r['esqueleto']}")
    c = Counter(p for r in reg for p in r['pecas'])
    print('\nmais usadas:', ', '.join(f'{p} ({k})' for p, k in c.most_common(8)))


def checar(itens):
    recentes = carregar()[-3:]
    usados = {x for r in recentes for x in r['pecas'] + r['fontes'] + [r['acento'].lower(), r['movimento']]}
    rep = [i for i in itens if i.lower() in usados]
    print('repetido nos 3 últimos: ' + ', '.join(rep) if rep else 'nada repetido nos 3 últimos')
    return not rep


def add(a):
    reg = carregar()
    reg.append({'data': datetime.date.today().isoformat(), 'nome': a[1], 'pecas': lista(opt(a, '--pecas')),
                'fontes': lista(opt(a, '--fontes')), 'acento': opt(a, '--acento'),
                'movimento': opt(a, '--movimento'), 'esqueleto': opt(a, '--esqueleto')})
    json.dump(reg, open(ARQ, 'w'), ensure_ascii=False, indent=1)
    print('registrado:', a[1])


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else 'ver'
    if cmd == 'ver':
        ver(int(opt(a, '--n', 5)))
    elif cmd == 'checar':
        checar([x for arg in a[1:] for x in lista(arg)])
    elif cmd == 'add':
        add(a)
