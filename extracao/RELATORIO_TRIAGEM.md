# Triagem independente (terceiro revisor) — queimaduras e cirurgia plástica

Claude Code como **terceiro revisor**, classificando as 4.060 questões transcritas
usando **apenas as definições operacionais do protocolo** (seções 1.1–1.2 do rascunho)
e, só depois de gravada a triagem, comparando com a classificação pós-consenso
(Tabela 2 da planilha-mestra).

---

## 1. Ressalva de cegamento — leia antes dos números

O cegamento foi **parcial, não completo**. É preciso dizer isso com todas as letras
antes de qualquer número.

**O que foi respeitado.** A Tabela 1, a Tabela 2, a Tabela 3 e as classificações
individuais da Carol e do Ricardo não foram abertas em nenhum momento antes de a
triagem estar gravada em disco. Os números de questão incluídos pelo consenso eram
desconhecidos durante o julgamento.

**O que já era sabido** da auditoria da base feita antes, nesta mesma sessão:

- os totais declarados (21 queimaduras + 33 plástica = 54 na Tabela 1, contra 46 na Tabela 2);
- que **8 questões foram rejeitadas no consenso**, e em quais provas estavam
  (FMRP_2024 ×2, FMRP_2025, FMUSP_2024, FMUSP_2025, FMUSP_2026, UNIFESP_2026, ENAMED_2024);
- que **7 dessas 8 eram de câncer de pele/melanoma**;
- que a questão de cirurgia da mão da FMUSP_2024 era o caso atípico do lote.

Esse resíduo infla artificialmente a concordância **nesses itens específicos** — sobretudo
na regra "câncer de pele cobrado como diagnóstico → excluir", que foi aplicada sabendo
que o consenso rejeitara sete questões desse tipo. Não se trata, portanto, de uma
replicação cega independente; é uma terceira leitura com cegamento quanto ao
*resultado item a item*, mas não quanto ao *padrão agregado*.

**Dez julgamentos não são cegos de forma alguma** (coluna `cego = nao` em
`triagem_claude_cego.tsv`). São as questões que só apareceram depois que a rede de
rastreio foi corrigida (seção 3), e que eu já tinha lido ao conferir contra o consenso.
Por isso o relatório traz uma análise de sensibilidade restrita aos 241 julgamentos
estritamente cegos.

---

## 2. Como a triagem foi feita

1. **Rede de rastreio textual** sobre as 4.060 questões (enunciado + alternativas),
   com normalização NFD e casamento de palavra inteira com tolerância de flexão.
   Termos: os do protocolo (seção 3.1-B) **mais** uma rede ampliada.
   A rede não decide nada — só separa o que precisa ser lido.
2. **Leitura de cada candidata** — enunciado *e* alternativas — e decisão pela
   **competência avaliada**, não pela doença citada (critério 1.2).
3. Registro de `prova`, `n_questao`, `domínio`, `incluir`, `caso_limite`, `cego`
   e uma justificativa curta para cada questão lida, incluída ou não.

**Regras de decisão aplicadas de forma uniforme** (vale a pena discuti-las, porque
é delas que nascem quase todas as discordâncias):

| Situação | Decisão | Razão |
|---|---|---|
| Câncer de pele cobrado como diagnóstico, estadiamento, margem oncológica ou técnica de biópsia | excluir (limítrofe) | a definição de plástica lista reconstrução, não oncologia cutânea |
| Câncer de pele cobrado como decisão reconstrutiva ou planejamento de incisão | **incluir** | p. ex. FMUSP_2024 Q45, UNIFESP_2024 Q5 |
| Lesão química fora do tegumento (ingestão de cáustico, queimadura ocular) | **incluir** (limítrofe) | a definição diz "lesão … química" sem restringir o sítio |
| Fasceíte necrosante / Fournier com desbridamento e cobertura | **incluir** (limítrofe) | enquadra em "feridas complexas" |
| Fournier/retalho apenas como distrator | excluir | critério 1.2 |
| Lesão por pressão com desbridamento, NPWT, enxerto ou retalho | **incluir** | "feridas complexas" |
| Biologia do reparo tegumentar (fases, citocinas, força tensil, metaloproteinases) | **incluir** | base do reparo tegumentar; sem outro domínio mais central |
| Afecção da mão de tratamento cirúrgico (túnel do carpo, De Quervain, trauma digital) | **incluir** (limítrofe) | "cirurgia da mão" é domínio listado |
| Afecção da mão de tratamento clínico (osteoartrite, epicondilite) | excluir | competência reumatológica/ortopédica |
| Cenário de queimadura ou de plástica em que a competência é outra (ética, maus-tratos, TEP, pseudo-obstrução colônica, escopo da APS) | excluir (limítrofe) | critério 1.2, literalmente |
| Falso positivo de termo (cicatriz umbilical, cicatriz vacinal, "arma de fogo", retalho de Graham, enxerto renal, Y de Roux, pediculose, fosfatase alcalina) | excluir | o termo não tem relação com o domínio |

---

## 3. Um defeito na rede de rastreio — encontrado ao conferir contra o consenso

**A primeira rede perdeu 10 das 46 questões do consenso (21,7%)** — elas nunca chegaram
a ser lidas. A causa não foi julgamento, foi a própria expressão regular:

1. **Casamento de palavra inteira matava as flexões.** O termo `queimadura` com
   `(?![a-z0-9])` no fim **não casa "queimaduras"**. Foi assim que FMRP_2026 Q12
   (reposição volêmica do grande queimado, 40% SCQ) ficou de fora, embora a palavra
   esteja na primeira linha do enunciado. O mesmo com `cicatriz` × "cicatrização",
   "cicatrizes", "cicatrizar" (PSU-MG_2024 Q61, SES-GO_2026 Q13, SES-SP_2025 Q27) e
   `plastica` × "plástico" (SES-GO_2024 Q11).
2. **Lacunas de vocabulário**: "úlcera de pressão" estava na lista só como
   "lesão por pressão"; faltavam fios de sutura, ferimento corto-contuso, trauma nasal,
   hematoma septal e substância cáustica.

**Correção aplicada** (`scripts/rastreio.py`): palavras de 6+ letras aceitam até quatro
letras de sufixo, de 4–5 letras aceitam o plural, de 1–3 letras casam exatas (para que
`scq` e `ctq` não peguem lixo); mais 40 termos novos. Dois termos genéricos foram
retirados por ruído puro (`alcalin`, que pegava "fosfatase alcalina" e "gastrite
alcalina", e `chama`, que pegava o verbo chamar).

**Resultado:** 251 candidatas (6,2% do corpus) em vez de 197 (4,9%), e **as 46 questões
do consenso agora são todas capturadas** (0 perdidas). As 54 candidatas novas foram
triadas em segunda passada; as 10 já reveladas estão marcadas `cego = nao`.

> Isto é um achado metodológico para o protocolo, não um detalhe de implementação:
> uma rede de segurança textual com casamento rígido de palavra inteira perde um quinto
> das questões elegíveis num corpus em português, por causa de plural e nominalização.

---

## 4. Resultado da triagem

| | Claude (3º revisor) | Pós-consenso (Carol + Ricardo) |
|---|---|---|
| Questões incluídas | **51** | **46** |
| queimaduras | 19 | 21 |
| cirurgia plástica | 31 | 25 |
| ambos | 1 (FMRP_2026 Q9) | — (categoria não existe na planilha) |
| Candidatas lidas e julgadas | 251 | — |
| Marcadas como caso-limite | 40 | 0 — a coluna `caso_limite` da Tabela 3 está vazia nas 46 linhas |

### Concordância

| Base de cálculo | N | a (ambos incluem) | b (só Claude) | c (só consenso) | Concordância bruta | Kappa de Cohen (IC95%) |
|---|---|---|---|---|---|---|
| **Universo transcrito** | 4.060 | 38 | 13 | 8 | **99,48 %** | **0,781** (0,687–0,874) |
| Candidatas efetivamente lidas | 251 | 38 | 13 | 8 | 91,63 % | 0,732 (0,622–0,842) |
| **Só os julgamentos estritamente cegos** | 241 | 29 | 13 | 7 | 91,70 % | **0,694** (0,566–0,823) |

Sensibilidade frente ao consenso: **82,6 %** (38/46). Valor preditivo positivo: **74,5 %** (38/51).

A concordância bruta de 99,5 % no universo completo é enganosa e **não deve ser reportada
sozinha**: com prevalência de ~1 %, concordar em excluir 4.001 questões é quase automático.
O kappa é a estimativa honesta, e **0,69–0,78 é "substancial", não "quase perfeito"** —
compatível com o que se espera de um domínio cujas fronteiras (biologia do reparo, cirurgia
da mão, oncologia cutânea) o protocolo não delimita.

---

## 5. Discordâncias, questão a questão

Tabela completa em `discordancias_claude_vs_consenso.tsv`. As 21 discordâncias
distribuem-se em cinco grupos; os dois primeiros são divergências reais de critério,
os três últimos apontam lacunas do protocolo.

### 5.1 Só o consenso incluiu (8) — todas por aplicação estrita do critério 1.2

| Prova | Q | Domínio no consenso | Por que foi excluída aqui |
|---|---|---|---|
| AMRIGS_2026 | 91 | plástica | competência é ética médica (promessa de resultado); a abdominoplastia é o cenário |
| FMRP_2025 | 99 | queimaduras | pseudo-obstrução colônica em grande queimado; competência é manejo da distensão |
| SES-GO_2025 | 53 | queimaduras | Carteira de Serviços da APS; "grande queimado" é uma das opções |
| SES-RJ_2026 | 13 | plástica | escolha de fio para fechamento de aponeurose — técnica cirúrgica geral *(não cego)* |
| SURCE_2024 | 13 | plástica | abscesso perianal/pilonidal; "ressecção ampla com retalho" é distrator |
| SURCE_2024 | 16 | plástica | técnicas de hérnia inguinal; "reconstrução do assoalho" é conceito herniológico |
| UNIFESP_2024 | 85 | queimaduras | reconhecimento de maus-tratos pelo padrão da escaldadura — **o caso mais limítrofe de todos** |
| UNIFESP_2025 | 36 | plástica | TEP três semanas após cirurgia plástica; competência é diagnóstico e anticoagulação |

Sete das oito são o mesmo desacordo: **o consenso parece incluir pela presença do tema;
esta triagem excluiu pela competência avaliada.** Vale decidir qual das duas leituras é a
do estudo e aplicá-la aos dois lados — a frase do protocolo ("sem que a competência
avaliada pertença ao domínio") favorece a segunda, mas a decisão é de vocês.

UNIFESP_2024 Q85 merece revisão explícita: as quatro alternativas são morfologia da
queimadura (profundidade, bordas, respingos), de modo que responder exige conhecimento
de queimaduras — mas o que se pergunta é maus-tratos. Foi excluída para manter coerência
com FAMERP_2025 Q58, excluída pelo mesmo motivo. **Se vocês incluem Q85, deveriam incluir
FAMERP_2025 Q58**; se excluem Q58, Q85 cai junto.

### 5.2 Só Claude incluiu (13)

**Biologia do reparo tegumentar (5)** — ENAMED_2024 Q33, FMRP_2024 Q23, SUS-BA_2025 Q10,
Q11 e Q12. Fases da cicatrização, citocinas, metaloproteinases, força tensil. O consenso
incluiu PSU-MG_2024 Q61 e SES-GO_2026 Q13, que são **exatamente o mesmo conteúdo**, e
deixou estas de fora. Isso não é divergência de critério: é inconsistência interna do
consenso, e as sete deveriam receber o mesmo destino.

**Cirurgia da mão (3)** — AMP_2026 Q41 (De Quervain), FMUSP_2024 Q47 (bloqueio digital),
SES-RJ_2025 Q2 (túnel do carpo). O protocolo lista "cirurgia da mão" como domínio sem
qualificá-lo; o consenso aceitou só a questão da FMUSP. Falta definir se o domínio cobre
diagnóstico de afecções da mão ou só seu tratamento cirúrgico.

**Feridas complexas / Fournier (2)** — FAMERP_2025 Q69 e FMRP_2026 Q18, ambas com
desbridamento e cobertura por retalho entre as condutas.

**Lesão química não tegumentar (1)** — AMRIGS_2025 Q35 (ingestão de soda cáustica).
**O consenso incluiu AMP_2025 Q3, que é ingestão de cáustico em pediatria, e excluiu esta.**
Outra inconsistência interna a resolver.

**Craniofacial diagnóstico (1)** — UNIFESP_2026 Q7, fratura de órbita interna.

**Oncologia cutânea com componente reconstrutivo (1)** — PSU-MG_2025 Q29, em que uma
alternativa confronta margem com dificuldade de reconstrução e outra é úlcera de Marjolin.

### 5.3 Divergência de domínio (1)

FMRP_2026 Q9 — úlcera de Marjolin sobre cicatriz de queimadura. O consenso classificou
como `cirurgia_plastica`; aqui foi classificada como **ambos**, por ser carcinoma sobre
cicatriz de queimadura. A planilha não tem categoria para sobreposição, e o protocolo
não diz o que fazer quando os dois domínios incidem. Com 1 ocorrência em 46, a decisão
muda pouco a prevalência, mas muda a tabela de domínios.

---

## 6. Pendências que esta conferência deixa para vocês

1. **Decidir a regra do critério 1.2** (tema presente × competência avaliada) e reaplicá-la
   aos dois lados. Sete das oito discordâncias do grupo 5.1 dependem só disso.
2. **Resolver as duas inconsistências internas do consenso**: biologia da cicatrização
   (2 incluídas, 5 equivalentes fora) e ingestão de cáustico (1 dentro, 1 fora).
3. **Definir o escopo de "cirurgia da mão"** e de "biologia do reparo" no protocolo —
   hoje a lista de domínios não permite decidir esses casos de forma reprodutível.
4. **Criar a categoria "ambos"** na planilha, ou uma regra de desempate.
5. **Rodar a rede corrigida** (`scripts/rastreio.py`) sobre a base antes de fechar os
   números: a rede original perdia 21,7 % das elegíveis, e nenhuma das duas extrações
   humanas tem como ter sido imune a isso se usou a lista do protocolo como está.
6. Resolver a divergência **PSU-MG: Tabela 1 registra 60 questões; as provas têm 75**
   nos três anos (ver `README.md`, seção de divergências) — isso altera o denominador
   da prevalência.

---

## 7. Arquivos

| Arquivo | Conteúdo |
|---|---|
| `triagem_claude_cego.tsv` / `.csv` | os 251 julgamentos, com domínio, inclusão, caso-limite, cegamento e justificativa |
| `discordancias_claude_vs_consenso.tsv` | as 21 discordâncias + a divergência de domínio |
| `classificacao_pos_consenso.tsv` | as 46 questões da Tabela 2, como foram lidas da planilha |
| `candidatas_rastreio.jsonl` | as 251 candidatas com os termos que as capturaram |
| `scripts/rastreio.py` | a rede de rastreio **corrigida** |
| `scripts/compara_triagem.py` | o cálculo de concordância e kappa, reprodutível |
