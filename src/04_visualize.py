# src/04_visualize.py
"""
Визуализация результатов анализа SAR-данных Белого моря
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import warnings

# Отключаем все предупреждения
warnings.filterwarnings('ignore')

# Настройка стиля графиков
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 12
sns.set_style("whitegrid")


def main():
    print("📊 Визуализация результатов анализа SAR-данных...")

    # Путь к агрегированным данным
    result_path = r"C:\Users\1\PycharmProjects\sar-white-sea\output\sar_daily_agg\result.parquet"

    if not os.path.exists(result_path):
        print(f"❌ Файл не найден: {result_path}")
        print("Сначала запустите 03_pandas_process.py")
        return

    # Загрузка данных
    df = pd.read_parquet(result_path)
    df['date'] = pd.to_datetime(df['date'])

    print(f"✅ Загружено {len(df)} дней наблюдений")
    print(f"Период: {df['date'].min().strftime('%Y-%m-%d')} — {df['date'].max().strftime('%Y-%m-%d')}")

    # Создание папки для графиков
    output_dir = r"C:\Users\1\PycharmProjects\sar-white-sea\output\visualizations"
    os.makedirs(output_dir, exist_ok=True)

    # === СОЗДАЁМ ОДИН ГРАФИК СО ВСЕМИ ПАНЕЛЯМИ ===
    fig = plt.figure(figsize=(20, 15))

    # Панель 1: VV по времени
    ax1 = plt.subplot(2, 3, 1)
    ax1.plot(df['date'], df['avg_vv_db'], 'o-', linewidth=2, markersize=6, color='blue')
    ax1.set_title('Среднее VV (dB) по времени', fontsize=14, pad=15)
    ax1.set_ylabel('VV (dB)')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=-18, color='red', linestyle='--', alpha=0.7, label='Порог льда')
    ax1.legend()
    plt.xticks(rotation=45)

    # Панель 2: Процент льда
    ax2 = plt.subplot(2, 3, 2)
    bars = ax2.bar(range(len(df)), df['ice_percentage'], color='lightblue', edgecolor='navy', alpha=0.8)
    ax2.set_title('Процент ледяных пикселей', fontsize=14, pad=15)
    ax2.set_ylabel('Процент (%)')
    ax2.set_xticks(range(len(df)))
    ax2.set_xticklabels([d.strftime('%m-%d') for d in df['date']], rotation=45)
    ax2.grid(True, alpha=0.3, axis='y')

    # Добавляем значения над столбцами (если их мало)
    if len(df) <= 10:
        for i, bar in enumerate(bars):
            height = bar.get_height()
            if height > 0:
                ax2.text(bar.get_x() + bar.get_width() / 2., height + 0.1,
                         f'{height:.1f}%', ha='center', va='bottom', fontsize=10)

    # Панель 3: Корреляция
    ax3 = plt.subplot(2, 3, 3)
    scatter = ax3.scatter(df['avg_vv_db'], df['ice_percentage'],
                          c=pd.to_datetime(df['date']).astype(int), cmap='viridis', s=80, alpha=0.8)
    ax3.set_title('Корреляция VV vs Лёд', fontsize=14, pad=15)
    ax3.set_xlabel('Среднее VV (dB)')
    ax3.set_ylabel('Процент льда (%)')
    ax3.grid(True, alpha=0.3)

    # Линия тренда
    if len(df) >= 2:
        z = np.polyfit(df['avg_vv_db'], df['ice_percentage'], 1)
        p = np.poly1d(z)
        ax3.plot(df['avg_vv_db'], p(df['avg_vv_db']), "r--", alpha=0.8, linewidth=2)

    # Панель 4: Диапазон VV
    ax4 = plt.subplot(2, 3, 4)
    ax4.plot(df['date'], df['min_vv'], 'r-', label='Минимум', alpha=0.7)
    ax4.plot(df['date'], df['max_vv'], 'b-', label='Максимум', alpha=0.7)
    ax4.set_title('Диапазон значений VV', fontsize=14, pad=15)
    ax4.set_ylabel('VV (dB)')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    # Панель 5: Количество пикселей
    ax5 = plt.subplot(2, 3, 5)
    ax5.plot(df['date'], df['total_pixels_count'], 'g-')
    ax5.set_title('Общее количество пикселей', fontsize=14, pad=15)
    ax5.set_ylabel('Количество')
    ax5.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    # Панель 6: Количество ледяных пикселей
    ax6 = plt.subplot(2, 3, 6)
    ax6.plot(df['date'], df['ice_pixels_count'], color='purple')
    ax6.set_title('Количество ледяных пикселей', fontsize=14, pad=15)
    ax6.set_ylabel('Количество')
    ax6.grid(True, alpha=0.3)
    plt.xticks(rotation=45)

    plt.suptitle('Анализ SAR-данных Белого моря', fontsize=18, y=0.95)
    plt.tight_layout()

    # Сохраняем и показываем
    plt.savefig(os.path.join(output_dir, 'all_visualizations.png'), dpi=200, bbox_inches='tight')
    plt.show()

    # === Вывод ключевых метрик ===
    print("\n" + "=" * 60)
    print("🔑 КЛЮЧЕВЫЕ МЕТРИКИ АНАЛИЗА")
    print("=" * 60)
    print(f"• Период анализа: {df['date'].min().strftime('%d.%m.%Y')} — {df['date'].max().strftime('%d.%m.%Y')}")
    print(f"• Среднее значение VV: {df['avg_vv_db'].mean():.2f} dB")
    print(f"• Минимальное значение VV: {df['min_vv'].min():.2f} dB")
    print(f"• Максимальное значение VV: {df['max_vv'].max():.2f} dB")
    print(f"• Средний процент льда: {df['ice_percentage'].mean():.1f}%")
    print(f"• Максимальный процент льда: {df['ice_percentage'].max():.1f}%")

    # Анализ: почему нет льда?
    if df['ice_percentage'].max() == 0:
        print("\nℹ️  Примечание: В ваших данных не обнаружено ледяных пикселей.")
        print("   Это может быть связано с:")
        print("   • Выбором летнего периода (лёд отсутствует)")
        print("   • Неправильным порогом (-18 dB)")
        print("   • Регионом без льда в выбранный период")

    print(f"\n📁 График сохранён в: {output_dir}")
    print("✅ Анализ завершён успешно!")


if __name__ == "__main__":
    main()