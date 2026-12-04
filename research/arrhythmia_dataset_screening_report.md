# Relatório diário de triagem de datasets tabulares para arritmia cardíaca

**Data da verificação:** 04/12/2026.  
**Tema:** arritmia cardíaca, com foco em fibrilação atrial (FA).  
**Critérios operacionais:** dados reais, tabulares, fora do UCI, DOI verificável, fonte oficial identificável, pelo menos 500 registros, menos de 20 variáveis e acesso/documentação suficientes. Para classificação, foram exigidos pelo menos 50 exemplos em cada classe quando essa informação estava disponível.

## Resumo executivo

Foram rechecadas fontes oficiais da Figshare, PhysioNet e Mendeley Data. O dataset selecionado permanece **10,000 RR Interval Data (9500 NAF & 500 PAF) from 24 h Holter recordings used for atrial fibrillation detection**, da Figshare. Ele é disponibilizado como CSV, tem 10.000 casos, classes explícitas NAF/PAF, DOI próprio, licença CC BY 4.0 e fonte oficial. Embora o download bruto seja grande, a tabela analítica usada pelo pipeline é compacta após a agregação de cada gravação em uma linha.

O dataset foi escolhido mesmo já tendo evidência publicada de uso em IA/ML, pois atende melhor aos critérios de tamanho, número de variáveis, rótulo e disponibilidade. A ausência de uso anterior não foi tratada como condição absoluta: a formulação correta é “não foi localizada evidência dentro das fontes e consultas realizadas”.

## Estratégia e fontes

A busca e a verificação foram realizadas em 04/12/2026. Foram abertas as páginas oficiais dos candidatos e conferidos DOI, formato, escala, classes, acesso, licença e documentação. Foram priorizados candidatos com formato tabular ou com possibilidade clara de tabela analítica compacta. Waveforms, imagens ECG e bases cuja unidade principal não é tabular foram excluídos, mesmo quando tinham muitos registros.

## Candidatos avaliados

| Dataset | Formato e escala | DOI/fonte | Decisão |
|---|---|---|---|
| [10,000 RR Interval Data](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112) | CSV; 10.000 casos, 9.500 NAF e 500 PAF; duas colunas originais | [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2); Figshare; CC BY 4.0 | **Selecionado** |
| [SHDB-AF: Japanese Holter ECG database](https://physionet.org/content/shdb-af/) | Principalmente waveforms WFDB; inclui `AdditionalData.csv`, 122 sujeitos; acesso público | [10.13026/n6yq-fq90](https://doi.org/10.13026/n6yq-fq90); PhysioNet | Candidato próximo; reprovado para este protocolo por ter waveform como conteúdo principal e menos de 500 sujeitos |
| [Kingston ICU AF Dataset](https://physionet.org/content/kingston-icu-af/) | 596 ECGs WFDB, 4 leads, metadata CSV; 497 sinus e 99 AF/AFLT | [10.13026/47wc-qk15](https://doi.org/10.13026/47wc-qk15); PhysioNet | Candidato próximo; reprovado por ser população ICU, acesso restrito e waveform como unidade principal |
| [Heterogeneous Dataset of Arrhythmia](https://data.mendeley.com/datasets/mmhw3vhf6w/2) | 416 indivíduos, sinais de 10 s em MAT e variáveis demográficas; seis classes | [10.17632/mmhw3vhf6w.2](https://doi.org/10.17632/mmhw3vhf6w.2); Mendeley Data | Reprovado: menos de 500 registros e conteúdo principal em sinais MAT, não tabela compacta |
| [Atrial fibrillation patient characteristics](https://figshare.com/articles/dataset/_Atrial_fibrillation_patient_characteristics_/171014) | Tabela suplementar de características clínicas; tamanho do arquivo exibido como 0 kB e contagem total de registros não confirmada na página | [10.1371/journal.pone.0054728.t001](https://doi.org/10.1371/journal.pone.0054728.t001); Figshare/PLOS | Candidato próximo; não confirmado como ≥500 registros |
| [ECG Arrhythmia Dataset for Cardiovascular Disease Detection](https://figshare.com/articles/dataset/ECG_Arrhythmia_Dataset_for_Cardiovascular_Disease_Detection/32249334) | 123.998 arquivos PNG, aproximadamente 967,55 MB | [10.25946/32249334](https://doi.org/10.25946/32249334); Figshare | Reprovado: imagens, não tabular; download grande |
| [Atrial Fibrillation annotations of ECG from MIMIC III matched subset](https://figshare.com/articles/dataset/Atrial_Fibrillation_annotations_of_electrocardiogram_from_MIMIC_III_matched_subset/12149091) | CSV de anotações associado a waveforms MIMIC-III; arquivo público pequeno | [10.6084/m9.figshare.12149091](https://doi.org/10.6084/m9.figshare.12149091); Figshare/PhysioNet | Reprovado: camada de anotações dependente de waveform e população ICU |

## Grupo 1 — Datasets já utilizados em IA ou aprendizado de máquina

O dataset Figshare de intervalos RR possui evidência verificável de uso no artigo “Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis”, DOI [10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668). O SHDB-AF também apresenta publicações e citações recentes que aplicam métodos computacionais a ECG, mas não foi selecionado porque sua unidade principal é waveform.

## Grupo 2 — Sem evidência localizada de uso em IA

Para o dataset de características clínicas e o dataset heterogêneo do Mendeley, não foi localizada evidência suficiente, dentro das consultas realizadas em 04/12/2026, de aplicação direta em modelos de IA que alterasse sua classificação. Isso não significa que nunca tenham sido utilizados em IA; estudos não indexados ou que não citam o DOI podem não ter sido localizados.

## Dataset selecionado

O dataset Figshare de intervalos RR possui duas colunas originais: `rr_interval`, intervalo entre picos R em milissegundos, e `label`, com `1` para FA, `0` para NAF e `-1` para ruído/artefato. Cada arquivo corresponde a uma gravação Holter de 24 horas. A página oficial informa 10.000 casos, 9.500 NAF e 500 PAF, e indica uso no artigo de Zhang et al., “Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis”, DOI [10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668).

Para evitar leakage, o pipeline agrega cada gravação em uma única linha com estatísticas RR e mantém a divisão no nível do Holter. A tabela derivada contém 10.000 linhas e 10 variáveis de entrada, além do alvo `label`. Ela atende ao mínimo de 500 registros e à exigência de pelo menos 50 exemplos por classe.

A disponibilidade foi classificada como **Alta para uso analítico local**: o registro, o download e a licença CC BY 4.0 são públicos. A prontidão para ML é **Média**, devido ao ruído, desbalanceamento, dependência temporal, necessidade de agregação e validade externa limitada.

## Limitações

A busca não é uma revisão sistemática exaustiva. Estudos não indexados, preprints ou páginas em outros idiomas podem não ter sido localizados. “Sem evidência localizada de uso em IA” não significa que nunca houve uso. O critério de 500 registros melhora a comparabilidade, mas não elimina diferenças de população, prevalência, qualidade de rótulos ou unidade de observação. O download bruto do dataset selecionado não foi anexado nem versionado.

## Referências

1. [Figshare — 10,000 RR Interval Data, registro 28000112, versão 2](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112).
2. [Zhang et al. — Clinician-artificial intelligence collaboration, DOI 10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668).
3. [PhysioNet — SHDB-AF, DOI 10.13026/n6yq-fq90](https://physionet.org/content/shdb-af/).
4. [PhysioNet — Kingston ICU AF Dataset, DOI 10.13026/47wc-qk15](https://physionet.org/content/kingston-icu-af/).
5. [Mendeley Data — Heterogeneous Dataset of Arrhythmia, DOI 10.17632/mmhw3vhf6w.2](https://data.mendeley.com/datasets/mmhw3vhf6w/2).
6. [Figshare — ECG Arrhythmia Dataset for Cardiovascular Disease Detection, DOI 10.25946/32249334](https://figshare.com/articles/dataset/ECG_Arrhythmia_Dataset_for_Cardiovascular_Disease_Detection/32249334).
7. [Figshare — Atrial Fibrillation annotations of ECG from MIMIC III](https://figshare.com/articles/dataset/Atrial_Fibrillation_annotations_of_electrocardiogram_from_MIMIC_III_matched_subset/12149091).
8. [Figshare/PLOS — Atrial fibrillation patient characteristics, DOI 10.1371/journal.pone.0054728.t001](https://doi.org/10.1371/journal.pone.0054728.t001).
