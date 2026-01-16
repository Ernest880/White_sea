# src/05_scalability_test.py
import time
import pandas as pd
import numpy as np

def create_synthetic_data(n_rows):
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    df = pd.DataFrame({
        'timestamp': np.random.choice(dates, n_rows),
        'vv_linear': np.random.uniform(1e-6, 1e-2, n_rows),
        'scene_id': ['synthetic'] * n_rows
    })
    return df

def run_pandas_aggregation(n_rows):
    df = create_synthetic_data(n_rows)
    start = time.time()
    result = df.groupby(pd.to_datetime(df['timestamp']).dt.date).agg({'vv_linear': 'mean'}).reset_index()
    end = time.time()
    return end - start

def main():
    print("⏱️ Эксперимент по масштабируемости (Pandas)")
    print("-" * 50)
    
    sizes = [10_000, 100_000, 1_000_000]
    results = []
    
    for size in sizes:
        print(f"Тестирую {size:,} строк...")
        t = run_pandas_aggregation(size)
        results.append((size, t))
        print(f"✅ Время: {t:.2f} сек\n")
    
    # Вывод зависимости
    print("📊 Результаты:")
    for i, (size, t) in enumerate(results):
        if i == 0:
            print(f"{size:>10,} → {t:>6.2f} сек")
        else:
            prev_size, prev_t = results[i-1]
            scale = size / prev_size
            time_scale = t / prev_t
            print(f"{size:>10,} → {t:>6.2f} сек (данные ×{scale:.0f}, время ×{time_scale:.1f})")

if __name__ == "__main__":
    main()