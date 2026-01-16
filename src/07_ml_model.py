# src/07_ml_model.py
import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np

# Загрузка данных
df = pd.read_parquet(r"C:\Users\1\PycharmProjects\sar-white-sea\output\sar_daily_agg\result_spark.parquet")
df['date'] = pd.to_datetime(df['date'])

# Сортировка по дате
df = df.sort_values('date').reset_index(drop=True)

# Создаём признак: порядковый номер дня (вместо лага)
df['day_index'] = np.arange(len(df))

print("🧠 Модель машинного обучения (Scikit-learn)")
print("=" * 50)
print(f"Доступно дней для обучения: {len(df)}")

if len(df) < 2:
    print("⚠️ Недостаточно данных для обучения модели (нужно минимум 2 дня)")
else:
    # Обучение модели: прогнозирование процента льда по дню
    X = df[['day_index']]
    y = df['ice_percentage']

    model = LinearRegression()
    model.fit(X, y)

    # Прогноз
    y_pred = model.predict(X)

    # Оценка (MAE)
    mae = np.mean(np.abs(y - y_pred))

    print(f"✅ MAE (средняя абсолютная ошибка): {mae:.2f} %")
    print(f"✅ Коэффициент (наклон): {model.coef_[0]:.2f}")
    print(f"✅ Свободный член: {model.intercept_:.2f}")

    # Вывод прогнозов
    print("\n🔍 Факт vs Прогноз:")
    for i in range(len(df)):
        print(f"  День {i + 1}: факт = {y.iloc[i]:.1f}%, прогноз = {y_pred[i]:.1f}%")