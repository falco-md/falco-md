"""Rede de segurança textual do protocolo (secao 3.1-B), com rede AMPLIADA.

Nao decide inclusao: so separa candidatas para leitura. A decisao e feita lendo
o enunciado e as alternativas, pela competencia avaliada (criterio 1.2).
"""
import json, os, re, sys, unicodedata

BASE = '/tmp/claude-0/s/995390425274/scratchpad'

def fold(s):
    s = unicodedata.normalize('NFD', (s or '').lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

# --- termos do proprio protocolo ---
PROTO_QUEIM = ['queimadura', 'queimado', 'termica', 'escaldadura', 'scq',
    'superficie corporal queimada', 'parkland', 'escarotomia', 'escarectomia',
    'lesao inalatoria', 'carboxi-hemoglobina', 'carboxihemoglobina',
    'curativo biologico', 'sulfadiazina']
PROTO_PLAST = ['retalho', 'enxerto', 'enxertia', 'cicatriz', 'queloide',
    'cicatriz hipertrofica', 'fenda labial', 'fenda palatina', 'mamoplastia',
    'reconstrucao mamaria', 'expansor', 'microcirurgia', 'dermatomo',
    'dermatoma', 'z-plastia', 'ferida complexa', 'ulcera por pressao',
    'contratura']

# --- rede ampliada: termos que o protocolo nao lista, para nao perder questao ---
EXTRA_QUEIM = ['queimar', 'queimou', 'agua fervente', 'fogo',
    'espessura parcial', 'espessura total', 'alcool em gel', 'corrosivo', 'soda caustica', 'acido sulfurico',
    'choque eletrico', 'eletrocuss', 'congelamento', 'geladura',
    'radiodermite', 'fotossensib', 'insolacao', 'fumaca', 'cianeto',
    'intoxicacao por monoxido', 'monoxido de carbono', 'via aerea inalator',
    'regra dos nove', 'lund', 'browder', 'centro de tratamento de queimados', 'ctq',
    # --- lacunas identificadas na conferencia contra a classificacao pos-consenso ---
    'caustic', 'substancia caustica', 'esofagite caustica', 'estenose esofagica',
    'lesao quimica', 'agente quimico', 'hidroxido de sodio']
EXTRA_PLAST = ['reconstrucao', 'reconstrutiv', 'plastica', 'rotacao de retalho',
    'pediculo', 'microanastomose', 'anastomose microvascular',
    'cirurgia da mao', 'quirodactilo', 'pododactilo', 'tendao flexor',
    'tendao extensor', 'reimplante', 'amputacao de dedo', 'tunel do carpo', 'dupuytren', 'sindactilia', 'polidactilia',
    'craniofacial', 'craniossinostose', 'fissura labiopalatina',
    'labioleporino', 'palatoplastia', 'queiloplastia', 'rinoplastia',
    'otoplastia', 'blefaroplastia', 'abdominoplastia', 'lipoaspiracao',
    'lipoescultura', 'implante mamario', 'protese mamaria', 'silicone',
    'ginecomastia', 'mastopexia', 'simetrizacao', 'diep',
    'grande dorsal', 'latissimo', 'retalho de avanco', 'expansao tecidual', 'matriz dermica',
    'substituto dermico', 'pele parcial', 'pele total', 'autoenxerto',
    'homoenxerto', 'aloenxerto', 'xenoenxerto', 'ferida cronica', 'deiscencia', 'desbridamento', 'curativo a vacuo',
    'pressao negativa', 'escara', 'lesao por pressao',
    'ulcera de decubito', 'fechamento primario', 'segunda intencao',
    'perda de substancia', 'exposicao ossea', 'exposicao tendinea',
    'retracao cicatricial', 'brida', 'toxina botulinica', 'botox',
    'preenchimento facial', 'acido hialuronico', 'ritidoplastia', 'melanoma', 'carcinoma basocelular', 'basocelular',
    'carcinoma espinocelular', 'espinocelular', 'cancer de pele',
    'margem cirurgica', 'linfonodo sentinela', 'mohs', 'nevo',
    'mordedura', 'mordida de cao', 'avulsao', 'escalpo', 'degloving',
    'fratura de mandibula', 'fratura de face', 'fratura nasal',
    'fratura de orbita', 'blow-out', 'le fort', 'zigoma',
    'paralisia facial', 'linfedema', 'gangrena de fournier', 'fournier',
    'fasciite necrotizante',
    # --- lacunas identificadas na conferencia contra a classificacao pos-consenso ---
    'plastic', 'ulcera de pressao', 'ulcera por pressao', 'lesoes por pressao',
    'reparo de ferida', 'reparo tecidual', 'fase proliferativa',
    'fase inflamatoria', 'fase de maturacao', 'fase de remodelacao',
    'epitelizacao', 'fibroblasto', 'miofibroblasto', 'metaloproteinase',
    'tecido de granulacao', 'angiogenese', 'colageno',
    'ferimento cortocontuso', 'ferimento corto-contuso', 'cortocontuso',
    'corto-contuso', 'ferimento na face', 'ferimento facial',
    'fio absorvivel', 'fio inabsorvivel', 'mononylon', 'monocryl',
    'poliglactina', 'vicryl', 'prolene', 'sutura intradermica',
    'ponto intradermico', 'trauma nasal', 'hematoma septal',
    'piramide nasal', 'osso nasal', 'ossos nasais']

GRUPOS = {
    'queimaduras': PROTO_QUEIM + EXTRA_QUEIM,
    'plastica': PROTO_PLAST + EXTRA_PLAST,
}
PROTO = set(map(fold, PROTO_QUEIM + PROTO_PLAST))

def _pat(termo):
    """Casa o termo tolerando flexao: plural, genero, nominalizacao.

    Palavras de 6+ letras aceitam ate 4 letras de sufixo (cicatriz ->
    cicatrizacao, cicatrizes, cicatrizar); de 4-5 letras aceitam so o plural;
    de 1-3 letras casam exatas (evita que 'scq' ou 'ctq' peguem lixo).
    """
    partes = []
    for w in fold(termo).split():
        e = re.escape(w)
        if len(w) >= 6:
            partes.append(e + r'[a-z]{0,4}')
        elif len(w) >= 4:
            partes.append(e + r's?')
        else:
            partes.append(e)
    return re.compile(r'(?<![a-z0-9])' + r'\s+'.join(partes) + r'(?![a-z0-9])')

_RX = {g: [(x, _pat(x)) for x in lista] for g, lista in GRUPOS.items()}

def termos(texto):
    t = fold(texto)
    achados = {}
    for g, pares in _RX.items():
        hits = sorted({x for x, rx in pares if rx.search(t)})
        if hits:
            achados[g] = hits
    return achados

def main():
    man = {r['key']: r for r in json.load(open(f'{BASE}/manifest.json'))}
    cand, total = [], 0
    for key in sorted(man):
        p = f'{BASE}/jsonl/{key}.jsonl'
        if not os.path.exists(p):
            continue
        for line in open(p, encoding='utf-8'):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            total += 1
            campos = [r.get('enunciado') or '']
            campos += [r.get(f'alt_{L}') or '' for L in 'abcde']
            full = ' '.join(campos)
            achados = termos(full)
            if not achados:
                continue
            todos = {x for v in achados.values() for x in v}
            cand.append({
                'prova': key,
                'universidade': man[key]['universidade'],
                'ano': man[key]['ano'],
                'n_questao': r.get('n_questao'),
                'grupos': sorted(achados),
                'termos': sorted(todos),
                'so_rede_ampliada': not (set(map(fold, todos)) & PROTO),
                'enunciado': r.get('enunciado') or '',
                'alt_a': r.get('alt_a'), 'alt_b': r.get('alt_b'),
                'alt_c': r.get('alt_c'), 'alt_d': r.get('alt_d'),
                'alt_e': r.get('alt_e'), 'obs': r.get('obs') or '',
            })
    out = f'{BASE}/candidatas_v2.jsonl'
    with open(out, 'w', encoding='utf-8') as f:
        for c in cand:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')
    amp = sum(1 for c in cand if c['so_rede_ampliada'])
    print(f'questoes no corpus: {total}')
    print(f'candidatas por termo: {len(cand)}  ({len(cand)/total*100:.1f}%)')
    print(f'  - pegas so pela rede ampliada (fora da lista do protocolo): {amp}')
    print(f'arquivo: {out}')
    porprova = {}
    for c in cand:
        porprova[c['prova']] = porprova.get(c['prova'], 0) + 1
    print('\ncandidatas por prova:')
    for k in sorted(porprova, key=lambda x: -porprova[x]):
        print(f'  {k:16s} {porprova[k]:>3d}')

if __name__ == '__main__':
    main()
