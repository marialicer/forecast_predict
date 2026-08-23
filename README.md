# Previsão de Faturamento Diário - Vetta Comércio Digital

Projeto de séries temporais (ARIMA / SARIMA / Auto ARIMA) aplicado à previsão de faturamento diário de um e-commerce, estruturado com a metodologia **CRISP-DM**.

---

## 1. Entendimento do Negócio (Business Understanding)

### A empresa

**Vetta Comércio Digital** é um marketplace fictício brasileiro que conecta pequenos e médios vendedores a consumidores finais. A área financeira da empresa é responsável por planejar o caixa e as reservas de capital com base na receita esperada de curto prazo.

### O problema

O faturamento diário da Vetta vem oscilando de forma pouco previsível nos últimos meses, o que dificulta o planejamento financeiro de curto prazo: decisões como quanto reservar em caixa, quando negociar prazos com fornecedores e quando liberar orçamento para campanhas de marketing acabam sendo tomadas sem uma base estatística, apenas com base no histórico recente observado "a olho".

### Objetivo do projeto

Construir um modelo de previsão do faturamento diário para as próximas duas semanas, dando à área financeira uma referência numérica para antecipar ajustes de caixa e evitar decisões reativas.

### Critério de sucesso

O modelo deve superar, em MAE e RMSE, uma previsão ingênua baseada na média histórica (baseline), garantindo que o investimento em um modelo estatístico traga ganho real sobre o método atual.

---

## 2. Entendimento dos Dados (Data Understanding)

- **Fonte:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Tabelas utilizadas:** `olist_orders_dataset.csv`, `olist_order_items_dataset.csv`
- **Variável de interesse:** soma diária de `price` (valor dos itens vendidos), como proxy de volume de pedidos a processar
- **Período disponível:** setembro/2016 a outubro/2018

### Principais achados da análise exploratória

- Volume muito baixo e irregular entre set/2016 e dez/2016 (fase inicial da plataforma)
- Pico atípico em novembro/2017, coincidindo com a Black Friday
- Sazonalidade semanal clara (picos e vales a cada 7 dias)
- **Dados incompletos a partir de ~26/08/2018**, com volume caindo a zero, limitação de coleta do dataset

---

## 3. Preparação dos Dados (Data Preparation)

1. Junção de `orders` e `order_items` por `order_id`
2. Exclusão de pedidos com status `canceled` e `unavailable`
3. Agregação por data de compra (soma de `price` por dia)
4. Corte da série antes de `2017-01-01` (volume inicial não representativo)
5. Reindexação para frequência diária (`asfreq('D')`) e preenchimento de dias sem venda com `0`
6. **Corte da cauda final da série em `2018-08-22`**, removendo o período de dados incompletos identificado na etapa de avaliação
7. Diferenciação de 1ª ordem (`d = 1`) para tornar a série estacionária, confirmada pelos testes ADF e KPSS

---

## 4. Modelagem (Modeling)

Split temporal: últimos 14 dias da série (já tratada) como teste, restante como treino.

| Modelo | Parâmetros |
|---|---|
| ARIMA manual | (1, 1, 1) |
| Auto ARIMA | busca automática (`d=1`, sem sazonalidade) |
| SARIMA | (1, 1, 1)(1, 1, 1, 7) |
| Baseline | média histórica do treino |

Ordens (p, d, q) definidas a partir da análise de ACF/PACF e dos testes de estacionariedade (ADF + KPSS).

---

## 5. Avaliação (Evaluation)

| Modelo | MAE | RMSE | MAPE (%) |
|---|---|---|---|
| **ARIMA** | **8.942,89** | **10.547,25** | 32,97 |
| Auto ARIMA | 9.661,16 | 11.789,78 | 36,03 |
| SARIMA | 9.728,29 | 11.760,39 | 35,60 |
| Baseline | 10.629,24 | 12.679,78 | **29,42** |

**Leitura para o negócio:** os três modelos superam o baseline em MAE e RMSE, validando o critério de sucesso definido na etapa 1, ou seja, há ganho real em usar um modelo estatístico como referência para o planejamento de caixa da Vetta, em vez de decisão manual. O MAPE mais baixo do baseline se deve à natureza da métrica (penaliza mais erros percentuais em valores baixos) e ao fato de o período de teste conter uma queda de curto prazo que nenhum modelo capturou totalmente.

O gráfico final (treino, valores reais e previsões dos 3 modelos) mostra que todos convergem para um patamar estável, enquanto o valor real segue em leve queda ao final da janela, uma limitação a considerar na aplicação prática.

---

## 6. Implantação (Deployment)

Como PoC (*proof of concept*), o projeto foi implantado com uma arquitetura simples e de baixo custo:

1. **Modelo treinado** (SARIMA) salvo com `joblib` (`gerar_modelo_previsao.py`)
2. **API** em FastAPI (`app.py`) que carrega o modelo e expõe o endpoint `GET /prever`, retornando a previsão dos próximos 14 dias em JSON
3. **Hospedagem** da API no [Render](https://render.com), gratuito, com deploy automático a partir do repositório GitHub
4. **Orquestração** no n8n (cloud): um workflow agendado faz uma requisição HTTP para o endpoint `/prever`, formata o resultado em um relatório HTML (com visão executiva, destaques e tabela de previsões diárias) e envia por e-mail via Gmail

O fluxo completo do n8n está em [`orquestracao/workflow_previsao_faturamento.json`](./workflow_previsao_faturamento.json).

### Como funciona o e-mail de relatório

O node **Code in JavaScript** do n8n recebe o JSON retornado pela API e monta um relatório HTML, calculando automaticamente:

- **Faturamento total e média diária** previstos para os 14 dias
- **Tendência** (alta, queda ou estabilidade), comparando a média da primeira metade do período com a segunda
- **Maior e menor previsão**, destacadas na tabela final (verde para o pico, laranja para o vale)
- **Recomendações**, geradas dinamicamente conforme os números, por exemplo, sugerindo reforçar campanhas nos dias de maior potencial, ou avaliar ações comerciais quando a tendência é de queda

Esse HTML é enviado por e-mail (node **Send a message**, via Gmail) para o destinatário configurado, com o relatório completo: visão executiva, destaques, recomendações e a tabela de previsões diárias com os intervalos de confiança.

![Exemplo de e-mail com a previsão de faturamento](./img/06_exemplo_email_previsao.gif)

### Próximos passos para produção

> A solução foi inicialmente prototipada com FastAPI + Render + n8n. Para produção corporativa, podemos migrar a arquitetura para o cloud provider homologado pela empresa, adicionando armazenamento centralizado, autenticação, monitoramento, versionamento do modelo e retreinamento.

Além disso, para evolução do modelo:


### Próximos passos

- Tratar o outlier da Black Friday (nov/2017) antes de re-treinar os modelos
- Aplicar o teste de Ljung-Box nos resíduos para checar autocorrelação remanescente
- Explorar modelos que capturem melhor tendências de curtíssimo prazo (suavização exponencial, XGBoost com *features* de lag)
- Usar validação cruzada (rolling window) em vez de um único split treino/teste, para resultados mais robustos
- Investigar se há uma "queda real" de sazonalidade de fim de mês/período que o modelo atual não capture, além do problema de dado incompleto
- Expor a previsão também em um dashboard (Looker Studio) para a área financeira acompanhar de forma visual

---

## Tecnologias utilizadas

`Python` · `pandas` · `numpy` · `statsmodels` · `pmdarima` · `scikit-learn` · `matplotlib` · `seaborn` · `FastAPI` · `Render` · `n8n`