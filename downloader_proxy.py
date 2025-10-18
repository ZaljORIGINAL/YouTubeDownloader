#!/usr/bin/env python3

import os
import sys
import subprocess
import random
import time
import csv
from datetime import datetime

# =============================================================================
# НАСТРОЙКИ - ИЗМЕНИТЕ ЭТИ ПЕРЕМЕННЫЕ ПОД СВОИ НУЖДЫ
# =============================================================================

# Адрес proxy (формат: IP:PORT)
PROXY = "127.0.0.1:1080"

# Путь до CSV файла со списком видео
CSV_FILE = "/home/zalj-original/Downloads/YouTubeDownloader/video_list.csv"

# Директория для сохранения видео
DOWNLOAD_DIR = "/home/zalj-original/Downloads/YouTubeDownloader/Павел_Сорокин"

# Файл для логов
LOG_FILE = "download_log.txt"

# Задержка между загрузками (в секундах)
DELAY_BETWEEN_DOWNLOADS = 30

# Максимальное количество попыток для одного видео
MAX_RETRIES = 3

# Список User-Agent'ов
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15"
]

# =============================================================================
# ФУНКЦИИ
# =============================================================================

def check_proxy():
    """Проверка работоспособности proxy"""
    print("Проверка proxy...")
    try:
        result = subprocess.run([
            'curl', '--proxy', f'http://{PROXY}', 
            '--connect-timeout', '10', '-s', 
            'https://www.youtube.com'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✓ HTTP proxy работает")
            return "http"
        else:
            print("✗ HTTP proxy не работает")
            return None
    except Exception as e:
        print(f"✗ Ошибка проверки proxy: {e}")
        return None

def create_safe_filename(title):
    """Создание безопасного имени файла"""
    # Заменяем пробелы на _, удаляем опасные символы
    safe_title = title.replace(' ', '_')
    for char in '\\/*?:"<>|':
        safe_title = safe_title.replace(char, '')
    # Убираем множественные подчеркивания
    while '__' in safe_title:
        safe_title = safe_title.replace('__', '_')
    return safe_title

def download_video(url, safe_title, log_file):
    """Скачивание видео с повторными попытками"""
    for attempt in range(1, MAX_RETRIES + 1):
        print(f"Попытка {attempt} из {MAX_RETRIES}...")
        
        # Случайный выбор User-Agent
        selected_ua = random.choice(USER_AGENTS)
        
        # Формируем команду
        cmd = [
            'yt-dlp',
            '--proxy', f'http://{PROXY}',
            '--retries', '3',
            '--fragment-retries', '3', 
            '--socket-timeout', '30',
            '--ignore-errors',
            '--no-warnings',
            '--user-agent', selected_ua
        ]
        
        # Чередуем качество
        if attempt % 2 == 0:
            cmd.extend(['-f', 'best[height<=720]'])
        else:
            cmd.extend(['-f', 'best[height<=1080]'])
            
        cmd.extend(['-o', f'{safe_title}.%(ext)s', url])
        
        # Логируем команду
        cmd_str = ' '.join(cmd)
        log_message(f"Команда: {cmd_str}", log_file)
        log_message(f"Используется User-Agent: {selected_ua}", log_file)
        print(f"Выполняю команду...")
        
        # Выполняем команду
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                log_message("✓ Команда выполнена успешно", log_file)
                return True
            else:
                log_message(f"✗ Ошибка выполнения команды (код: {result.returncode})", log_file)
                if result.stderr:
                    log_message(f"Ошибка: {result.stderr}", log_file)
        except Exception as e:
            log_message(f"✗ Исключение при выполнении команды: {e}", log_file)
        
        # Задержка перед повторной попыткой
        if attempt < MAX_RETRIES:
            wait_time = attempt * 30
            print(f"Жду {wait_time} секунд перед повторной попыткой...")
            time.sleep(wait_time)
    
    return False

def log_message(message, log_file):
    """Запись сообщения в лог и вывод на экран"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_message = f"[{timestamp}] {message}"
    print(full_message)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(full_message + '\n')

def main():
    """Основная функция"""
    print("=== YouTube Downloader (Python) ===")
    print(f"Proxy: {PROXY}")
    print(f"CSV файл: {CSV_FILE}")
    print(f"Директория сохранения: {DOWNLOAD_DIR}")
    print()
    
    # Проверяем обновления yt-dlp
    print("Проверяю обновления yt-dlp...")
    try:
        subprocess.run(['yt-dlp', '-U'], capture_output=True)
    except Exception as e:
        print(f"Ошибка при проверке обновлений: {e}")
    
    # Проверяем proxy
    proxy_type = check_proxy()
    if not proxy_type:
        print("ВНИМАНИЕ: Proxy может быть заблокирован. Продолжаем с осторожностью...")
        proxy_type = "http"
    
    # Проверяем CSV файл
    if not os.path.isfile(CSV_FILE):
        print(f"Файл {CSV_FILE} не найден!")
        sys.exit(1)
    
    # Создаем директорию
    if not os.path.exists(DOWNLOAD_DIR):
        print(f"Создаю директорию: {DOWNLOAD_DIR}")
        os.makedirs(DOWNLOAD_DIR)
    
    os.chdir(DOWNLOAD_DIR)
    print(f"✓ Директория готова: {DOWNLOAD_DIR}")
    
    # Открываем лог-файл
    log_path = os.path.join(DOWNLOAD_DIR, LOG_FILE)
    log_message("Начало скачивания", log_path)
    print()
    
    # Счетчики
    total = 0
    success = 0
    failed = 0
    
    # Читаем CSV файл
    with open(CSV_FILE, 'r', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        videos = list(reader)
        
        for row in videos:
            if len(row) < 2:
                continue
                
            url = row[0].strip()
            title = row[1].strip()
            
            # Пропускаем заголовки и пустые строки
            if not url or not title or url.lower() == 'url':
                continue
                
            total += 1
            safe_title = create_safe_filename(title)
            
            print("---")
            print(f"Видео {total}: {title}")
            print(f"URL: {url}")
            print(f"Имя файла: {safe_title}")
            
            # Логируем информацию о видео
            log_message(f"---", log_path)
            log_message(f"Видео {total}: {title}", log_path)
            log_message(f"URL: {url}", log_path)
            log_message(f"Имя файла: {safe_title}", log_path)
            log_message(f"Время начала: {datetime.now()}", log_path)
            
            # Скачиваем видео
            if download_video(url, safe_title, log_path):
                print("✓ Успешно скачано")
                log_message(f"✓ Успешно скачано: {title}", log_path)
                success += 1
            else:
                print(f"✗ Ошибка скачивания после {MAX_RETRIES} попыток")
                log_message(f"✗ Ошибка скачивания: {title}", log_path)
                failed += 1
                # Сохраняем неудачные попытки
                with open('failed_downloads.csv', 'a', encoding='utf-8') as f:
                    f.write(f'"{url}","{title}"\n')
            
            log_message(f"Время окончания: {datetime.now()}", log_path)
            
            # Задержка между загрузками
            if total < len(videos):
                print(f"Жду {DELAY_BETWEEN_DOWNLOADS} секунд перед следующей загрузкой...")
                time.sleep(DELAY_BETWEEN_DOWNLOADS)
    
    # Итоги
    print()
    print("=== РЕЗУЛЬТАТЫ ===")
    print(f"Обработано видео: {total}")
    print(f"Успешно скачано: {success}")
    print(f"Не удалось скачать: {failed}")
    print(f"Файлы сохранены в: {DOWNLOAD_DIR}")
    print(f"Детальный лог сохранен в: {log_path}")

if __name__ == "__main__":
    main()