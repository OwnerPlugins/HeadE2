#!/usr/bin/env python3
"""After update_translations.py: msgmerge guesses translations for new strings ("#, fuzzy"),
often wrong.  This clears them in every language (English gets msgstr = msgid), so the
online translation fills them properly, and applies the Italian texts given in IT.

Run:  python3 tools/fix_po.py <plugin folder>
"""
import json
import re
import sys
from glob import glob
from os.path import join

IT = {
    "Check for updates": "Cerca aggiornamenti",
    "Checking for updates…": "Ricerca aggiornamenti…",
    "GitHub can't be reached: try again later.": "GitHub non raggiungibile: riprova più tardi.",
    "New version %s available: press GREEN to update.": "Nuova versione %s disponibile: premi VERDE per aggiornare.",
    "HeadE2 is up to date.": "HeadE2 è aggiornato.",
    "Update HeadE2 from %s to %s?": "Aggiornare HeadE2 dalla %s alla %s?",
    "Updating HeadE2": "Aggiornamento di HeadE2",
    "HeadE2 has been updated. Restart the GUI now to use the new version?": "HeadE2 è stato aggiornato. Riavviare ora la GUI per usare la nuova versione?",
    "HeadE2 %s is available (installed: %s).\nUpdate now?": "È disponibile HeadE2 %s (installata: %s).\nAggiornare ora?",
    "Check for updates at startup": "Cerca aggiornamenti all'avvio",
    "A minute after the box starts, HeadE2 looks on GitHub for a newer version and asks whether to install it. You can also update from the About screen (GREEN).": "Un minuto dopo l'accensione HeadE2 cerca su GitHub una versione più recente e chiede se installarla. Puoi aggiornare anche dalla schermata Info e crediti (VERDE).",
    "%d channels  ·  %d programmes": "%d canali  ·  %d programmi",
    "%d seasons": "%d stagioni",
    "1 season": "1 stagione",
    "%d min": "%d min",
    "Cast": "Interpreti",
    "Channel": "Canale",
    "Channel name or programme title": "Nome del canale o titolo del programma",
    "Continue watching": "Continua a guardare",
    "Culture": "Cultura",
    "Directed by": "Regia",
    "E": "E",
    "W": "O",
    "Favourites": "Preferiti",
    "Forecast": "Previsioni",
    "Genre: %s": "Genere: %s",
    "Hard disk or USB (kept after a restart)": "Hard disk o USB (resta dopo un riavvio)",
    "HeadE2 radio": "HeadE2 radio",
    "HeadE2 search": "HeadE2 cerca",
    "Hour by hour": "Ora per ora",
    "How many minutes before the start of a programme with a reminder the HeadE2 notice appears. OK on the notice switches to the channel.": "Quanti minuti prima dell'inizio di un programma con promemoria compare l'avviso di HeadE2. OK sull'avviso passa al canale.",
    "Image cache": "Cache delle immagini",
    "Image cache size": "Dimensione della cache delle immagini",
    "Kids": "Bambini",
    "Later": "Più tardi",
    "Looks up each recording on TMDB and shows its poster on the card.": "Cerca ogni registrazione su TMDB e ne mostra la locandina sulla card.",
    "Memory (/tmp, lost at restart)": "Memoria (/tmp, si perde al riavvio)",
    "Movies": "Film",
    "Music": "Musica",
    "News": "Notizie",
    "Next": "Dopo",
    "Next broadcasts": "Prossimi passaggi",
    "Nothing found. GREEN for a new search.": "Nessun risultato. VERDE per una nuova ricerca.",
    "On air": "In onda",
    "Posters on recordings": "Locandine sulle registrazioni",
    "Radio": "Radio",
    "Reminder notice (minutes before)": "Avviso del promemoria (minuti prima)",
    "Reminders": "Promemoria",
    "Search": "Cerca",
    "Show the Continue watching row": "Mostra la riga Continua a guardare",
    "Show the Favourites row": "Mostra la riga Preferiti",
    "Shows": "Spettacoli",
    "Shows in the home the channels you watch the most.": "Mostra nella home i canali che guardi di più.",
    "Shows in the home the recordings you started and did not finish.": "Mostra nella home le registrazioni iniziate e non finite.",
    "Sport": "Sport",
    "Starting in %d min": "Inizia tra %d min",
    "Starting now": "Inizia ora",
    "Today": "Oggi",
    "When the cache grows past this size, the images not used for the longest time are deleted.": "Quando la cache supera questa dimensione, vengono cancellate le immagini non usate da più tempo.",
    "Where downloaded posters and backdrops are kept. On hard disk or USB they are kept after a restart and the box does not download them again.": "Dove vengono tenute locandine e sfondi scaricati. Su hard disk o USB restano dopo un riavvio e il decoder non li riscarica.",
    "day": "giorno",
    "genre": "genere",
    "new search": "nuova ricerca",
    "watch / details": "guarda / dettagli",
    "watched %d%%": "visto al %d%%",
    "rain %d%%": "pioggia %d%%",
    "TV / Radio": "TV / Radio",
    "Genre colours in the guide": "Colori dei generi nella guida",
    "In the TV guide a coloured strip shows the genre of each programme (films, news, sport...) and key 0 highlights one genre.": "Nella guida TV una striscia colorata indica il genere di ogni programma (film, notizie, sport...) e il tasto 0 evidenzia un genere.",
    "License: GNU GPL v3": "Licenza: GNU GPL v3",
}


def helpTexts(plugin):
    """English guide texts from help.py (in order) mapped to tools/help_it.py."""
    import ast
    from os.path import dirname, abspath
    sys.path.insert(0, dirname(abspath(__file__)))
    import help_it
    tree = ast.parse(open(join(plugin, "help.py"), encoding="utf-8").read())
    function = next(node for node in tree.body if isinstance(
        node, ast.FunctionDef) and node.name == "topics")
    texts = [
        node.args[0].value for node in ast.walk(function) if isinstance(
            node, ast.Call) and getattr(
            node.func, "id", "") == "_" and len(
                node.args[0].value) > 60]
    texts.sort(
        key=lambda text: [
            n.args[0].value for n in ast.walk(function) if isinstance(
                n,
                ast.Call) and getattr(
                n.func,
                "id",
                "") == "_"].index(text))
    assert len(texts) == len(
        help_it.TEXTS), f"help.py has {len(texts)} topics, help_it.py {len(help_it.TEXTS)}"
    return {**help_it.TITLES, **dict(zip(texts, help_it.TEXTS))}  # noqa: B905 (length checked above)


NAMES = ("HeadE2", "OpenATV", "TMDB", "OAWeather", "PayPal", "Ko-fi")
ENTRY = re.compile(
    r'((?:#[^\n]*\n)*)msgid ("(?:[^"\\]|\\.)*"(?:\n"(?:[^"\\]|\\.)*")*)\nmsgstr ("(?:[^"\\]|\\.)*"(?:\n"(?:[^"\\]|\\.)*")*)')


def joined(literal):
    return "".join(json.loads(part) for part in literal.split("\n"))


def fix(path, lang):
    text = open(path, encoding="utf-8").read()

    def entry(match):
        comments, msgid, msgstr = match.group(1), joined(
            match.group(2)), joined(match.group(3))
        fuzzy = "#, fuzzy" in comments
        comments = comments.replace("#, fuzzy\n", "")
        if msgstr and any(
                name in msgid and name not in msgstr for name in NAMES):
            # A product name was translated ("TestaE2"): English until
            # translated again.
            msgstr = ""
        if msgid and lang == "it" and msgid in IT:
            msgstr = IT[msgid]
        elif msgid and fuzzy:
            msgstr = msgid if lang == "en" else ""
        return f"{comments}msgid {json.dumps(msgid, ensure_ascii=False)}\nmsgstr {json.dumps(msgstr, ensure_ascii=False)}"
    open(path, "w", encoding="utf-8").write(ENTRY.sub(entry, text))


if __name__ == "__main__":
    IT.update(helpTexts(sys.argv[1]))
    for po in sorted(
        glob(
            join(
            sys.argv[1],
            "locale",
            "*",
            "LC_MESSAGES",
            "*.po"))):
        fix(po, po.split("/locale/")[1].split("/")[0])
    print("PO files fixed.")
