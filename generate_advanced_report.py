#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd

def main():
    p=argparse.ArgumentParser(); p.add_argument('--input',default='results/advanced_model_results.json'); p.add_argument('--output',default='reports/advanced_model_performance_report.md'); a=p.parse_args()
    r=json.loads(Path(a.input).read_text(encoding='utf-8')); m=r['metadata']; rows=pd.DataFrame(r.get('rows',[])); imp=pd.DataFrame(r.get('permutation_importance',[])); sens=pd.DataFrame(r.get('sensitivity',[]))
    if not rows.empty:
        summary=rows.groupby('model',as_index=False).agg({c:['mean','std'] for c in ['balanced_accuracy','f1','mcc','roc_auc','average_precision','elapsed_seconds','peak_memory_mb']})
        summary.columns=['Modelo']+[f'{a}_{b}' for a,b in summary.columns.tolist()[1:]]
        summary_md=summary.to_markdown(index=False,floatfmt='.4f')
    else: summary_md='Nenhum modelo concluiu.'
    if not imp.empty:
        top=imp.groupby('feature',as_index=False)['importance_mean'].mean().sort_values('importance_mean',ascending=False).head(10)
        imp_md=top.to_markdown(index=False,floatfmt='.5f')
    else: imp_md='Não disponível.'
    if not sens.empty:
        sm=sens.groupby('feature',as_index=False)[['delta_average_precision','delta_f1']].mean().sort_values('delta_average_precision',ascending=False).head(10)
        sens_md=sm.to_markdown(index=False,floatfmt='.5f')
    else: sens_md='Não disponível.'
    failed=[]
    for rep in r['repetitions']:
        for name,info in rep['models'].items():
            if info.get('status')!='completed': failed.append(f"{name}: {info.get('reason','não concluído')}")
    report=f'''# Relatório avançado de modelagem — fibrilação atrial

**Gerado em:** {datetime.now(timezone.utc).isoformat()}  
**Dataset:** {m['dataset_name']}  
**Objetivo:** complementar o protocolo original com avaliação rigorosa para o projeto final da disciplina.

## Protocolo sem leakage

A divisão holdout estratificada de 20% foi feita antes do ajuste. Em cada repetição, o tuning ocorreu exclusivamente na partição de treino com `GridSearchCV` estratificado de 3 folds e seleção por PR-AUC. O holdout permaneceu intocado até a avaliação final. O procedimento foi repetido com as sementes {m['seeds']}.

## Modelos e métricas

Foram avaliados Regressão Logística, Random Forest, HistGradientBoosting e SVC com busca de hiperparâmetros. Quando instalados no ambiente, CatBoost e LightGBM são incluídos automaticamente. A métrica MCC foi adicionada por ser informativa em classes desbalanceadas. Também foram registradas balanced accuracy, precisão, recall, F1, ROC-AUC e PR-AUC.

**Tabela 1 — Média e desvio-padrão entre repetições.**

{summary_md}

## Foundation model tabular

O pipeline verifica a disponibilidade do TabPFN sem forçar download de pesos na execução diária. Estado observado: `{m['optional_components'].get('tabpfn')}`. Quando o pacote e os pesos forem disponibilizados no ambiente, a integração deve ser habilitada em uma execução controlada e documentada, mantendo o holdout separado.

## Interpretabilidade por permutação

A importância por permutação foi calculada no holdout para cada modelo concluído, com 10 repetições. As importâncias são associativas e não constituem evidência causal.

**Tabela 2 — Dez variáveis com maior importância média.**

{imp_md}

## Análise de sensibilidade

Cada variável foi substituída individualmente pela mediana observada no treino, sem recalibrar o modelo. A queda em PR-AUC e F1 quantifica a sensibilidade operacional do modelo àquela variável.

**Tabela 3 — Maiores quedas médias após ablação individual.**

{sens_md}

## Custo computacional e reprodutibilidade

O JSON registra tempo de execução e pico de memória por modelo e repetição. O ambiente foi Python `{m['python']}`, NumPy `{m['numpy']}` e scikit-learn `{m['scikit_learn']}`. Os arquivos auxiliares são `advanced_model_metrics.csv`, `permutation_importance.csv` e `sensitivity_analysis.csv`.

## Componentes não concluídos

{chr(10).join('- '+x for x in failed) if failed else 'Todos os modelos disponíveis foram concluídos.'}

## Limitações

A base permanece fortemente desbalanceada e derivada de gravações Holter. A agregação reduz leakage entre batimentos, mas pode remover dinâmica temporal relevante. A avaliação é interna ao dataset e não substitui validação externa, calibração clínica ou análise por especialista. O TabPFN não deve ser considerado avaliado enquanto seu estado não for `completed` no JSON.

## Arquivos e referências

- Resultados completos: `results/advanced_model_results.json`.
- Métricas: `reports/advanced_model_metrics.csv`.
- Importância: `reports/permutation_importance.csv`.
- Sensibilidade: `reports/sensitivity_analysis.csv`.
- Dataset: [Figshare, DOI 10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2).

*Relatório gerado automaticamente em {datetime.now(timezone.utc).isoformat()}.*
'''
    Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(report,encoding='utf-8'); print('Relatório avançado salvo em:',a.output)
if __name__=='__main__': main()
