# storage.py
# Простая система сохранения и загрузки очков в CSV.
# Файл scores.csv создаётся в папке src (рядом с кодом).
# Формат CSV: name,score — можно открыть в Excel/Google Sheets.

import csv
import os
from config import DATA_FILE

def save_score(score, player_name="Player"):
    """
    Добавляет новую запись в CSV.
    Если файл не существует — создаём и записываем заголовок.
    player_name можно менять, если захочешь добавить ввод имени.
    """
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    exists = os.path.exists(DATA_FILE)
    with open(DATA_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            # Если файл новый, пишем заголовок для удобства.
            writer.writerow(["name", "score"])
        writer.writerow([player_name, score])

def load_scores():
    """
    Загружает все записи из CSV и возвращает список (name, score).
    Делает простую защиту от битых строк — пропускает некорректные записи.
    """
    if not os.path.exists(DATA_FILE):
        return []
    out = []
    with open(DATA_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                name = row.get("name", "Unknown")
                score = int(row.get("score", 0))
                out.append((name, score))
            except Exception:
                # Если строка не распарсилась — пропускаем её.
                continue
    return out

def get_best_score():
    """
    Возвращает лучший результат в виде (name, score) или None,
    если записей нет.
    """
    scores = load_scores()
    if not scores:
        return None
    return max(scores, key=lambda x: x[1])