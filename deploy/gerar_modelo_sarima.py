def criacao_treinamento_modelo():

    import pandas as pd
    import joblib
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    print("Pacotes carregados...")

    orders_df = pd.read_csv("C:/Users/alice/OneDrive/Documentos/forecast_predict/data/olist_orders_dataset.csv")
    items_df = pd.read_csv("C:/Users/alice/OneDrive/Documentos/forecast_predict/data/olist_order_items_dataset.csv")
    print("Dados carregados...")

    # Merge e filtro de status
    df_original = orders_df.merge(items_df, on="order_id")
    df_original = df_original[~df_original['order_status'].isin(['canceled', 'unavailable'])]

    # Data de compra
    df_original['order_purchase_timestamp'] = pd.to_datetime(df_original['order_purchase_timestamp'])
    df_original['purchase_date'] = df_original['order_purchase_timestamp'].dt.date

    # Agrupar por dia
    vendas_por_dia = df_original.groupby('purchase_date')['price'].sum().reset_index()
    vendas_por_dia['purchase_date'] = pd.to_datetime(vendas_por_dia['purchase_date'])

    # Recorte da série: início (baixo volume) e fim (dados incompletos)
    vendas_por_dia = vendas_por_dia[
        (vendas_por_dia['purchase_date'] >= '2017-01-01') &
        (vendas_por_dia['purchase_date'] <= '2018-08-22')
    ]

    vendas_por_dia = vendas_por_dia.set_index('purchase_date')
    vendas_por_dia = vendas_por_dia.asfreq('D')
    vendas_por_dia = vendas_por_dia.fillna(0)

    print("Série preparada. Treinando modelo SARIMA...")

    modelo_sarima = SARIMAX(
        vendas_por_dia['price'],
        order=(1, 1, 1),
        seasonal_order=(1, 1, 1, 7),
        enforce_stationarity=False,
        enforce_invertibility=False
    )

    resultado_sarima = modelo_sarima.fit(disp=False)

    joblib.dump(resultado_sarima,'C:/Users/alice/OneDrive/Documentos/forecast_predict/modelo_treinado_sarima.pk')
    print("Modelo Criado e Salvo com Sucesso")


def main():
    criacao_treinamento_modelo()


if __name__ == "__main__":
    main()
