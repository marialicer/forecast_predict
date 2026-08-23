def gerar_previsoes_modelo():

    print("Preparando ambiente...")

    import pandas as pd
    import joblib

    N_DIAS_PREVISAO = 14

    modelo = joblib.load("C:/Users/alice/OneDrive/Documentos/forecast_predict/deploy/modelo_treinado_sarima.pk")

    print("Gerando previsões...")

    previsao = modelo.get_forecast(steps=N_DIAS_PREVISAO)
    valores_previstos = previsao.predicted_mean
    intervalo_confianca = previsao.conf_int()

    ultima_data_treino = modelo.data.dates[-1]
    datas_previsao = pd.date_range(
        start=ultima_data_treino + pd.Timedelta(days=1),
        periods=N_DIAS_PREVISAO,
        freq='D'
    )

    df_previsoes = pd.DataFrame({
        'data': datas_previsao,
        'faturamento_previsto': valores_previstos.values,
        'limite_inferior': intervalo_confianca.iloc[:, 0].values,
        'limite_superior': intervalo_confianca.iloc[:, 1].values
    })

    df_previsoes.to_excel(
        "C:/Users/alice/OneDrive/Documentos/forecast_predict/predict/previsoes_faturamento.xlsx",
        index=False
    )
    print("Previsões geradas com sucesso!")


def main():
    gerar_previsoes_modelo()


if __name__ == "__main__":
    main()
