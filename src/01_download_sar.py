# src/01_download_sar.py
import ee
import os
import requests
from datetime import datetime

# Используем ваш зарегистрированный проект
GCP_PROJECT = "eminent-cache-484210-t5"


def main():
    ee.Initialize(project=GCP_PROJECT)

    # 🔹 Уменьшенный регион: Кандалакшский залив (интересная зона с льдом)
    white_sea = ee.Geometry.Rectangle([32.5, 66.0, 35.5, 67.5])

    # Запрос Sentinel-1
    s1 = (ee.ImageCollection('COPERNICUS/S1_GRD')
          .filterBounds(white_sea)
          .filterDate('2023-02-01', '2023-03-01')  # зимний период — есть лёд!
          .filter(ee.Filter.eq('instrumentMode', 'IW'))
          .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV'))
          .select('VV'))

    scene_list = s1.toList(10).getInfo()
    print(f"Найдено {len(scene_list)} сцен")

    raw_dir = "../data/raw_tiff"
    os.makedirs(raw_dir, exist_ok=True)

    for item in scene_list[:3]:  # скачиваем только 3 сцены
        image = ee.Image(item['id'])
        scene_id = item['id'].replace('/', '_')
        print(f"Скачиваю: {scene_id}")

        # 🔹 Увеличиваем scale до 250 метров → уменьшаем размер файла
        url = image.getDownloadURL({
            'name': scene_id,
            'region': white_sea,
            'scale': 250,  # ← ключевое изменение!
            'format': 'GEO_TIFF'
        })

        r = requests.get(url, stream=True)
        tif_path = os.path.join(raw_dir, f"{scene_id}.tif")
        with open(tif_path, 'wb') as f:
            f.write(r.content)

    print("✅ Скачивание завершено!")


if __name__ == "__main__":
    main()