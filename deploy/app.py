import joblib
import pandas as pd
from fastapi import FastAPI

app = FastAPI(title="API de Previsão de Faturamento")

# Carrega o modelo UMA vez, quando a API sobe
modelo = joblib.load("modelo_treinado_sarima.pk")

N_DIAS_PREVISAO = 14


@app.get("/")
def raiz():
    return {"status": "API no ar. Use GET /prever para gerar a previsão."}


@app.get("/prever")
def prever():
    previsao = modelo.get_forecast(steps=N_DIAS_PREVISAO)
    valores_previstos = previsao.predicted_mean
    intervalo_confianca = previsao.conf_int()

    ultima_data_treino = modelo.data.dates[-1]
    datas_previsao = pd.date_range(
        start=ultima_data_treino + pd.Timedelta(days=1),
        periods=N_DIAS_PREVISAO,
        freq='D'
    )

    resultado = []
    for i, data in enumerate(datas_previsao):
        resultado.append({
            "data": data.strftime("%Y-%m-%d"),
            "faturamento_previsto": round(float(valores_previstos.iloc[i]), 2),
            "limite_inferior": round(float(intervalo_confianca.iloc[i, 0]), 2),
            "limite_superior": round(float(intervalo_confianca.iloc[i, 1]), 2)
        })

    return {"previsoes": resultado}
