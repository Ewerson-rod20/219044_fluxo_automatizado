# Relatório comparativo de triagem de datasets

## 1. Critérios e regra de decisão

Foi aplicada a seguinte regra, conforme solicitado: selecionar no máximo um dataset que satisfaça simultaneamente:

1. formato tabular;
2. mais de 200 amostras/observações;
3. menos de 20 variáveis preditoras;
4. publicação, depósito ou atualização recente;
5. fora do UCI Machine Learning Repository;
6. ausência de evidência localizada de uso anterior em estudo de IA/ML.

A expressão **ausência de evidência localizada** é tratada de forma epistemicamente limitada: significa que as buscas e fontes reportadas não encontraram um uso anterior do dataset exato em previsão, regressão, classificação ou outro estudo de ML/IA. Não significa prova absoluta de que o dataset jamais tenha sido usado.

Para a contagem de variáveis, foi usado o `feature_count` reportado em cada resultado como proxy conservador. Quando há um alvo explícito, o número de preditores efetivos pode ser menor em uma unidade; a decisão exige, de todo modo, que a representação tabular tenha menos de 20 variáveis candidatas a preditor.

## 2. Resultado resumido

| Dataset | Tabular | Amostras | Variáveis reportadas | Recente | Fora da UCI | Evidência localizada de uso anterior em IA/ML | Decisão |
|---|---:|---:|---:|---:|---:|---:|---|
| 2024 school recess and heat | Sim | 1.006 | 17 | Sim — publicação/atualização em 2025 | Sim | Não localizada para ML preditivo; há uso anterior com ANOVA, não ML | **Passa** |
| Artificial Social Intelligence for Successful Teams (ASIST) Study 1 Falcon Testbed Dataset | Sim, para o arquivo específico | 225 | 4 | Sim — publicação em 2025 | Sim | Não localizada para este Study 1/arquivo; há literatura de ML sobre outro estudo do programa ASIST | **Passa com ressalva de escopo** |
| Dataset of Instagram Engagement and Content Strategies of US and UK Legacy Media | Sim | 9.467 | 9 | Sim — publicação em 2025 | Sim | Não localizada para ML preditivo; artigo associado usa análise descritiva, NLP/BERT e redes | **Passa com ressalva sobre IA/NLP prévia** |
| AQUAIR Dataset | Sim | 23.856 | 6 variáveis ambientais | Sim — publicação em 2025 | Sim | Não localizada para uso independente em ML; o artigo apresenta o dataset e discute usos futuros | **Passa** |
| Replication Data for: Increased sociality has benefits but also costs for burying beetles in a harsh environment | Sim | 266 | 6 | Sim — publicação em 2026 | Sim | Não localizada; artigo associado usa análises biológicas, não ML | **Passa** |
| Air Quality Data 2023 | Sim, em workbook XLSX | 43.806 | 19 variáveis descritas | Sim — disponibilização em 2025 | Sim | Não localizada para o dataset específico de Omã | **Passa, no limite dimensional** |
| Air Quality Data 2024 | Sim, em workbook XLSX | 43.920 | 18 variáveis medidas/reportadas no arquivo | Sim — disponibilização em 2025 | Sim | Não localizada para o dataset específico de Omã | **Passa, com ressalva estrutural** |

Todos os sete candidatos reportados satisfazem formalmente os filtros com base nas evidências fornecidas. Portanto, a decisão precisa usar a qualidade da verificação, a clareza do escopo e a adequação prática, sem transformar uma busca negativa em garantia de ineditismo.

## 3. Comparação detalhada

### 3.1 2024 school recess and heat

- **Fonte:** ASU Library Research Data Repository / Active Schools & Communities Lab.
- **Observações e variáveis:** 1.006 observações e 17 variáveis, confirmadas pelo metadado oficial e pela leitura local do CSV como TSV.
- **Recência:** versão 2.0 publicada em 2025-06-23; o arquivo foi depositado/atualizado em 2025-08-29. A coleta ocorreu em 2024-08-01 na região metropolitana de Phoenix.
- **Formato e acesso:** CSV público, download direto pela API e leitura direta em pandas.
- **Fora da UCI:** o DOI e o repositório são da Arizona State University; não foi localizado registro no UCI.
- **Uso anterior:** não foi localizado uso do nome exato em ML, IA, prediction, regression ou classification. Existe artigo associado com dados de 317 estudantes, mas com ANOVAs one-way e testes post hoc, não ML preditivo.
- **Ressalva:** o README contém uma inconsistência, indicando incorretamente 17 casos/linhas; metadado e arquivo confirmam 1.006 linhas.
- **Alvo plausível:** `Positive affect` para regressão; alternativamente, `Hot` para classificação ordinal/categórica.

### 3.2 ASIST Study 1 Falcon Testbed Dataset

- **Fonte:** ASU Library Research Data Repository / Aptima.
- **Observações e variáveis:** 225 linhas e 4 colunas no arquivo `assignment_sheet_anonymized.csv`; o depósito completo é maior e heterogêneo.
- **Recência:** publicação em 2025-08-18; a coleta ocorreu em 2020.
- **Formato e acesso:** arquivo tab-delimitado, público e baixável diretamente.
- **Fora da UCI:** DOI e repositório independentes do UCI.
- **Uso anterior:** não foi localizado uso deste Study 1/arquivo em ML. Há literatura de ML do programa ASIST que usa o Study 3, não este arquivo.
- **Ressalva:** o critério dimensional e amostral vale para um arquivo específico, não para todo o dataset depositado. O campo `File name` pode conter informação de condição experimental e gerar vazamento.
- **Alvo plausível:** `Completed` (Yes/No) para classificação.

### 3.3 Dataset de engagement do Instagram

- **Fonte:** CORA.Repositori de Dades de Recerca / Universitat de Barcelona.
- **Observações e variáveis:** 9.467 observações e 9 variáveis no arquivo tab-delimitado.
- **Recência:** publicação e lançamento de metadados em 2025-06-02; depósito em 2024-06-17.
- **Formato e acesso:** arquivo público, disponível em CSV, Tab-Delimited e RData, com licença CC BY 4.0.
- **Fora da UCI:** DOI e registro CORA, sem entrada UCI localizada.
- **Uso anterior:** não foi localizado estudo de ML preditivo com o dataset exato. Porém, o artigo associado já usa técnicas de IA/NLP, incluindo BERT, além de análise descritiva, entidades, redes e visualização. Assim, não seria correto apresentá-lo como totalmente não utilizado em IA.
- **Alvo plausível:** likes, comentários ou uma medida composta de engagement; o cabeçalho deve ser conferido antes da modelagem.

### 3.4 AQUAIR Dataset

- **Fonte:** Figshare; Sabiri, Houmaidi, El Maadi e Chtouki, com coleta no Centre National d’Hydrobiologie et de Pisciculture, Marrocos.
- **Observações e variáveis:** 23.856 registros em dois CSVs, com seis variáveis ambientais (`temp`, `humid`, `co2`, `voc`, `pm25`, `pm10`), além de timestamp e score.
- **Recência:** publicação em 2025-05-05; atualização do registro em 2025-10-01. Coleta entre 2024-10-14 e 2025-01-09.
- **Formato e acesso:** CSVs oficiais baixáveis diretamente; licença CC BY 4.0.
- **Fora da UCI:** registro Figshare independente, sem entrada UCI localizada.
- **Uso anterior:** não foi localizado trabalho independente que treinasse/avaliasse ML no dataset; o artigo que apresenta o próprio conjunto discute forecasting, detecção de anomalias e ML como aplicações/possibilidades, não como evidência de uso anterior independente.
- **Alvo plausível:** `score` para regressão a partir das seis variáveis ambientais; alternativamente, previsão temporal de CO2, PM2.5 ou temperatura.
- **Ressalva:** `score` é um índice IEQ proprietário, não uma medida de saúde dos peixes.

### 3.5 Replication Data sobre besouros enterradores

- **Fonte:** ASU Library Research Data Repository.
- **Observações e variáveis:** 266 observações e 6 variáveis no `Experiment2c2.csv`.
- **Recência:** publicação em 2026-09-22 e release da versão 2.0 em 2026-09-25, conforme as evidências fornecidas.
- **Formato e acesso:** CSV público, também oferecido em formatos tab-delimited e RData, lido diretamente com pandas.
- **Fora da UCI:** depósito ASU com DOI próprio e licença CC0 1.0, sem registro UCI localizado.
- **Uso anterior:** não foi localizado estudo de ML/IA; o artigo associado usa análises experimentais/biológicas.
- **Alvo plausível:** número de larvas sobreviventes à eclosão para regressão; ou derivação de sobrevivência > 0 para classificação.
- **Ressalva:** `Number of larvae dead before eclosion` é composicionalmente relacionado ao desfecho de sobrevivência e deve ser tratado para evitar uma formulação com informação redundante ou vazamento.

### 3.6 Air Quality Data 2023

- **Fonte:** Environment Authority / National Open Data Portal do Sultanato de Omã.
- **Observações e variáveis:** 43.806 registros horários empilhados de cinco estações; 19 variáveis ambientais/operacionais descritas.
- **Recência:** arquivos adicionados em 2025-03-19; a série cobre 2023.
- **Formato e acesso:** workbook XLSX oficial, baixável e legível com pandas/openpyxl.
- **Fora da UCI:** portal governamental de Omã, sem registro UCI localizado.
- **Uso anterior:** não foi localizado uso do dataset específico em ML/IA.
- **Alvo plausível:** PM25 para regressão ou previsão horária.
- **Ressalva:** é o candidato no limite do critério dimensional. Há timestamp adicional, diferenças de disponibilidade entre estações e linhas de cabeçalho/metadados que precisam ser removidas; as 19 variáveis são a contagem oficial descrita, não necessariamente o mesmo conjunto preenchido em cada estação.

### 3.7 Air Quality Data 2024

- **Fonte:** Environment Authority / National Open Data Portal do Sultanato de Omã.
- **Observações e variáveis:** 43.920 registros estação-hora em cinco estações; 18 variáveis medidas/reportadas no arquivo, com variação entre estações.
- **Recência:** arquivo adicionado em 2025-03-19; medições de 2024, com timestamp final em 2025-01-01 00:00.
- **Formato e acesso:** ZIP oficial contendo XLSX, legível após limpeza das linhas específicas de cabeçalho/unidades/limites.
- **Fora da UCI:** portal oficial de Omã, sem registro UCI localizado.
- **Uso anterior:** não foi localizado uso do dataset exato por UUID/título em ML/IA.
- **Alvo plausível:** PM25 no horário corrente ou seguinte para regressão temporal.
- **Ressalva:** a página/documentação menciona 22 itens de dicionário, enquanto as planilhas têm 18 ou 19 colunas totais conforme a estação; portanto, a contagem depende de distinguir variáveis centrais, timestamp e estatísticas opcionais. O pré-processamento é mais trabalhoso que nos CSVs selecionados.

## 4. Decisão

### Dataset selecionado

**2024 school recess and heat**

- **URL do dataset:** https://dataverse.asu.edu/dataset.xhtml?persistentId=doi:10.48349/ASU/WDBBII
- **URL de download:** https://dataverse.asu.edu/api/access/datafile/41230
- **Amostras:** 1.006
- **Variáveis reportadas:** 17
- **Alvo recomendado:** `Positive affect` como alvo contínuo para regressão. Como alternativa, `Hot` pode ser usado em classificação, desde que a codificação ordinal seja validada.

### Justificativa da seleção

Este é o candidato mais equilibrado entre conformidade e verificabilidade operacional. O arquivo é um CSV tabular único, público e diretamente baixável; suas dimensões foram confirmadas tanto pelo metadado oficial quanto pela leitura do arquivo; tem 1.006 observações e 17 variáveis, ficando confortavelmente abaixo do limite de 20; foi publicado/atualizado recentemente, em 2025; está em um repositório institucional da ASU, não no UCI; e não foi localizada evidência de uso anterior do dataset exato em estudo de IA/ML preditivo. A ressalva do README é claramente identificável e não altera a contagem confirmada do arquivo.

O AQUAIR e os dois datasets de qualidade do ar de Omã também passam e são fortes alternativas, especialmente para séries temporais. Entretanto, o AQUAIR tem uma semântica de alvo mais proprietária (`score`), enquanto os workbooks de Omã exigem limpeza estrutural e têm contagens de variáveis menos uniformes. O ASIST passa apenas para um arquivo específico de um depósito maior. O dataset de Instagram já aparece associado a técnicas de IA/NLP, ainda que não a ML preditivo. O dataset de besouros é válido, mas apresenta maior risco de relação composicional entre variáveis de desfecho.

## 5. Limitações e cautelas

1. **Busca negativa não é prova de ineditismo.** A conclusão sobre ausência de uso anterior é limitada às buscas, páginas e artigos localizados nos resultados fornecidos.
2. **“Recente” foi interpretado como publicação, depósito ou atualização em 2025/2026.** A data de coleta pode ser anterior, como no ASIST e no dataset de besouros.
3. **Feature count não equivale necessariamente ao número final de preditores.** Alvos, identificadores, timestamps e variáveis derivadas devem ser removidos ou tratados antes da modelagem.
4. **Vazamento de informação deve ser avaliado.** No ASIST, o caminho/nome do arquivo pode codificar condições; no dataset escolar, identificadores de escola/professor e variáveis semanticamente próximas ao alvo devem ser examinados.
5. **Amostras podem não ser independentes.** O dataset escolar pode conter agrupamento por escola, professor ou temperatura; os dados de Omã têm repetição temporal por estação; o AQUAIR é série temporal. Validação aleatória simples pode superestimar desempenho.
6. **Licença e ética precisam ser verificadas antes do uso.** O dataset escolar envolve respostas de contexto escolar e deve ser usado com cuidado quanto à privacidade, mesmo sendo público.
7. **A inconsistência do README escolar deve ser registrada.** A documentação textual menciona 17 casos/linhas, mas metadado e CSV confirmam 1.006 observações. O arquivo efetivamente baixado deve ser a autoridade para a contagem operacional.

## 6. Fontes principais

As fontes abaixo são as originais ou diretamente associadas aos sete candidatos e sustentam a comparação:

- https://dataverse.asu.edu/dataset.xhtml?persistentId=doi:10.48349/ASU/WDBBII
- https://dataverse.asu.edu/api/access/datafile/41230
- https://doi.org/10.48349/ASU/WDBBII
- https://dataverse.asu.edu/dataset.xhtml?persistentId=doi:10.48349/ASU/1CY5AR
- https://dataverse.asu.edu/api/access/datafile/41204
- https://doi.org/10.48349/ASU/1CY5AR
- https://dataverse.csuc.cat/dataset.xhtml?persistentId=doi:10.34810/DATA1422
- https://dataverse.csuc.cat/file.xhtml?fileId=101997&version=1.0
- https://doi.org/10.34810/DATA1422
- https://figshare.com/articles/dataset/AQUAIR_Dataset/28934375
- https://api.figshare.com/v2/articles/28934375
- https://figshare.com/ndownloader/articles/28934375/versions/1
- https://doi.org/10.6084/m9.figshare.28934375.v1
- https://dataverse.asu.edu/dataset.xhtml?persistentId=doi:10.48349/ASU/KEQDIR
- https://dataverse.asu.edu/api/access/datafile/41614?format=original
- https://academic.oup.com/beheco/article/doi/10.1093/beheco/arag129/9025963
- https://opendata.gov.om/en/datasets/5d058c1d-ca2a-4f66-8eeb-c44480dd7d43
- https://opendata.gov.om/api/v1/datasets/5d058c1d-ca2a-4f66-8eeb-c44480dd7d43/files
- https://opendata.gov.om/api/v1/datasets/file/273ac480-50b6-45cc-897d-170ea8c4aafc/1
- https://opendata.gov.om/datasets/83a0107a-27d7-4c8b-98a8-120f80676f63
- https://opendata.gov.om/api/v1/datasets/83a0107a-27d7-4c8b-98a8-120f80676f63/files?lang=en
- https://opendata.gov.om/license
