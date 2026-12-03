# Relatório diário de triagem de datasets tabulares para arritmia cardíaca

**Data da verificação:** 03/12/2026.  
**Tema:** arritmia cardíaca, com foco em fibrilação atrial (FA).  
**Critérios operacionais:** dados reais, tabulares, fora do UCI, DOI verificável, fonte oficial identificável, pelo menos 500 registros, menos de 20 variáveis e acesso/documentação suficientes. Para classificação, foram exigidos pelo menos 50 exemplos em cada classe quando essa informação estava disponível.

## Resumo executivo

Foram rechecados candidatos compactos e recentes em Figshare, Nature/Scientific Data e PhysioNet/Figshare. O dataset selecionado permanece **10,000 RR Interval Data (9500 NAF & 500 PAF) from 24 h Holter recordings used for atrial fibrillation detection**, da Figshare. Ele é disponibilizado como CSV, tem 10.000 casos, classes explícitas NAF/PAF, DOI próprio e fonte oficial. Embora o download bruto seja grande, a tabela analítica usada pelo pipeline é compacta após a agregação de cada gravação em uma linha.

O dataset foi escolhido mesmo já tendo evidência publicada de uso em IA/ML, pois atende melhor aos critérios de tamanho, número de variáveis, rótulo e disponibilidade. A ausência de uso anterior não foi tratada como condição absoluta: a formulação correta é “não foi localizada evidência dentro das fontes e consultas realizadas”.

## Estratégia e fontes

A busca foi realizada em 03/12/2026 usando páginas oficiais de Figshare, Nature/Scientific Data e registros de datasets. Foram priorizados candidatos com formato tabular ou com possibilidade clara de tabela analítica compacta. Waveforms, imagens ECG e bases cuja unidade principal não é tabular foram excluídos, mesmo quando tinham muitos registros.

## Candidatos avaliados

| Dataset | Formato e escala | DOI/fonte | Decisão |
|---|---|---|---|
| [10,000 RR Interval Data](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112) | CSV; 10.000 casos, 9.500 NAF e 500 PAF; duas colunas originais | [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2); Figshare | **Selecionado** |
| [Atrial fibrillation patient characteristics](https://figshare.com/articles/dataset/_Atrial_fibrillation_patient_characteristics_/171014) | Tabela suplementar de características clínicas; tamanho do arquivo exibido como 0 kB e contagem total de registros não confirmada na página | [10.1371/journal.pone.0054728.t001](https://doi.org/10.1371/journal.pone.0054728.t001); Figshare/PLOS | Candidato próximo; não confirmado como ≥500 registros |
| [BUT ECG Quality Database](https://www.nature.com/articles/s41597-026-07905-w) | WFDB com ECG/ACC e anotações; 18 gravações, 15 sujeitos e mais de 86 h anotadas | [10.1038/s41597-026-07905-w](https://doi.org/10.1038/s41597-026-07905-w); Nature/PhysioNet | Reprovado: waveform, poucos sujeitos e não é tabela analítica compacta |
| [ECG Arrhythmia Dataset for Cardiovascular Disease Detection](https://figshare.com/articles/dataset/ECG_Arrhythmia_Dataset_for_Cardiovascular_Disease_Detection/32249334) | 123.998 arquivos PNG, aproximadamente 967,55 MB | [10.25946/32249334](https://doi.org/10.25946/32249334); Figshare | Reprovado: imagens, não tabular; download grande |
| [Atrial Fibrillation annotations of ECG from MIMIC III matched subset](https://figshare.com/articles/dataset/Atrial_Fibrillation_annotations_of_electrocardiogram_from_MIMIC_III_matched_subset/12149091) | CSV de anotações associado a waveforms MIMIC-III; arquivo público pequeno | [10.6084/m9.figshare.12149091](https://doi.org/10.6084/m9.figshare.12149091); Figshare/PhysioNet | Reprovado: camada de anotações dependente de waveform e população ICU |

## Dataset selecionado

O dataset Figshare de intervalos RR possui duas colunas originais: `rr_interval`, intervalo entre picos R em milissegundos, e `label`, com `1` para FA, `0` para NAF e `-1` para ruído/artefato. Cada arquivo corresponde a uma gravação Holter de 24 horas. A página oficial informa 10.000 casos, 9.500 NAF e 500 PAF, e indica uso no artigo de Zhang et al., “Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis”, DOI [10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668).

Para evitar leakage, o pipeline agrega cada gravação em uma única linha com estatísticas RR e mantém a divisão no nível do Holter. A tabela derivada contém 10.000 linhas e 10 variáveis de entrada, além do alvo `label`. Ela atende ao novo mínimo de 500 registros e à exigência de pelo menos 50 exemplos por classe.

A disponibilidade foi classificada como **Média**: o registro e o download são públicos, mas condições de uso acadêmico, licença e eventual restrição de redistribuição devem ser verificadas antes de qualquer compartilhamento. A prontidão para ML é **Média**, devido ao ruído, desbalanceamento, dependência temporal, necessidade de agregação e validade externa limitada.

## Limitações

A busca não é uma revisão sistemática exaustiva. Estudos não indexados, preprints ou páginas em outros idiomas podem não ter sido localizados. “Sem evidência localizada de uso em IA” não significa que nunca houve uso. O critério de 500 registros melhora a comparabilidade, mas não elimina diferenças de população, prevalência, qualidade de rótulos ou unidade de observação. O download bruto do dataset selecionado não foi anexado nem versionado.

## Referências

1. [Figshare — 10,000 RR Interval Data, registro 28000112, versão 2](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112).
2. [Zhang et al. — Clinician-artificial intelligence collaboration, DOI 10.1016/j.medj.2025.100668](https://doi.org/10.1016/j.medj.2025.100668).
3. [Smital et al. — Real-world 24h+ ECG dataset with quality annotations, DOI 10.1038/s41597-026-07905-w](https://doi.org/10.1038/s41597-026-07905-w).
4. [Figshare — ECG Arrhythmia Dataset for Cardiovascular Disease Detection, DOI 10.25946/32249334](https://doi.org/10.25946/32249334).
5. [Figshare — Atrial Fibrillation annotations of ECG from MIMIC III, DOI 10.6084/m9.figshare.12149091](https://doi.org/10.6084/m9.figshare.12149091).
6. [Figshare/PLOS — Atrial fibrillation patient characteristics, DOI 10.1371/journal.pone.0054728.t001](https://doi.org/10.1371/journal.pone.0054728.t001).
