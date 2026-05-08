#!/usr/bin/env python3
"""
stitch_map.py — склейка 6 секций фабрики в единую изометрическую карту.
Сетка: 3 колонки × 2 ряда = 3072×2048

Использование:
  python3 stitch_map.py --input ./sections --output factory_map.png --overlap 150

Ожидает файлы:
  01_reception.png  02_warehouse_left.png  03_warehouse_center.png
  04_assembly.png   05_production.png      06_shipping.png

Секции должны иметь перекрытие (overlap) в пикселях на стыках.
"""

from PIL import Image
import argparse
import os

def stitch_sections(input_dir, output_path, overlap=150):
    """
    Склеивает 6 изображений в сетку 3×2.
    overlap — сколько пикселей перекрытия вырезать с краёв при склейке.
    """
    files = [
        "01_reception.png",
        "02_warehouse_left.png",
        "03_warehouse_center.png",
        "04_assembly.png",
        "05_production.png",
        "06_shipping.png",
    ]
    
    paths = [os.path.join(input_dir, f) for f in files]
    images = []
    for p in paths:
        if not os.path.exists(p):
            print(f"⚠️  Не найден: {p} — пропускаю")
            continue
        images.append(Image.open(p).convert("RGBA"))
    
    if len(images) != 6:
        print(f"❌ Найдено только {len(images)} из 6 секций. Проверь папку {input_dir}")
        return
    
    # Проверяем размеры
    W, H = images[0].size
    print(f"📐 Размер одной секции: {W}×{H}")
    print(f"🔗 Перекрытие: {overlap}px")
    
    # Сетка 3×2
    cols, rows = 3, 2
    total_w = cols * W - (cols - 1) * overlap
    total_h = rows * H - (rows - 1) * overlap
    
    canvas = Image.new("RGBA", (total_w, total_h), (15, 15, 15, 255))
    
    idx = 0
    for row in range(rows):
        for col in range(cols):
            if idx >= len(images):
                break
            img = images[idx]
            x = col * (W - overlap)
            y = row * (H - overlap)
            
            # Для нижнего ряда может быть другой порядок? Нет, left-to-right
            canvas.paste(img, (x, y), img)
            print(f"  [{idx+1}] {files[idx]} → ({x}, {y})")
            idx += 1
    
    canvas.save(output_path)
    print(f"\n✅ Сохранено: {output_path}")
    print(f"📐 Итоговый размер: {canvas.size[0]}×{canvas.size[1]} px")
    
    # Показываем примерный вес
    size_mb = os.path.getsize(output_path) / (1024*1024)
    print(f"💾 Вес файла: {size_mb:.1f} MB")
    
    return canvas


def create_simple_grid_preview(input_dir, output_path):
    """
    Альтернатива: просто склеить 6 картинок без перекрытия,
    с рамками и подписями — для превью/проверки композиции.
    """
    files = [
        "01_reception.png", "02_warehouse_left.png", "03_warehouse_center.png",
        "04_assembly.png", "05_production.png", "06_shipping.png",
    ]
    labels = [
        "1. Приёмная", "2. Склад (лево)", "3. Склад (центр)",
        "4. Сборка", "5. Производство", "6. Отгрузка",
    ]
    
    images = []
    for f in files:
        p = os.path.join(input_dir, f)
        if os.path.exists(p):
            images.append(Image.open(p).convert("RGBA"))
        else:
            # Placeholder
            images.append(Image.new("RGBA", (512, 512), (40, 40, 40, 255)))
    
    W, H = images[0].size
    PAD = 8
    cols, rows = 3, 2
    total_w = cols * W + (cols + 1) * PAD
    total_h = rows * H + (rows + 1) * PAD + rows * 30  # +30 на подписи
    
    from PIL import ImageDraw, ImageFont
    canvas = Image.new("RGBA", (total_w, total_h), (20, 20, 20, 255))
    draw = ImageDraw.Draw(canvas)
    
    # Шрифт
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except:
        font = ImageFont.load_default()
    
    idx = 0
    for row in range(rows):
        for col in range(cols):
            img = images[idx]
            x = PAD + col * (W + PAD)
            y = PAD + row * (H + PAD + 30)
            canvas.paste(img, (x, y), img)
            
            # Подпись
            draw.text((x, y + H + 4), labels[idx], fill=(255, 255, 255), font=font)
            idx += 1
    
    canvas.save(output_path)
    print(f"📋 Превью-сетка сохранена: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Склейка фабричной карты")
    parser.add_argument("--input", "-i", default="./sections", help="Папка с PNG-секциями")
    parser.add_argument("--output", "-o", default="./factory_map.png", help="Куда сохранить итог")
    parser.add_argument("--overlap", type=int, default=150, help="Перекрытие в пикселях (default 150)")
    parser.add_argument("--preview", action="store_true", help="Создать превью-сетку")
    args = parser.parse_args()
    
    if args.preview:
        create_simple_grid_preview(args.input, "./factory_preview.png")
    else:
        stitch_sections(args.input, args.output, args.overlap)
