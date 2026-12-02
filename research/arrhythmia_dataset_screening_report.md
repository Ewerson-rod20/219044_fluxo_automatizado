# Relatório de triagem de datasets tabulares para arritmias

**Data da verificação:** 02/12/2026.  
**Tema:** identificação e prognóstico de arritmias cardíacas, com ênfase em fibrilação atrial (FA).  
**Escopo:** datasets reais, estruturados em linhas e colunas, com DOI verificável, fonte/documentação identificável, mais de 200 registros, menos de 20 variáveis preditoras, disponibilização recente, fora da UCI e download ou acesso possível.

## 1. Resumo executivo

Foi realizada a revisão de seis resultados fornecidos. O conjunto **“10,000 RR Interval Data (9500NAF & 500PAF) from 24 h Holter recordings used for atrial fibrillation detection”** foi selecionado como o único que atende integralmente aos critérios operacionais definidos: dados observacionais reais, formato CSV, DOI verificável, fonte oficial Figshare e publicação associada, 10.000 casos, duas variáveis tabulares (`rr_interval` e `label`), publicação recente, fora da UCI e download atualmente habilitado.

O dataset selecionado é apropriado para classificação/detecção de FA paroxística a partir de sequências de intervalos RR. Sua prontidão para ML é **Média**, pois exige controle de ruído, pré-processamento de séries, tratamento do desbalanceamento NAF/PAF e divisão por paciente ou gravação, nunca por linhas individuais. O acesso público do Figshare deve ser interpretado junto das restrições de uso acadêmico não comercial/MTA descritas no artigo associado.

Os candidatos MIMIC-IV e MIMIC-IV-ED têm forte valor científico e evidência publicada de uso em ML, mas não passam no filtro final como candidatos selecionados: são bancos relacionais com número de colunas acima do limite ou não definido, exigem construção de coorte e apresentam risco elevado de leakage temporal. O MIMIC-IV-ECG-Ext-ICD é uma camada de rótulos/metadados sem sinais ECG no próprio arquivo e, portanto, não é um dataset tabular autônomo adequado ao problema. Nenhum candidato foi classificado no Grupo 2; isso significa apenas que a busca fornecida encontrou evidência de uso em IA/ML para todos os candidatos avaliados, e não que outros usos não existam.

## 2. Tema e escopo da busca

A pesquisa foi interpretada como uma triagem de bases para tarefas de classificação, detecção ou prognóstico de arritmias, especialmente FA, em dados clínicos ou sinais derivados de registros cardíacos. Foram considerados como unidade de observação casos/gravações, hospitalizações, permanências em UTI, visitas de pronto-socorro e registros ECG, desde que o conteúdo principal fosse tabular ou relacional estruturado.

O filtro de “menos de 20 variáveis preditoras” foi aplicado à tabela candidata utilizável, e não a uma base relacional inteira que possa conter centenas de colunas distribuídas em várias tabelas. Quando a fonte não fornece uma tabela analítica pronta, isso foi tratado como limitação ou reprovação do candidato exato, sem inventar uma dimensão de features.

## 3. Estratégia, fontes e data de verificação

A revisão utilizou as evidências fornecidas para cada resultado e aplicou o fluxo da skill: identificação da fonte primária, conferência do DOI e da versão, confirmação do formato e da unidade de observação, busca de estudos verificáveis de IA/ML, verificação de acesso/licença e avaliação de prontidão.

A última verificação reportada para DOI, links, documentação e disponibilidade foi **02/12/2026**. Foram priorizadas páginas oficiais de PhysioNet/MIT/BIDMC, documentação do MIMIC, registros DOI, Figshare/API, publicações acadêmicas e páginas oficiais de citações. Agregadores foram usados apenas como evidência complementar, não como fonte original.

## 4. Critérios de inclusão e exclusão

### Inclusão

- dados observacionais, administrativos, experimentais ou clínicos reais;
- conteúdo principal tabular/estruturado em CSV, banco relacional ou formato equivalente;
- DOI próprio ou DOI associado a publicação, repositório ou documentação oficial;
- fonte original identificável e documentação de variáveis, amostra ou unidade;
- mais de 200 registros;
- menos de 20 variáveis preditoras na tabela candidata, ou possibilidade claramente documentada de uma tabela candidata com essa dimensão;
- publicação/disponibilização recente;
- fora do UCI Machine Learning Repository;
- acesso público ou instruções claras de acesso.

### Exclusão ou reprovação no filtro final

Foram reprovados candidatos com DOI incorreto, versão/data não confirmada, contagem de registros atribuída à versão errada, número de variáveis acima do limite, ausência de tabela analítica própria, conteúdo principal de metadados/rótulos sem os sinais necessários ou dependência de uma junção não definida. Bases de acesso credenciado não foram automaticamente excluídas, mas foram classificadas como disponibilidade Média e avaliadas separadamente da permissão legal de uso.

## 5. Grupo 1 — Datasets já utilizados em IA/ML

### 5.1 Dataset selecionado: 10,000 RR Interval Data (9500NAF & 500PAF)

- **Fonte:** Fan Lin, Xiaoyun Yang e Peng Zhang; Huazhong University of Science and Technology/Tongji Hospital, Wuhan, China; Figshare.
- **Link oficial:** [Figshare](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112).
- **API/estado:** [API Figshare](https://api.figshare.com/v2/articles/28000112), com registro público e download habilitado na verificação.
- **DOI do dataset:** [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2).
- **DOI associado:** [10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668).
- **Registros:** 10.000 casos/arquivos: 9.500 NAF e 500 PAF.
- **Variáveis:** duas colunas principais, `rr_interval` e `label`; `label=1` indica FA, `label=0` NAF e `label=-1` ruído/artefato.
- **Unidade:** cada arquivo representa um registro Holter de 24 horas; cada linha representa um intervalo RR consecutivo/batimento anotado.
- **Problema:** detecção/classificação de FA paroxística a partir de intervalos RR.
- **Evidência de IA/ML:** Zhang et al., “Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis”, *Med.*, 2025, DOI 10.1016/j.medj.2025.100668. O estudo aplicou um modelo deep learning UNet-LSTM para segmentação/detecção de FA; reportou, no nível de batimento, sensibilidade 0,974, especificidade 0,995, acurácia 0,995 e AUC 0,999 no conjunto de avaliação descrito. O código foi depositado no [Zenodo, 10.5281/zenodo.14829539](https://doi.org/10.5281/zenodo.14829539).
- **Disponibilidade:** Média. O Figshare está público e baixável, mas o artigo associado informa uso acadêmico não comercial e possível material transfer agreement para dados brutos/processados. Download público não equivale automaticamente a permissão comercial irrestrita.
- **Prontidão:** Média. São necessárias limpeza de valores `-1`, inspeção de faltantes, controle de comprimentos e outliers, representação/normalização de sequências, tratamento do forte desbalanceamento e particionamento por paciente/gravação. O nome do arquivo pode vazar a classe; intervalos do mesmo Holter não podem ser distribuídos entre treino e teste.
- **Riscos éticos/metodológicos:** dados clínicos de adultos, aprovação ética reportada no artigo, possível reidentificação indireta, viés de instituição/população, erro de anotação e generalização externa limitada.

### 5.2 MIMIC-IV — módulo Hosp, versão 3.1

- **Fonte oficial:** [PhysioNet MIMIC-IV v3.1](https://physionet.org/content/mimiciv/3.1/), BIDMC/MIT Laboratory for Computational Physiology.
- **DOI:** [10.13026/kpb9-mt58](https://doi.org/10.13026/kpb9-mt58).
- **Formato e escala:** banco relacional exportado em CSV; 22 tabelas do módulo Hosp, 546.028 hospitalizações e 223.452 indivíduos únicos nas contagens reportadas. A soma de 229 colunas não é uma matriz única de preditores.
- **Evidência de IA/ML:** Ledziński et al. (2025), estudo de mortalidade em pacientes com FA tratados com DOACs; Alomari et al. (2025), previsão de FA em pacientes críticos; além de benchmarks de ML/deep learning no MIMIC-IV.
- **Disponibilidade:** Média, com credenciamento PhysioNet, treinamento CITI e DUA.
- **Prontidão:** Média para a base-fonte, mas não passa no filtro de menos de 20 variáveis como fornecida. `diagnoses_icd` é definido na alta; usar esse campo como preditor contemporâneo do próprio diagnóstico gera leakage.
- **Decisão:** candidato próximo/reprovado no filtro final; não é selecionado.

### 5.3 MIMIC-IV — módulo ICU, versão 3.1

- **Fonte oficial:** [PhysioNet MIMIC-IV v3.1](https://physionet.org/content/mimiciv/3.1/), com [documentação ICU](https://mimic.mit.edu/docs/iv/modules/icu/).
- **DOI:** [10.13026/kpb9-mt58](https://doi.org/10.13026/kpb9-mt58).
- **Evidência de IA/ML:** Li et al. (2025), previsão de FA em insuficiência respiratória aguda, com XGBoost e Random Forest; AUC reportada de 0,816 e 0,822 em configurações descritas.
- **Problemas de validação:** o candidato misturava ICU com tabelas Hosp necessárias para diagnósticos; 94.458 foi uma contagem explicitamente associada à versão 3.0, não confirmada como contagem v3.1; não existe `feature_count` único para o banco relacional.
- **Decisão:** não passa exatamente como fornecido; candidato próximo/reprovado.

### 5.4 MIMIC-IV-ED

- **Fonte oficial:** [PhysioNet MIMIC-IV-ED](https://physionet.org/content/mimic-iv-ed/), com documentação de [edstays](https://mimic.mit.edu/docs/iv/modules/ed/edstays/), [triage](https://mimic.mit.edu/docs/iv/modules/ed/triage/), [vitalsign](https://mimic.mit.edu/docs/iv/modules/ed/vitalsign/) e [diagnosis](https://mimic.mit.edu/docs/iv/modules/ed/diagnosis/).
- **DOI correto da versão 2.2:** [10.13026/5ntk-km72](https://doi.org/10.13026/5ntk-km72). O DOI informado no candidato, 10.13026/5d8n-8r13, não foi confirmado.
- **Escala/formato:** aproximadamente 425.087 visitas ED; seis tabelas estruturadas e 52 colunas somadas, não 52 preditoras em uma matriz pronta.
- **Evidência de IA/ML:** Yen, Ma e Tsai (2024), *Diagnostics*, DOI 10.3390/diagnostics14171974, utilizou XGBoost, Random Forest, SVM e GEE para previsão de desfechos críticos.
- **Prontidão:** Média, mas com leakage potencial: diagnósticos são determinados após a alta do ED e `rhythm` pode ser o próprio alvo.
- **Decisão:** reprovado por DOI incorreto no candidato original e por não atender de forma inequívoca ao limite de menos de 20 preditoras.

### 5.5 MIMIC-IV-ECG-Ext-ICD: Diagnostic labels for MIMIC-IV-ECG

- **Fonte:** [PhysioNet, versão 1.0.0](https://physionet.org/content/mimic-iv-ecg-ext-icd-labels/1.0.0/).
- **DOI:** [10.13026/hdyc-1h77](https://doi.org/10.13026/hdyc-1h77).
- **Escala/formato:** CSV com 800.035 registros, 23 colunas, rótulos e metadados; os waveforms pertencem ao projeto separado [MIMIC-IV-ECG](https://physionet.org/content/mimic-iv-ecg/1.0/).
- **Evidência de IA/ML:** Strodthoff, Lopez Alcaraz e Haverkamp (2024), *European Heart Journal – Digital Health*, DOI 10.1093/ehjdh/ztae039, usou modelos S4 e convolucionais para classificação multilabel de códigos ICD.
- **Limitação decisiva:** o CSV não contém as ondas ECG; seus campos são majoritariamente rótulos, IDs, contexto e demografia. Como dataset tabular autônomo para predizer diagnósticos, há risco de usar o rótulo ou informação derivada do desfecho como entrada.
- **Decisão:** candidato próximo/reprovado; adequado como camada de rótulos para modelos de waveform, não como dataset tabular independente selecionado.

## 6. Grupo 2 — Datasets sem evidência localizada de uso em IA

Nenhum dos candidatos avaliados foi colocado neste grupo. Para todos eles foi localizada pelo menos uma publicação ou estudo verificável que demonstra uso em ML/IA. Essa classificação é limitada às fontes e consultas documentadas nesta revisão: **não foi localizada evidência, dentro das fontes e consultas realizadas, de um candidato elegível sem aplicação em IA**, mas isso não prova que nenhum uso não publicado, não indexado ou localizado em outras bases exista.

## 7. Tabela comparativa

| Dataset | Problema real | Formato tabular | Registros | Variáveis | DOI verificado | Não sintético | Já usado em IA? | Disponibilidade | Prontidão para ML | Recomendação |
|---|---|---:|---:|---:|---|---|---|---|---|---|
| [RR Interval Data 9500NAF/500PAF](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112) | Detecção de FA paroxística | CSV, séries RR | 10.000 casos | 2 | [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2) e DOI do artigo | Sim | Sim, UNet-LSTM | Média | Média | **Selecionado** |
| [MIMIC-IV Hosp v3.1](https://physionet.org/content/mimiciv/3.1/) | Diagnóstico/prognóstico hospitalar | Banco relacional/CSV | 546.028 hospitalizações | 229 colunas somadas | [10.13026/kpb9-mt58](https://doi.org/10.13026/kpb9-mt58) | Sim | Sim | Média | Média | Candidato próximo; excede o limite e exige coorte |
| [MIMIC-IV ICU v3.1](https://physionet.org/content/mimiciv/3.1/) | FA e desfechos em pacientes críticos | Banco relacional/CSV | Contagem v3.1 não confirmada; 94.458 era v3.0 | Não aplicável como total único | [10.13026/kpb9-mt58](https://doi.org/10.13026/kpb9-mt58) | Sim | Sim | Média | Média | Reprovado como fornecido |
| [MIMIC-IV-ED](https://physionet.org/content/mimic-iv-ed/) | Arritmias na admissão ED | 6 tabelas CSV | 425.087 visitas | 52 colunas somadas | [10.13026/5ntk-km72](https://doi.org/10.13026/5ntk-km72) | Sim | Sim | Média | Média | Reprovado: DOI original incorreto e >20 colunas |
| [MIMIC-IV-ECG-Ext-ICD](https://physionet.org/content/mimic-iv-ecg-ext-icd-labels/1.0.0/) | Rótulos ICD para ECG | CSV de metadados/rótulos | 800.035 ECGs | 23 | [10.13026/hdyc-1h77](https://doi.org/10.13026/hdyc-1h77) | Sim | Sim | Média | Baixa como tabular autônomo | Reprovado; requer waveform externo |
| MIMIC-IV coorte de arritmia proposta | Risco de arritmia | Tabela derivada não publicada | 364.627 informado, mas coorte não definida | 0/não informado | DOI da fonte, [10.13026/kpb9-mt58](https://doi.org/10.13026/kpb9-mt58) | Fonte real | Sim para MIMIC, não para a tabela exata | Média | Não avaliada para a tabela | Não selecionar sem especificação |

## 8. Ranking e recomendação

1. **RR Interval Data 9500NAF/500PAF — recomendado e selecionado.** É o único com tabela candidata pequena, rótulo claro, mais de 200 casos, DOI e download verificáveis, problema diretamente ligado à FA e evidência de uso em deep learning.
2. **MIMIC-IV Hosp v3.1 — forte candidato científico, mas não selecionado.** Tem grande escala e ampla documentação, porém é uma base relacional credentialed e a versão bruta não atende ao limite de menos de 20 preditoras sem uma etapa adicional de desenho de coorte.
3. **MIMIC-IV-ED — potencialmente útil após correção documental.** Possui sinais de triagem e escala, mas o DOI do candidato estava errado, os diagnósticos são pós-alta e a tabela completa excede o limite.
4. **MIMIC-IV ICU v3.1 — útil como fonte de origem, não como candidato exato.** Requer combinação com Hosp e não tem contagem/feature count v3.1 confirmados conforme descrito.
5. **MIMIC-IV-ECG-Ext-ICD — camada de rótulos, não dataset autônomo.** Deve ser combinado ao MIMIC-IV-ECG para qualquer modelo baseado no sinal.
6. **MIMIC-IV coorte de arritmia proposta — não especificada.** Não há tabela derivada publicada, unidade, n da coorte ou conjunto de preditores confirmados.

## 9. Avaliação de disponibilidade e prontidão para ML

### Dataset selecionado

A disponibilidade é **Média**: o registro Figshare e o ZIP estavam públicos e com download habilitado na data da verificação, mas a publicação associada descreve condições de uso acadêmico não comercial e possível MTA. A licença exibida pela API como CC BY 4.0 deve ser conciliada com as condições específicas do artigo e da procedência clínica antes de redistribuição ou uso comercial.

A prontidão é **Média**. O dataset possui rótulo explícito e apenas duas variáveis, mas os arquivos são sequências de comprimento potencialmente variável. O pipeline deve: remover ou modelar ruído `-1`; verificar faltantes, valores impossíveis e outliers; decidir se a unidade de predição é intervalo, janela ou gravação; preservar a ordem temporal; normalizar ou representar as sequências; avaliar desbalanceamento 9.500 NAF versus 500 PAF; e particionar por paciente/gravação. A divisão aleatória por linhas pode produzir dependência entre treino e teste e inflar o desempenho.

### Candidatos MIMIC

A disponibilidade é **Média**: os registros, documentação e BigQuery/CSV estão ativos, mas o acesso integral exige credenciamento, treinamento CITI e DUA. A prontidão também é **Média** para a fonte, e não para uma tabela analítica já pronta. A preparação requer joins, agregação temporal, seleção de códigos, tratamento de ausências, controle de pacientes repetidos e validação externa. Diagnósticos de alta, tratamentos posteriores e desfechos não podem ser usados antes do tempo de predição.

## 10. Limitações e possíveis falsos negativos

A revisão é uma triagem baseada nos resultados, fontes e evidências fornecidos; não constitui uma revisão sistemática exaustiva de toda a literatura. Estudos que usam um dataset sem citá-lo, preprints não indexados, trabalhos em idiomas não cobertos ou aplicações internas podem não ter sido localizados. Portanto, “sem evidência localizada” não significa “nunca utilizado”.

As contagens de MIMIC dependem de versão, módulo e tabela; não devem ser combinadas como se formassem uma matriz plana. Em particular, a contagem de 94.458 foi associada à versão 3.0 em uma das fontes, enquanto a documentação v3.1 reporta outras quantidades. A soma de colunas de tabelas relacionais não é automaticamente o número de features de um modelo.

Há risco de falso positivo metodológico quando um rótulo de alta, diagnóstico faturado, campo `rhythm`, nome de arquivo ou identificador de internação é incluído como preditor. A seleção do dataset RR também não elimina riscos de dependência entre segmentos da mesma gravação, mudança de distribuição entre centros e generalização limitada.

A data futura indicada no pedido, 02/12/2026, foi tratada como a data de verificação declarada para este relatório. Disponibilidade, versões, links, licenças e DOIs devem ser rechecados antes de iniciar um estudo ou redistribuir qualquer arquivo.

## 11. Referências completas

1. Figshare/API. **RR Interval Data (9500NAF & 500PAF)**. Registro 28000112, versão v2, DOI [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2). Disponível em: https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112. Verificado em 02/12/2026.
2. Zhang F. et al. **Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis**. *Med.*, 2025. DOI [10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668). Texto completo: https://www.cell.com/med/fulltext/S2666-6340(25)00095-9.
3. Zenodo. Código associado ao estudo de detecção de FA. DOI [10.5281/zenodo.14829539](https://doi.org/10.5281/zenodo.14829539).
4. Johnson A. E. W. et al. **MIMIC-IV, a freely accessible electronic health record dataset**. *Scientific Data*, 2023. DOI [10.1038/s41597-022-01899-x](https://doi.org/10.1038/s41597-022-01899-x).
5. PhysioNet. **MIMIC-IV, version 3.1**. DOI [10.13026/kpb9-mt58](https://doi.org/10.13026/kpb9-mt58). https://physionet.org/content/mimiciv/3.1/.
6. MIT Laboratory for Computational Physiology. **MIMIC-IV documentation**, módulos Hosp, ICU e ED. https://mimic.mit.edu/docs/iv/.
7. Li et al. **Predicting atrial fibrillation in patients with acute respiratory failure using machine learning: application of the MIMIC-III and MIMIC-IV datasets**. *Frontiers in Cardiovascular Medicine*, 2025. DOI [10.3389/fcvm.2025.1696609](https://doi.org/10.3389/fcvm.2025.1696609).
8. Yen C.-C., Ma W.-F., Tsai J.-M. **Interpretable Machine Learning Models for Predicting Critical Outcomes in Patients with Suspected Urinary Tract Infection with Positive Urine Culture**. *Diagnostics*, 2024. DOI [10.3390/diagnostics14171974](https://doi.org/10.3390/diagnostics14171974).
9. PhysioNet. **MIMIC-IV-ED, version 2.2**. DOI correto [10.13026/5ntk-km72](https://doi.org/10.13026/5ntk-km72). https://physionet.org/content/mimic-iv-ed/.
10. PhysioNet. **MIMIC-IV-ECG-Ext-ICD: Diagnostic labels for MIMIC-IV-ECG, version 1.0.0**. DOI [10.13026/hdyc-1h77](https://doi.org/10.13026/hdyc-1h77). https://physionet.org/content/mimic-iv-ecg-ext-icd-labels/1.0.0/.
11. Strodthoff N., Lopez Alcaraz J. M., Haverkamp W. **Prospects for Artificial Intelligence-Enhanced ECG as a Unified Screening Tool for Cardiac and Non-Cardiac Conditions – An Explorative Study in Emergency Care**. *European Heart Journal – Digital Health*, 2024. DOI [10.1093/ehjdh/ztae039](https://doi.org/10.1093/ehjdh/ztae039).
12. Guan et al. **Interpretable machine learning model for new-onset atrial fibrillation prediction in critically ill patients: a multi-center study**. *Critical Care*, 2024. DOI [10.1186/s13054-024-05138-0](https://doi.org/10.1186/s13054-024-05138-0).
13. Nguyen e Mittal. **Machine Learning Prediction of ICU Mortality and Length of Stay in Atrial Fibrillation: A MIMIC-IV/MIMIC-III Study**. *Healthcare*, 2026. DOI [10.3390/healthcare14030356](https://doi.org/10.3390/healthcare14030356).

## Conclusão da triagem

**Selecionar apenas o dataset RR Interval Data (9500NAF/500PAF).** Ele é o único candidato fornecido que combina fonte e DOI verificáveis, mais de 200 registros, menos de 20 variáveis preditoras, dados reais, atualidade, disponibilidade possível e adequação direta ao problema de FA. Os demais devem ser tratados como candidatos próximos, fontes para coortes derivadas ou camadas auxiliares, não como datasets selecionados sob todos os critérios simultaneamente.
