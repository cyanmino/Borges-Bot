import sys
from datetime import date

from dotenv import load_dotenv

load_dotenv()

from quotes import fetch_quote
from twitter_client import post_tweet

MAX_RETRIES = 3


def run() -> None:
    today = date.today()
    print(f"[BorgesBot] Ejecutando para {today.isoformat()}")

    quote_data = None
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"[BorgesBot] Obteniendo cita literaria (intento {attempt}/{MAX_RETRIES})...")
            quote_data = fetch_quote(today)
            break
        except ValueError as e:
            last_error = e
            print(f"[BorgesBot] Intento {attempt} fallido: {e}")

    if quote_data is None:
        print(f"[BorgesBot] Error: no se pudo generar un tweet válido tras {MAX_RETRIES} intentos.")
        sys.exit(1)

    tweet_text = quote_data["tweet_text"]
    print(f"[BorgesBot] Cita: {quote_data['author']} — {quote_data['work']}")
    print(f"[BorgesBot] Referencia temporal: {quote_data['day_reference']}")
    print(f"[BorgesBot] Tweet ({len(tweet_text)} caracteres):\n{tweet_text}\n")

    print("[BorgesBot] Publicando en Twitter/X...")
    tweet_id = post_tweet(tweet_text)
    print(f"[BorgesBot] Publicado. ID: {tweet_id}")
    print(f"[BorgesBot] URL: https://twitter.com/i/web/status/{tweet_id}")


if __name__ == "__main__":
    run()
