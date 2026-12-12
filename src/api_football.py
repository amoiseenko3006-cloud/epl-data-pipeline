import json
import logging
from pathlib import Path
import time

import requests

from src.config import API_FOOTBALL_URL, API_FOOTBALL_KEY
from src.logging_config import setup_logging

logger = logging.getLogger(__name__)
RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "api_football"

def get_api_football(params, file_path):
    max_attempts = 3

    if file_path.exists():
        logger.info("Найденный файл уже существует: %s", file_path)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, OSError):
            logger.exception("Ошибка чтения json-файла : %s")
            raise

        logger.info("Данные успешно прочитаны из файла")
        return data
    
    headers = {
        "x-apisports-key": API_FOOTBALL_KEY
    }
    logger.info("Отправляем GET-запрос. Параметры: %s", params)
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.get(
            f"{API_FOOTBALL_URL}/fixtures",
            params=params,
            headers=headers,
            timeout = 30
            )
            time.sleep(7)
            response.raise_for_status()
            data = response.json()
            if data["errors"] or data["results"] == 0:
                logger.error(
                    "Данные не получены %s",
                    data["errors"]
                )
                if "requests" in data["errors"]:
                    logger.critical("Дневной лимит запросов исчерпан, останавливаю загрузку")
                    raise RuntimeError("Дневной лимит запросов исчерпан")
                return
            logger.info("GET-запрос выполнен успешно. HTTP-код: %s", response.status_code)
            break

        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            logger.exception("Ошибка соединения с API. Попытка %s из %s", attempt, max_attempts)

            if attempt == max_attempts:
                raise
            delay = 5 * attempt
            logger.info("Повторяем запрос через %s секунд", delay)
            time.sleep(delay)

        except requests.exceptions.HTTPError:
            status_code = response.status_code
            if status_code == 429 or 500 <= status_code < 600:
                logger.exception("Временная HTTP-ошибка. Код: %s. Попытка %s из %s", status_code, attempt, max_attempts)
                if attempt == max_attempts:
                    raise
                delay = 5 * attempt
                logger.info("Повторяем запрос через %s секунд", delay)
                time.sleep(delay)
            else:
                logger.exception("HTTP-ошибка, повтор запроса невозможен. Код %s", status_code)
                raise

        except requests.exceptions.JSONDecodeError:
            logger.exception("API вернул некорректный JSON")
            raise

        except requests.exceptions.RequestException:
            logger.exception("Непредвиденная ошибка при запросе к API")
            raise

    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except OSError:
        logger.exception("Ошибка сохранения JSON: %s", file_path)
        raise

    logger.info("JSON успешно сохранен: %s", file_path)

    return data

def get_season(season):
    logger.info("Начинаем загрузку сезона: %s", season)
    params = {
        "league": 39,
        "season": season
    }

    file_path = RAW_DIR / "seasons" / f"fixtures_{season}.json"
    data = get_api_football(params, file_path)

    if data is None:
        logger.warning("Данные сезона %s не получены", season)
        return None

    logger.info("Загрузка сезона %s завершена", season)
    return data

def get_match(fixture_ids, season):
    logger.info("Начинаем загрузку матчей сезона %s", season)
    logger.info("Количество матчей для загрузки: %s", len(fixture_ids))

    if not fixture_ids:
        logger.warning("Список ID матчей пуст")

    for fixture_id in fixture_ids:
        params = {
            "id": fixture_id
        }

        file_path = RAW_DIR / "matches" / f"match_{season}_{fixture_id}.json"
        if file_path.exists():
            continue
        logger.info("Загружаем матч с ID: %s", fixture_id)
        data = get_api_football(params, file_path)

        if data is None:
            logger.warning("Матч %s не получен", fixture_id)

    logger.info("Загрузка матчей сезона %s завершена", season)

def main():
    logger.info("Запуск API-запроса")
    seasons = [2022]
    try:
        for season in seasons:
            season_data = get_season(season)

            if season_data is None:
                continue

            fixture_ids = [
                    match["fixture"]["id"]
                    for match in season_data["response"]
                    ]

            logger.info("Получено ID матчей сезона %s: %s", season, len(fixture_ids))

            get_match(fixture_ids, season)

        logger.info("ETL-процесс успешно завершен")

    except Exception:
        logger.exception("Критическая ошибка API")

if __name__ == "__main__":
    setup_logging()
    main()