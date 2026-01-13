# ai_utils.py
import openai
from config import OPENAI_API_KEY
from database import get_all_tags
from typing import List

client = openai.OpenAI(api_key=OPENAI_API_KEY)

USER_COUNTRY_MAP = {
    "benniweber": "Frankreich",
    "tsukilein_uwu": "Deutschland",
    "zac8490": "Schweden-Norwegen",
    "ceaser96": "Japan",
    "falkeluca": "Italien",
    "nazqul": "Griechenland",
    "tanja_hatsuse": "Japan",
    "storm0748": "Portugal",
    "gladiusrom": "Osmanisches Reich",
    "notavailable1": "Österreich-Ungarn",
    "mehmet9098": "Rumänien",
    "helonuspatronus": "Österreich-Ungarn",
    "cubeman_chai": "Spanien",
    "depressedakagi": "Mexiko",
    "kalacos": "Russland",
    "koron2526": "Niederlande",
    "hrh.stephanie.mosley": "Vereinigtes Königreich",
    "zreeekz": "Korea",
    "katzen_panzer": "Vereinigte Staaten",
    "phillipppms": "Frankreich",
    "pxlsmaragd": "Vereinigtes Königreich",
    "pl_fritz": "Russland",
    "leonardovonbrannt": "Deutschland",
    # ...
}

# countries.py
ALLOWED_COUNTRIES = [
    "Vereinigtes Königreich"
    "Deutschland",
    "Frankreich",
    "Russland",
    "Österreich-Ungarn",
    "Italien",
    "Vereinigte Staaten",
    "Osmanisches Reich",
    "Japan",
    "Schweden-Norwegen",
    "Spanien",
    "Niederlande",
    "Belgien",
    "Dänemark",
    "Portugal",
    "Serbien",
    "Rumänien",
    "Bulgarien",
    "Griechenland",
    "Montenegro",
    "Schweiz",
    "China",
    "Mexiko",
    "Brasilien",
    "Argentinien",
    "Bolivien",
    "Chile",
    "Uruguay",
    "Paraguay",
    "Peru",
    "Ecuador",
    "Kolumbien",
    "Venezuela",
    "Marokko",
    "Persien",
    "Afghanistan",
    "Siam",
    "Korea",
    "OOC",
    "Allgemein"
    # ... beliebig erweiterbar
]


async def defineCountry(message):
    """Bestimmt das Land für eine Nachricht (Spieler-Mapping + AI)."""
    author = str(message.author)
    content = message.content

    if author in USER_COUNTRY_MAP:
        mapped_country = USER_COUNTRY_MAP[author]
    else:
        mapped_country = None

    ai_country = None
    try:
        country_list_str = ", ".join(ALLOWED_COUNTRIES)

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Du bist ein Assistent für ein historisches Rollenspiel (Jahr 1875-1900)."
                        "Ordne Nachrichten immer einem Land zu. "
                        "Die Nachricht kann auch OOC geschrieben worden sein, in diesem Fall ist sie meistens durch Klammern gekennzeichnet."
                        "Die Nachricht kann auch allgemein, also von keinem spezifischen Land geschrieben worden sein. In diesem Fall gib Allgemein zurück."
                        "Wähle ausschließlich aus der folgenden Liste und gib exakt den Ländernamen zurück:\n"
                        f"{country_list_str}"
                    ),
                },
                {
                    "role": "user",
                    "content": f"Nachricht: {content}\n\nWelches Land könnte diese Nachricht geschrieben haben?\n\nGrundsätzlich spielt der Spieler der diese Nachricht geschrieben hat folgendes Land: {mapped_country}."
                }
            ],
            max_tokens=20,
        )
        ai_country = response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Fehler bei AI-Abfrage: {e}")

    return {
        ai_country
    }

# ai_utils.py (Erweiterung)
async def defineTags(message, country: str):
    """Bestimmt Tags für eine Nachricht basierend auf Inhalt + Absenderland + existierende Tags."""
    content = message.content

    existing_tags = get_all_tags()
    existing_tags_str = ", ".join(existing_tags) if existing_tags else "Keine"

    tags = []
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Du bist ein Assistent in einem historischen Rollenspiel (Jahr 1875). "
                        "Bestimme für jede Nachricht passende Schlagwörter (Tags). "
                        "Nutze bevorzugt vorhandene Tags, erfinde nur neue wenn unbedingt nötig. "
                        "Begrenze dich auf wirklich relevante Tags, welche größere Zusammenhänge darstellen. Begrenze dich grundsätzlich für kurze Nachrichten auf 3 Tags. Für längere Nachrichten auf 5 Tags."
                        "Antworte ausschließlich mit einer durch Kommata getrennten Liste von Schlagwörtern.\n\n"
                        f"Bisher vorhandene Tags: {existing_tags_str}"
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Nachricht: {content}\n"
                        f"Absenderland: {country}\n\n"
                        "Welche Tags passen dazu?"
                    ),
                },
            ],
            max_tokens=100,
        )
        raw = response.choices[0].message.content.strip()
        tags = [t.strip() for t in raw.split(",") if t.strip()]
    except Exception as e:
        print(f"Fehler bei AI-Abfrage (Tags): {e}")

    return tags

async def select_relevant_messages(user_query: str, all_messages: List[dict]):
    """
    Entscheidet mittels AI, welche Nachrichten relevant für eine User-Frage sind.

    :param user_query: Text der User-Frage
    :param all_messages: Liste aller Nachrichten aus der DB
    :return: Liste relevanter Nachrichten (subset von all_messages)
    """
    import openai
    from config import OPENAI_API_KEY

    client = openai.OpenAI(api_key=OPENAI_API_KEY)

    # Wir bauen einen Text, der die Nachrichten zusammenfasst
    messages_text = ""
    for i, msg in enumerate(all_messages):
        messages_text += f"{i}: [{msg['timestamp']}] {msg['country']} ({', '.join(msg['tags'])}): {msg['inhalt']}\n"

    prompt = (
        f"Du bist ein Assistent für ein historisches Rollenspiel. "
        f"Eine User-Frage lautet:\n{user_query}\n\n"
        "Aus den folgenden Nachrichten, wähle nur diejenigen aus, die relevant sind, um die Frage zu beantworten. "
        "Antworte ausschließlich mit den Indizes der relevanten Nachrichten, kommagetrennt.\n\n"
        f"Nachrichten:\n{messages_text}"
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Du bist ein Assistent, der relevante historische Nachrichten auswählt."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=100
    )

    raw = response.choices[0].message.content.strip()

    # Indizes extrahieren
    relevant_indices = []
    for part in raw.split(","):
        try:
            idx = int(part.strip())
            if 0 <= idx < len(all_messages):
                relevant_indices.append(idx)
        except ValueError:
            continue

    # Subset zurückgeben
    return [all_messages[i] for i in relevant_indices]


async def answer_query(user_query: str, relevant_messages: List[dict]):
    """
    Beantwortet eine User-Frage basierend auf den relevanten Nachrichten.

    :param user_query: Text der User-Frage
    :param relevant_messages: Liste von Nachrichten, die relevant sind
    :return: Antworttext der AI
    """
    import openai
    from config import OPENAI_API_KEY

    client = openai.OpenAI(api_key=OPENAI_API_KEY)

    # Nachrichten in einen kompakten Prompt zusammenfassen
    messages_text = ""
    for msg in relevant_messages:
        messages_text += f"- [{msg['timestamp']}] {msg['country']} ({', '.join(msg['tags'])}): {msg['inhalt']}\n"

    prompt = (
        f"Du bist ein Assistent für ein historisches Rollenspiel (Jahr 1875).\n"
        f"Die folgende Frage soll beantwortet werden:\n{user_query}\n\n"
        f"Hier sind die relevanten Nachrichten:\n{messages_text}\n\n"
        "Antworte präzise und sachlich basierend auf den Nachrichten.\n"
        "Das Roleplay hat am 31. August 2025 mit den ersten 2 Monaten gestartet. Ab dann vergeht für jeden Tag im echten Leben im Roleplay 2 Monate. Bedenke, dass wenn du Jahre angibst. So ist der 1. September 2025 zum Beispiel März 1875."
    )

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Du bist ein historischer Rollenspiel-Assistent."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300
        )
        answer = response.choices[0].message.content.strip()
    except Exception as e:
        answer = f"Fehler bei der AI-Abfrage: {e}"

    return answer

