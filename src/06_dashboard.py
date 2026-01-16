# src/06_dashboard.py
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Загрузка данных
df = pd.read_parquet(r"C:\Users\1\PycharmProjects\sar-white-sea\output\sar_daily_agg\result_spark.parquet")
df['date'] = pd.to_datetime(df['date'])

# Создание дашборда
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=('Среднее VV (dB)', 'Процент льда', 'Корреляция VV vs Лёд', 'Количество пикселей'),
    specs=[[{"secondary_y": False}, {"secondary_y": False}],
           [{"secondary_y": False}, {"secondary_y": False}]]
)

# График 1: VV по времени
fig.add_trace(go.Scatter(x=df['date'], y=df['avg_vv_db'], mode='lines+markers', name='VV (dB)'), row=1, col=1)

# График 2: Процент льда
fig.add_trace(go.Bar(x=df['date'], y=df['ice_percentage'], name='% льда'), row=1, col=2)

# График 3: Корреляция
fig.add_trace(go.Scatter(x=df['avg_vv_db'], y=df['ice_percentage'], mode='markers', name='Корреляция'), row=2, col=1)

# График 4: Количество пикселей
fig.add_trace(go.Scatter(x=df['date'], y=df['total_pixels_count'], mode='lines', name='Пиксели'), row=2, col=2)

# Настройка макета
fig.update_layout(title="📊 Анализ SAR-данных Белого моря", height=800, showlegend=False)
fig.write_html(r"C:\Users\1\PycharmProjects\sar-white-sea\output\dashboard.html")

print("✅ Дашборд сохранён: output/dashboard.html")
import webbrowser
webbrowser.open(r"file:///C:/Users/1/PycharmProjects/sar-white-sea/output/dashboard.html")