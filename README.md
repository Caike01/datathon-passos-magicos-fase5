# Datathon Passos Mágicos (PosTech DTAT, Fase 5)

Análise dos dados da Associação Passos Mágicos (base PEDE 2022 a 2025) com camada analítica em Databricks, dashboard AI/BI, agente Genie validado e documento de entrega no formato da Fase 3.

Grupo: Armando Caliari Silva, Caike Herbe Jauch Soares, Gabriel Santos de Oliveira Arruda, Gustavo Ferreira da Silva Santana e Kauan Lucas Gomes Jardim.

Repositório: https://github.com/Caike01/datathon-passos-magicos-fase5

## O que há aqui

```
README.md                  este arquivo
requirements.txt           bibliotecas Python (versões testadas)
src/                       código Python
  pede_prep.py               base bruta (xlsx) -> camada prata (aluno-ano) + relatório de qualidade
  analise.py                 análise das 11 perguntas do enunciado (tabelas, gráficos, relatório numérico)
  gerar_genie.py             roda benchmarks e exemplos em sqlite, confere com pandas, gera comentários e validação
  gerar_figuras_relatorio.py gráficos e capturas do documento de entrega (a partir de docs/analise/ e evidencias/)
  gerar_relatorio.py         monta o documento de entrega em Word, no formato da Fase 3 (item 6 do enunciado)
  gerar_apresentacao.py      monta os slides de apoio (PPTX com gráficos nativos)
  gerar_figuras_documento.py figuras do documento completo (fluxo, perfil da prata, testes, slides)
  gerar_documento.py         converte docs/DOCUMENTO_COMPLETO_PROJETO.md em DOCX (o PDF sai do Word)
  montar_entrega.py          monta a pasta de entrega fora do repositório (TXT de links, checklist, cópias)
sql/                       camada analítica (Spark SQL, Databricks)
  03_gold.sql                9 views da camada ouro (modelo estrela)
  04_comentarios.sql         descrições de tabela e de 96 colunas (metadados que o Genie lê)
  05_dashboard_datasets_pagina4.sql   5 consultas dos datasets da página 4 do dashboard
genie/                     configuração e validação do Genie
  instrucoes_gerais.md       instruções do agente (colar na configuração)
  perguntas_sugeridas.md     perguntas de exemplo para o usuário
  exemplos_sql.sql           7 consultas de exemplo
  benchmarks.sql             16 benchmarks (10 com SQL de referência, 6 de limite)
  validacao_genie.md         pergunta, SQL de referência e resultado esperado, conferido contra pandas
  resultados_validacao.md    execuções no Databricks (13 de 16 e 16 de 16) e ajustes feitos
docs/                      documentação
  dicionario_metricas.md     indicadores, fórmulas e regras de leitura
  decisoes_tecnicas.md       decisões D1 a D7 e o porquê
  dq_checks.csv              verificações de qualidade dos dados
  dashboard.md               desenho do dashboard (páginas, datasets, filtros)
  analise_resultados.md      resultados interpretados das 11 perguntas e recomendações
  analise/                   tabelas (csv), gráficos (png) e relatorio_numerico.txt
  DOCUMENTO_COMPLETO_PROJETO.md/.docx/.pdf   documento com todo o desenvolvimento, passo a passo com imagens e caminhos
  figuras_documento/         figuras geradas para o documento completo
  exportar_documento.ps1     atualiza o sumário e exporta o DOCX para PDF (Word)
relatorio/                 documento de entrega no formato da Fase 3 (docx e pdf), com as figuras em relatorio/figuras/ (item 6 do enunciado)
apresentacao/              slides de apoio (pptx e pdf) e script de exportação
evidencias/                prints do dashboard e das validações do Genie
tests/                     testes da ouro contra pandas (sqlite3)
data/                      NÃO versionada (ver abaixo)
```

## Dados

A base e o documento oficiais não são versionados (decisão D6: não publicar dados brutos de alunos em repositório público). Baixe de
https://github.com/FIAP/Pos_Tech_DTAT/tree/main/Fase%205/Datathon os arquivos `BASE DE DADOS PEDE - DATATHON.xlsx` e `PEDE_ Pontos importantes - 2025.pdf` para `data/raw/`.
A camada prata gerada (`data/derived/silver_aluno_ano.csv`) também fica só local: não tem nome, e-mail nem outro dado pessoal, mas é por aluno.

## Como reproduzir

1. `pip install -r requirements.txt`
2. Dados em `data/raw/` (acima).
3. `python src/pede_prep.py` gera `data/derived/silver_aluno_ano.csv` (4.091 linhas, 1.964 alunos) e `de_para_ra_2025.csv` e `dq_checks.csv`.
4. `python tests/test_gold_sqlite.py` valida a ouro localmente (10 testes contra pandas).
5. `python src/analise.py` gera tabelas e gráficos em `docs/analise/`.
6. `python src/gerar_genie.py` confere benchmarks e exemplos e regenera `sql/04_comentarios.sql` e `genie/validacao_genie.md`.
7. `python src/gerar_figuras_relatorio.py` e `python src/gerar_relatorio.py` montam o documento de entrega; o PDF sai do Word via `docs/exportar_documento.ps1` (depois, `python src/gerar_documento.py --normalizar-autor relatorio/Datathon_Fase5_Passos_Magicos.docx`). `python src/gerar_apresentacao.py` monta os slides de apoio (PDF via `apresentacao/exportar.ps1`). A exportação para PDF só funciona em Windows com o Office.

No Databricks (Free Edition, catálogo `workspace`, esquema `passos_magicos`):

1. Criar o esquema e carregar `silver_aluno_ano.csv` como tabela `workspace.passos_magicos.silver_aluno_ano` (Add data > Create or modify table; confirmar o esquema de destino).
2. Executar `sql/03_gold.sql` (views) e `sql/04_comentarios.sql` (descrições).
3. Genie: criar o agente com as 8 views (todas menos `gold_trajetoria`), colar `genie/instrucoes_gerais.md`, cadastrar `genie/exemplos_sql.sql` em Examples e `genie/benchmarks.sql` em Benchmarks, e rodar os benchmarks.
4. Dashboard: 3 datasets sobre `gold_aluno_ano`, `gold_variacao_anual` e `gold_transicao_pedra` (páginas 1 a 3) e os 5 datasets de `sql/05_dashboard_datasets_pagina4.sql` (página 4); filtros globais de Gênero, Ano e Tipo de Instituição. Detalhes em `docs/dashboard.md`.

## Resultados em uma página

- IDA médio por ano: 6,09 (2022), 6,66 (2023), 6,38 (2024) e 5,94 (2025). Nos mesmos alunos, a variação foi +0,12 (não significativa), −0,45 e −0,59.
- O engajamento (IEG) é o indicador que mais separa as pedras: no quartil mais alto, 58% estão em Topázio; no mais baixo, 38% estão em Quartzo.
- O IDA, o IEG e o IPV respondem por cerca de dois terços da diferença de INDE entre Topázio e Quartzo.
- A autoavaliação (IAA) fica mais de 2 pontos acima do IDA em 46% a 61% dos alunos e quase não acompanha o desempenho (ρ de 0,11 a 0,15).
- A defasagem severa vai de 0,3% (2024) a 7,2% (2025), mas a base de 2025 não é comparável (reestruturação das fases); tratar como alerta, não como tendência.
- Regra de prioridade (INDE ≤ 7, IEG < 7,5, IDA < 5,5, IPV < 7; alta com 3 ou mais sinais), testada de 2024 para 2025: 30,6% dos alunos de prioridade alta passaram a Quartzo, contra 4,6% da baixa. Em 2025: 157 alunos em prioridade alta e 103 em média.
- Um modelo logístico não superou o INDE sozinho (AUC 0,843 contra 0,837); por isso a entrega usa a regra simples.

Detalhes, limites e recomendações em `docs/analise_resultados.md` e no documento completo.

## Estado

Tudo o que o enunciado pede está pronto; o vídeo foi gravado pelo grupo. Em 22/12/2026 o tratamento foi revisado com as melhorias propostas pelo grupo (versão 2 das camadas prata e ouro; ver `docs/revisao_tratamento_grupo.md`), a Genie foi revalidada (16 de 16) e o documento de entrega passou ao formato da Fase 3 (`relatorio/Datathon_Fase5_Passos_Magicos.pdf`). Veja o checklist e os links de entrega no documento completo (`docs/DOCUMENTO_COMPLETO_PROJETO.*`).
