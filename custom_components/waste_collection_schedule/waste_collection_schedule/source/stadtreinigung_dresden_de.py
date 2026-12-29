import requests
from waste_collection_schedule import Collection  # type: ignore[attr-defined]
from waste_collection_schedule.exceptions import SourceArgumentNotFound
from waste_collection_schedule.service.ICS import ICS

TITLE = "Stadtreinigung Dresden"
DESCRIPTION = "Source for Stadtreinigung Dresden waste collection."
URL = "https://www.dresden.de"
COUNTRY = "de"
TEST_CASES = {
    "Neumarkt 6": {"standort": 80542},
}

PARAM_TRANSLATIONS = {
    "en": {
        "standort": "Location ID",
    },
    "de": {
        "standort": "Standort-ID",
    },
}

PARAM_DESCRIPTIONS = {
    "en": {
        "standort": "Numeric location ID from the Dresden waste calendar URL (e.g. 80542 for Neumarkt 6).",
    },
    "de": {
        "standort": "Numerische Standort-ID aus der URL des Dresdner Abfallkalenders (z.B. 80542 für Neumarkt 6).",
    },
}

HOW_TO_GET_ARGUMENTS_DESCRIPTION = {
    "en": "Open https://www.dresden.de/apps_ext/AbfallApp/wastebins and search for your address. Then download the PDF calendar — the URL will contain '?STANDORT=<number>'. Use that number as the Location ID.",
    "de": "Öffne https://www.dresden.de/apps_ext/AbfallApp/wastebins und suche deine Adresse. Lade den PDF-Kalender herunter — die URL enthält '?STANDORT=<Zahl>'. Diese Zahl ist die Standort-ID.",
}


class Source:
    def __init__(self, standort: int):
        self._standort = standort
        self._ics = ICS()

    def fetch(self) -> list[Collection]:
        r = requests.get(
            f"{URL}/apps_ext/AbfallApp/rest/collection-calendar/v1/stand/{self._standort}",
            timeout=30,
        )
        if r.status_code == 404:
            raise SourceArgumentNotFound("standort", self._standort)
        r.raise_for_status()

        calendar = r.content.decode("utf-8-sig").lstrip()
        if not calendar.startswith("BEGIN:VCALENDAR"):
            raise ValueError("Unexpected response from Dresden waste calendar")

        dates = self._ics.convert(calendar)

        # example: "Leerung Gelbe Tonne, Bio-Tonne"

        entries = []
        for d in dates:
            if d[1] == "Abfallkalender endet bald":
                continue

            types = d[1].removeprefix("Leerung ")
            for type in types.split(", "):
                entries.append(Collection(d[0], type))
        return entries
