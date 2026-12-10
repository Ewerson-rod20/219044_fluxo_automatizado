# Relatório diário de triagem de datasets tabulares para arritmia cardíaca

**Data da verificação:** 10/12/2026.  
**Tema:** arritmia cardíaca, com foco em fibrilação atrial (FA).  
**Critérios operacionais:** dados reais, tabulares, fora do UCI, DOI verificável, fonte oficial, pelo menos 500 registros, menos de 20 variáveis preditoras e pelo menos 50 exemplos por classe quando a tarefa for classificação.

## Resumo executivo

A verificação atual confirmou que o dataset selecionado permanece **10,000 RR Interval Data (9500 NAF & 500 PAF) from 24 h Holter recordings used for atrial fibrillation detection**, da Figshare. A página oficial informa 10.000 casos, 9.500 NAF e 500 PAF, CSV original com `rr_interval` e `label`, licença CC BY 4.0 e download público. A tabela analítica local agrega cada gravação em uma linha e contém 10 variáveis de entrada, evitando separar batimentos correlacionados entre partições.

O **SKIMS-ECG** atende preliminarmente ao formato tabular e ao tamanho: a fonte oficial informa 24.894 exames, 20 atributos por registro incluindo o alvo, dois CSVs, seis classes balanceadas e licença CC BY 4.0. Portanto, possui 19 preditores e atende ao limite de menos de 20 variáveis preditoras. Ele não substituiu a base atual porque a distribuição numérica específica da classe `cardiac arrhythmia`, o missingness observado nos arquivos e a adequação da tarefa binária ainda não foram inspecionados localmente nesta execução.

O **Kingston ICU AF** foi mantido como candidato próximo, mas reprovado para o protocolo atual: embora tenha 596 ECGs e DOI verificável, o conteúdo principal é waveform WFDB, a base é de UCI e o acesso aos arquivos exige registro e assinatura de acordo de uso.

## Estratégia e fontes

A verificação foi realizada em 10/12/2026. Foram consultadas fontes oficiais da Figshare e PhysioNet, conferindo DOI, formato, escala, classes, licença, acesso e documentação. Agregadores e snippets foram usados apenas como pistas. Waveforms e bases cuja unidade principal é sinal bruto foram mantidos como candidatos próximos, não como datasets tabulares elegíveis.

## Candidatos avaliados

| Dataset | Problema real | Formato tabular | Registros | Variáveis | DOI verificado | Não sintético | Já usado em IA? | Disponibilidade | Prontidão para ML | Recomendação |
|---|---|---:|---:|---:|---|---|---|---|---|---|
| [10,000 RR Interval Data](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112) | Detecção de PAF em Holter | CSV original; tabela derivada por gravação | 10.000 | 10 entradas na tabela derivada | [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2) | Sim | Sim, artigo associado | Alta para uso analítico local | Alta/Média | **Selecionado** |
| [SKIMS-ECG](https://figshare.com/articles/dataset/_b_i_SKIMS-ECG_i_b_b_A_Clinically_Validated_ECG_Feature_Dataset_for_Multi-Class_Cardiovascular_Disease_Detection_b_/30940976) | Classificação de doenças cardiovasculares, incluindo arritmia | Dois CSVs; features ECG e clínicas | 24.894 | 19 preditores e 1 alvo, conforme descrição | [10.6084/m9.figshare.30940976](https://doi.org/10.6084/m9.figshare.30940976) | Sim | A página declara aplicações em ML/XAI; evidência bibliográfica independente não foi aprofundada | Alta; CC BY 4.0 | Média/Alta, pendente de inspeção local dos arquivos | Candidato para estudo futuro |
| [Kingston ICU AF Dataset](https://physionet.org/content/kingston-icu-af/) | Detecção de FA/AFLT em UCI | Waveforms WFDB e metadata CSV | 596 ECGs | Metadata com 3 colunas; sinais com 4 leads | [10.13026/47wc-qk15](https://doi.org/10.13026/47wc-qk15) | Sim | Sim, benchmark publicado | Média; requer cadastro e DUA | Média | Reprovado: UCI, acesso restrito e waveform como conteúdo principal |
| [SHDB-AF](https://physionet.org/content/shdb-af/) | FA em Holter | Principalmente WFDB; CSV auxiliar | 122 sujeitos | Não confirmado como tabela analítica compacta | [10.13026/n6yq-fq90](https://doi.org/10.13026/n6yq-fq90) | Sim | Há publicações computacionais verificáveis | Alta | Média | Reprovado: waveform como conteúdo principal e menos de 500 sujeitos |
| [Heterogeneous Dataset of Arrhythmia](https://data.mendeley.com/datasets/mmhw3vhf6w/2) | Seis classes de arritmia | MAT com sinais e variáveis demográficas | 416 indivíduos | Não confirmado como tabela compacta | [10.17632/mmhw3vhf6w.2](https://doi.org/10.17632/mmhw3vhf6w.2) | Sim | Não foi localizada evidência suficiente nesta busca | Alta | Baixa/Média | Reprovado: menos de 500 registros e sinais MAT |

## Grupo 1 — Datasets já utilizados em IA ou aprendizado de máquina

O dataset de intervalos RR foi utilizado no artigo “Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis”, DOI [10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668). O Kingston ICU AF possui benchmark publicado para métodos feature-based, deep learning e foundation models. A página do SKIMS-ECG declara aplicações em machine learning, deep learning e explainable AI; essa declaração foi registrada como evidência de uso pretendido, mas não foi tratada como validação independente de resultados.

## Grupo 2 — Sem evidência localizada de uso em IA

Para o Heterogeneous Dataset of Arrhythmia, não foi localizada evidência clara, dentro das fontes e consultas realizadas em 10/12/2026, de aplicação direta em modelos de IA. Isso não significa que nunca tenha sido usado em IA; estudos não indexados ou sem citação do DOI podem não ter sido localizados.

## Dataset selecionado e pipeline

O dataset Figshare original contém `rr_interval` e `label`, com `1` para FA, `0` para NAF e `-1` para ruído ou artefato. Cada arquivo representa uma gravação Holter. A preparação local calcula estatísticas de cada gravação e produz 10.000 linhas com 10 variáveis de entrada e o alvo `label`.

O pipeline original usa 5-fold estratificado e cinco sementes. O pipeline avançado adiciona tuning restrito ao treinamento com 3-fold interno, MCC, CatBoost, LightGBM, HistGradientBoosting, importância por permutação, análise de sensibilidade e custo computacional. O TabPFN é verificado sem login interativo; no ambiente atual, permanece pendente de autorização única e pesos locais.

## Limitações

A busca não é uma revisão sistemática exaustiva. O dataset selecionado é desbalanceado, possui possível ruído e não tem validação externa neste protocolo. O download bruto tem aproximadamente 833 MB e não foi anexado nem versionado. A tabela derivada local não deve ser redistribuída sem verificar licença, privacidade e condições do artigo associado. Para o SKIMS-ECG, a descrição oficial informa classes balanceadas, mas a contagem exata da classe de arritmia e o missingness dos CSVs ainda precisam ser confirmados por inspeção do download.

## Referências

1. [Figshare — 10,000 RR Interval Data, registro 28000112, versão 2](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112).
2. [Zhang et al. — Clinician-artificial intelligence collaboration, DOI 10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668).
3. [Figshare — SKIMS-ECG, DOI 10.6084/m9.figshare.30940976](https://figshare.com/articles/dataset/_b_i_SKIMS-ECG_i_b_b_A_Clinically_Validated_ECG_Feature_Dataset_for_Multi-Class_Cardiovascular_Disease_Detection_b_/30940976).
4. [PhysioNet — Kingston ICU AF Dataset, DOI 10.13026/47wc-qk15](https://physionet.org/content/kingston-icu-af/).
5. [PhysioNet — SHDB-AF, DOI 10.13026/n6yq-fq90](https://physionet.org/content/shdb-af/).
6. [Mendeley Data — Heterogeneous Dataset of Arrhythmia, DOI 10.17632/mmhw3vhf6w.2](https://data.mendeley.com/datasets/mmhw3vhf6w/2).
