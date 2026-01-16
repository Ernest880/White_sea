# src/02_tiff_to_parquet.py
import os
import rasterio
import numpy as np
import pandas as pd
from datetime import datetime
import re


def extract_date_from_filename(filename):
    """
    Извлекает дату из имени файла Sentinel-1.
    """
    match = re.search(r'(\d{8})T\d{6}', filename)
    if match:
        date_str = match.group(1)
        return datetime.strptime(date_str, "%Y%m%d")
    else:
        match = re.search(r'(\d{8})', filename)
        if match:
            date_str = match.group(1)
            return datetime.strptime(date_str, "%Y%m%d")
        else:
            raise ValueError(f"Не удалось найти дату в имени файла: {filename}")


def main():
    raw_dir = r"C:\Users\1\PycharmProjects\sar-white-sea\data\raw_tiff"
    parquet_dir = r"C:\Users\1\PycharmProjects\sar-white-sea\data\parquet"

    os.makedirs(parquet_dir, exist_ok=True)

    tif_files = [f for f in os.listdir(raw_dir) if f.endswith('.tif')] if os.path.exists(raw_dir) else []

    if not tif_files:
        print("❌ Папка raw_tiff пуста или не существует!")
        return

    print(f"Найдено {len(tif_files)} GeoTIFF файлов. Начинаю конвертацию...")

    for tif_file in tif_files:
        tif_path = os.path.join(raw_dir, tif_file)
        try:
            with rasterio.open(tif_path) as src:
                # === ВЫВОД ГЕОПРИВЯЗКИ ===
                print(f"\n📍 Геопривязка файла: {tif_file}")
                print(f"  CRS (проекция): {src.crs}")
                print(f"  Transform (аффинное преобразование):")
                print(f"    {src.transform}")
                print(f"  Размер: {src.width} x {src.height} пикселей")
                print(f"  Растровые координаты (левый верхний угол): ({src.bounds.left:.4f}, {src.bounds.top:.4f})")
                print(f"  Растровые координаты (правый нижний угол): ({src.bounds.right:.4f}, {src.bounds.bottom:.4f})")

                vv = src.read(1)
                transform = src.transform
                height, width = vv.shape

                nodata = src.nodata
                if nodata is None:
                    nodata = -9999

                if np.all(vv == nodata):
                    print(f"⚠️  Пропускаю пустой файл: {tif_file}")
                    continue

                rows, cols = np.meshgrid(np.arange(height), np.arange(width), indexing='ij')
                xs, ys = rasterio.transform.xy(transform, rows, cols)

                flat_vv = vv.ravel()
                flat_lon = np.array(xs).ravel()
                flat_lat = np.array(ys).ravel()

                mask = flat_vv != nodata
                flat_vv = flat_vv[mask]
                flat_lon = flat_lon[mask]
                flat_lat = flat_lat[mask]

                timestamp = extract_date_from_filename(tif_file)

                df = pd.DataFrame({
                    "scene_id": [tif_file] * len(flat_vv),
                    "timestamp": pd.to_datetime([timestamp] * len(flat_vv)).astype('datetime64[ms]'),
                    "lon": flat_lon,
                    "lat": flat_lat,
                    "vv_linear": flat_vv
                })

                # === ДОБАВЛЕНО: расчёт vv_db и is_ice ===
                # Защита от некорректных значений
                df['vv_linear_clean'] = df['vv_linear'].where(df['vv_linear'] > 0, 1e-10)
                df['vv_db'] = 10 * np.log10(df['vv_linear_clean'])
                df['is_ice'] = (df['vv_db'] < -18).astype(int)

                # Сохраняем Parquet
                parquet_path = os.path.join(parquet_dir, tif_file.replace('.tif', '.parquet'))
                df.to_parquet(parquet_path, index=False)
                print(f"✅ Конвертирован: {tif_file} → {len(flat_vv)} пикселей")

                # === Геопривязка в GeoPackage ===
                try:
                    import geopandas as gpd
                    from shapely.geometry import Point

                    geometry = [Point(lon, lat) for lon, lat in zip(df['lon'], df['lat'])]
                    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs=src.crs or "EPSG:4326")

                    gpkg_path = os.path.join(parquet_dir, tif_file.replace('.tif', '.gpkg'))
                    gdf.to_file(gpkg_path, driver='GPKG')
                    print(f"🗺️  GeoPackage сохранён: {gpkg_path}")

                except ImportError:
                    print("ℹ️ GeoPandas не установлен. GeoPackage не создан.")

        except Exception as e:
            print(f"❌ Ошибка при обработке {tif_file}: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n✅ Конвертация завершена!")


if __name__ == "__main__":
    main()