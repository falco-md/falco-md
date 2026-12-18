import csv, json, re, glob, os, math

def norm(p):
    p = re.sub(r'[\s\-_\.\(\)]', '', p.strip()).upper()
    return p.replace('USP','') if p.startswith('FMRP') else p

cons = {}
for i, l in enumerate(open('consenso_t2.tsv', encoding='utf-8')):
    if i == 0: continue
    idq, prova, ano, n, tema = l.rstrip('\n').split('\t')
    cons[(norm(prova), n)] = (idq, tema, prova)

mine_all, mine = {}, {}
r = csv.reader(open('/home/user/falco-md/extracao/triagem_claude_cego.tsv', encoding='utf-8'), delimiter='\t')
next(r)
for prova, n, dom, inc, lim, cego, just in r:
    k = (norm(prova), n)
    mine_all[k] = dict(dom=dom, inc=inc, lim=lim, cego=cego, just=just, prova=prova)
    if inc == 'sim': mine[k] = mine_all[k]

univ = set()
for fp in glob.glob('jsonl/*.jsonl'):
    key = norm(os.path.basename(fp)[:-6])
    for line in open(fp, encoding='utf-8'):
        line = line.strip()
        if line: univ.add((key, str(json.loads(line).get('n_questao'))))

ck, mk = set(cons), set(mine)
both, so_cons, so_mine = ck & mk, ck - mk, mk - ck

print(f'universo transcrito: {len(univ)}   consenso: {len(ck)}   Claude: {len(mk)}')
print(f'concordam incluir: {len(both)} | so consenso: {len(so_cons)} | so Claude: {len(so_mine)}\n')

print('=== DISCORDANCIAS: SO O CONSENSO INCLUIU ===')
for k in sorted(so_cons):
    idq, tema, prova = cons[k]
    st = mine_all.get(k)
    m = f"Claude: incluir=nao limite={st['lim']} cego={st['cego']} | {st['just']}" if st else 'Claude: questao nao chegou a ser triada'
    print(f'{prova:16s} Q{k[1]:<4s} consenso={tema:18s} [{idq}]\n    {m}')
print('\n=== DISCORDANCIAS: SO CLAUDE INCLUIU ===')
for k in sorted(so_mine):
    s = mine[k]
    print(f"{s['prova']:16s} Q{k[1]:<4s} Claude={s['dom']:12s} limite={s['lim']} cego={s['cego']}\n    {s['just']}")

MAP = {'cirurgia_plastica':'plastica', 'queimaduras':'queimaduras'}
print('\n=== DIVERGENCIA DE DOMINIO (entre as 2 x incluidas) ===')
dd = [k for k in sorted(both) if MAP[cons[k][1]] != mine[k]['dom']]
for k in dd:
    print(f"{cons[k][2]:16s} Q{k[1]:<4s} consenso={cons[k][1]}  Claude={mine[k]['dom']}")
if not dd: print('(nenhuma)')

def stats(rot, N, a, b, c):
    d = N - a - b - c
    po = (a+d)/N
    pe = ((a+b)*(a+c) + (c+d)*(b+d)) / (N*N)
    kp = (po-pe)/(1-pe)
    se = math.sqrt(po*(1-po)/(N*(1-pe)**2))
    print(f'\n--- {rot} ---')
    print(f'  N={N}  a={a} (ambos incluem)  b={b} (so Claude)  c={c} (so consenso)  d={d}')
    print(f'  concordancia bruta = {po*100:.2f}%   kappa = {kp:.3f}  (IC95% {kp-1.96*se:.3f} a {min(1.0,kp+1.96*se):.3f})')
    print(f'  sensibilidade vs consenso = {a/(a+c)*100:.1f}%   VPP = {a/(a+b)*100:.1f}%')

print('\n' + '='*70)
stats('universo transcrito (todas as questoes)', len(univ), len(both), len(so_mine), len(so_cons))
base = set(mine_all)
stats('subconjunto efetivamente lido (251 candidatas)', len(base),
      len(both & base), len(so_mine & base), len(so_cons & base))
cegas = {k for k, v in mine_all.items() if v['cego'] == 'sim'}
stats('so os julgamentos estritamente cegos (241)', len(cegas),
      len(both & cegas), len(so_mine & cegas), len(so_cons & cegas))

# --- arquivo de discordancias ---
with open('/home/user/falco-md/extracao/discordancias_claude_vs_consenso.tsv','w',encoding='utf-8') as f:
    f.write('tipo\tprova\tn_questao\tdominio_consenso\tdominio_claude\tcaso_limite_claude\tcego\tjustificativa_claude\n')
    for k in sorted(so_cons):
        idq,tema,prova=cons[k]; st=mine_all.get(k)
        f.write('\t'.join(['so_consenso',prova,k[1],tema,'-',
                           st['lim'] if st else '-', st['cego'] if st else '-',
                           st['just'] if st else 'nao triada']) + '\n')
    for k in sorted(so_mine):
        s=mine[k]
        f.write('\t'.join(['so_claude',s['prova'],k[1],'-',s['dom'],s['lim'],s['cego'],s['just']])+'\n')
    for k in dd:
        f.write('\t'.join(['dominio',cons[k][2],k[1],cons[k][1],mine[k]['dom'],mine[k]['lim'],mine[k]['cego'],mine[k]['just']])+'\n')
print('\ndiscordancias gravadas')
