# Extração das provas de residência — banco de questões

Extração integral dos cadernos de questões do diretório `Medical Residency Exams/`
(44 provas, 2024–2026, 17 instituições). O texto foi lido pelo modelo e transcrito
questão a questão; não houve parsing por expressão regular do enunciado.

## O que tem aqui

| Caminho | Conteúdo |
|---|---|
| `provas_residencia_geral.csv` | Tabela única com todas as questões de todas as provas |
| `csv/<PROVA>.csv` | Uma tabela por prova |
| `md/<PROVA>.md` | Um Markdown legível por prova, com cabeçalho e questões |
| `qa_extracao.csv` | Relatório de qualidade: extraídas vs. esperadas, buracos de numeração, duplicatas, questões com imagem |

## Colunas das tabelas

`universidade, ano, n_questao, enunciado, alt_a, alt_b, alt_c, alt_d, alt_e, obs`

- `alt_e` fica vazia nas provas de 4 alternativas.
- `obs` assume `imagem` (a questão depende de figura que não está no texto),
  `anulada`, `texto_incompleto` (trecho cortado ou ilegível) ou vazio.
  Alguns casos trazem mais de um motivo separados por `;`.
- Alternativas que são figuras aparecem como `[IMAGEM]`.
- Os CSVs estão em UTF-8 com BOM, para abrir direto no Excel em português.

## Regras seguidas na extração

1. Texto **verbatim**: erros de digitação e de OCR do caderno original foram
   preservados, sem correção ortográfica.
2. Linhas quebradas pelo PDF foram unidas e a hifenização de fim de linha removida;
   hífens reais (`pronto-socorro`, `recém-nascido`) foram mantidos.
3. **Enunciado comum** (`Texto para as questões de X a Y`, `Situação-Problema N`)
   foi repetido no enunciado de cada questão do grupo, para que cada linha da
   tabela seja autossuficiente.
4. Marcadores de alternativa (`A)`, `(A)`, `A.`) foram removidos do texto.
5. Capa, instruções, legendas de abreviaturas, rascunho, rodapés e seções de
   gabarito foram descartados.
6. Nenhuma resposta do gabarito foi extraída.

## Origem do texto

41 cadernos tinham camada de texto no PDF. Três precisaram de OCR
(Tesseract 5.3.4, `-l por`, 200 dpi): **AMP 2025** e **SES-PE 2024**
(PDFs só de imagem) e **FMUSP 2024** (fonte Type 3 sem mapa Unicode,
que produzia texto ilegível). Nessas três a taxa de erro de caractere é
maior; a coluna `origem` do `qa_extracao.csv` marca quais são.

## Divergências encontradas com a Tabela 1 do banco

- **PSU-MG (2024, 2025, 2026):** a Tabela 1 registra 60 questões, mas a capa do
  caderno diz "Verifique se este CADERNO DE QUESTÕES contém 75 questões".
  A contagem real está em `qa_extracao.csv`.
- **PSU-BA / SUS-BA:** o caderno tem 75 questões, mas só as 45 de múltipla
  escolha foram extraídas. As questões 46–75 são da seção
  "QUESTÕES OBJETIVAS DE RESPOSTA CURTA", fora do escopo do protocolo.
- **SES-PE e SES-SP:** um mesmo PDF reúne mais de uma sub-prova por grupo de
  acesso; as questões foram numeradas em sequência contínua dentro do caderno.
- **PSU-MG 2024, questões anuladas:** o gabarito traz quatro marcas "ANULADA"
  soltas, sem vínculo com o número da questão no texto extraído. Resolvi pela
  contagem: as únicas quatro questões sem letra de resposta são a **18, 19, 34 e
  42**, e são exatamente quatro as marcas. Estão marcadas `obs = anulada`.
  Em 2025 são a **12 e a 67**; 2026 não tem nenhuma.

## 13 dos 44 cadernos não são o documento oficial da banca

São compilações de terceiros (cursinho Medway), com marca d'água e páginas de
divulgação dentro do PDF:

FMRP-USP 2024 e 2025 · HCPA-UFRGS 2025 · AMRIGS 2024, 2025 e 2026 ·
UNIFESP 2025 e 2026 · FAMERP 2025 e 2026 · PSU-MG 2024, 2025 e 2026.

Os outros 31 são cadernos oficiais. Isso importa por dois motivos:

1. **Compilação pode conter defeito que o caderno oficial não tem.** Exemplo
   confirmado: na UNIFESP 2025 a questão 42 é **cópia literal da questão 40** —
   mesmo enunciado, mesmas quatro alternativas. A duplicação está no PDF, não na
   extração (conferido no texto-fonte, linhas 529 a 568). A questão 42 verdadeira
   não está no arquivo. Está marcada `obs = texto_incompleto`.
2. **Uma compilação pode omitir questões sem avisar.** Convém conferir contra o
   caderno oficial da banca antes de publicar qualquer contagem derivada destes 13.

## Rótulos de ano e de banca que não batem com o conteúdo do caderno

Dois achados que afetam o recorte do protocolo:

- **O ano do nome é o ano de ingresso, não o de aplicação.** O gabarito da
  SES-SP "2024" diz, textualmente: "SELEÇÃO PÚBLICA PARA RESIDÊNCIA MÉDICA –
  2024 … (Data de aplicação: 16 de dezembro de 2023)". Ou seja, a prova
  rotulada 2024 foi aplicada em dezembro de 2023. Pela convenção brasileira,
  o mesmo vale para as demais: ingresso 2024 → aplicação 2023, ingresso 2025 →
  2024, ingresso 2026 → 2025. **A ausência de 2023 no banco é de rotulagem, não
  de cobertura:** as provas de aplicação 2023 estão no banco, sob o rótulo 2024.
- **Duas das três provas chamadas "ENAMED" são, na verdade, ENARE.**
  - `ENAMED_2024` = "4ª EDIÇÃO DO EXAME NACIONAL DE RESIDÊNCIA (2023/2024)",
    Edital nº 03/2023, EBSERH — ou seja, **ENARE**.
  - `ENAMED_2025` = "EXAME NACIONAL DE RESIDÊNCIA, EDIÇÃO 2024/2025" — **ENARE**.
  - `ENAMED_2026` = caderno de outubro de 2025, com as nove "questões de
    percepção da prova" — este sim é o **ENAMED** (Exame Nacional de Medicina).

  O protocolo lista ENARE e ENAMED como bancas distintas. O ENARE não está
  faltando no banco: está presente, sob o nome errado.

---

## Triagem independente (terceiro revisor)

Depois da extração, as 4.060 questões foram triadas uma segunda vez, como
**terceiro revisor**, usando só as definições operacionais do protocolo.
O resultado, a comparação com a classificação pós-consenso, as discordâncias
questão a questão e a concordância (bruta e kappa) estão em
**`RELATORIO_TRIAGEM.md`**.

Arquivos dessa etapa:

- `RELATORIO_TRIAGEM.md` — relatório, com a ressalva de cegamento parcial logo no início
- `triagem_claude_cego.tsv` / `.csv` — 251 julgamentos (51 inclusões)
- `discordancias_claude_vs_consenso.tsv` — 21 discordâncias + 1 divergência de domínio
- `classificacao_pos_consenso.tsv` — as 46 questões da Tabela 2
- `candidatas_rastreio.jsonl` — as 251 candidatas e os termos que as capturaram
- `scripts/rastreio.py` — rede de rastreio textual corrigida
- `scripts/compara_triagem.py` — cálculo de concordância e kappa

**Achado que afeta o protocolo:** a rede de rastreio escrita a partir da lista de
termos da seção 3.1-B, com casamento de palavra inteira, **perdia 10 das 46 questões
do consenso (21,7%)** — "queimadura" não casa "queimaduras", "cicatriz" não casa
"cicatrização". Corrigida (tolerância de flexão + 40 termos), captura as 46.
