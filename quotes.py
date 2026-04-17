import json
import re
from datetime import date

import anthropic

WEEKDAYS_ES = {
    0: "lunes",
    1: "martes",
    2: "miércoles",
    3: "jueves",
    4: "viernes",
    5: "sábado",
    6: "domingo",
}

MONTHS_ES = {
    1: "enero",
    2: "febrero",
    3: "marzo",
    4: "abril",
    5: "mayo",
    6: "junio",
    7: "julio",
    8: "agosto",
    9: "septiembre",
    10: "octubre",
    11: "noviembre",
    12: "diciembre",
}

SYSTEM_PROMPT = """Eres el asistente literario del bot @BorgesBot, una cuenta de Twitter dedicada a \
publicar citas literarias iberoamericanas que referencian el tiempo, los días, las fechas o el calendario.

Tu tarea es encontrar una cita literaria REAL y VERIFICABLE que sea relevante para el día de hoy.

La cita debe cumplir estas condiciones:
1. Provenir de un autor iberoamericano (de España o Latinoamérica). Ejemplos válidos: \
Jorge Luis Borges, Pablo Neruda, Gabriel García Márquez, Juan Rulfo, Octavio Paz, Julio Cortázar, \
Mario Vargas Llosa, Mario Benedetti, Federico García Lorca, Antonio Machado, Francisco de Quevedo, \
Sor Juana Inés de la Cruz, Miguel de Cervantes, Rubén Darío, César Vallejo, Gabriela Mistral, \
Rosario Castellanos, Elena Poniatowska, Isabel Allende, Carlos Fuentes, Alejo Carpentier, \
José Lezama Lima, Juan Carlos Onetti, Clarice Lispector, Juana de Ibarbourou, Alfonsina Storni. \
NO incluyas autores de otras tradiciones (anglosajona, francesa, alemana, etc.).
2. Mencionar o aludir a: el día de la semana, el número del día, el mes, una estación del año, \
el alba, el ocaso, la madrugada, o cualquier elemento temporal o calendárico.
3. Ser TEXTUAL y VERIFICABLE — nunca inventes ni parafrasees. Si no estás seguro de la fuente exacta, \
elige otra cita de la que sí tengas certeza.

Responde ÚNICAMENTE con un objeto JSON con esta estructura exacta (sin markdown, sin texto adicional):
{
  "quote": "texto exacto de la cita en español",
  "author": "Nombre del Autor",
  "work": "Título de la Obra",
  "year": "año de publicación",
  "day_reference": "qué elemento temporal menciona la cita (ej: 'viernes', 'octubre', 'el alba')",
  "tweet_text": "texto completo del tweet listo para publicar, en español, máximo 260 caracteres"
}

El campo tweet_text debe seguir EXACTAMENTE este formato:
«[cita]»
— [Autor], [Obra] ([año])

[Weekday], [DD] de [mes] de [YYYY]
#[Hashtag1] #[Hashtag2] #[Hashtag3]

Reglas para tweet_text:
- Usa comillas angulares « » para la cita.
- Si la cita supera ~120 caracteres, trunca con [...] en el punto más expresivo.
- Los hashtags deben ser relevantes: uno para el autor (ej: #Borges), uno para #Literatura, \
uno temático (ej: #Lunes, #Otoño, #Primavera, #Amor, etc.).
- El tweet completo debe tener MENOS de 260 caracteres. Cuenta bien los caracteres.
- No incluyas saltos de línea adicionales ni espacios innecesarios."""


def _build_user_prompt(today: date) -> str:
    weekday = WEEKDAYS_ES[today.weekday()]
    month = MONTHS_ES[today.month]
    return (
        f"Hoy es {weekday}, {today.day} de {month} de {today.year}.\n\n"
        f"Busca una cita literaria iberoamericana real que haga referencia a \"{weekday}\", "
        f"al número \"{today.day}\", al mes \"{month}\", o a cualquier elemento temporal "
        f"relacionado con este día.\n\n"
        f"Si no encuentras una cita que mencione exactamente este día de la semana o este número, "
        f"busca una que mencione el mes {month} o una estación del año que corresponda a este momento.\n\n"
        f"Genera el tweet_text completo usando el formato indicado con la fecha: "
        f"{weekday.capitalize()}, {today.day} de {month} de {today.year}. "
        f"Asegúrate de que tenga menos de 260 caracteres."
    )


def _extract_json(text: str) -> dict:
    text = text.strip()
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON found in Claude response:\n{text}")
    return json.loads(match.group())


def fetch_quote(today: date | None = None) -> dict:
    """Returns a dict with quote data and a ready-to-post tweet_text."""
    if today is None:
        today = date.today()

    client = anthropic.Anthropic()

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {"role": "user", "content": _build_user_prompt(today)}
        ],
    )

    data = _extract_json(response.content[0].text)

    tweet_text = data.get("tweet_text", "")
    if len(tweet_text) > 280:
        raise ValueError(
            f"Tweet demasiado largo ({len(tweet_text)} chars). "
            f"Texto generado:\n{tweet_text}"
        )

    return data
