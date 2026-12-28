"""Italian texts of the HeadE2 guide (help.py), in the order tools/fix_po.py reads them
(ast.walk order: a text joined with "+" comes after the topics that follow it)."""

TITLES = {
    "Getting started": "Per iniziare",
    "Home": "Home",
    "Channels and radio": "Canali e radio",
    "Timers and reminders": "Timer e promemoria",
    "Keys and hotkeys": "Tasti e tasti rapidi",
    "Settings and appearance": "Impostazioni e aspetto",
    "About and credits": "Info e crediti",
    "Help": "Aiuto",
    "HeadE2 help": "HeadE2 aiuto",
    "topic": "argomento",
}

TEXTS = [
    "HeadE2 trasforma il decoder in una smart TV: la TV parte come sempre e MENU apre la home di HeadE2.\n\n"
    "• MENU: home HeadE2. EXIT: torna alla TV.\n"
    "• Nella home, BLU apre il menu classico di OpenATV.\n"
    "• Ogni schermata HeadE2 ha i suoi tasti scritti in basso.\n"
    "• Impostazioni: la card HeadE2 nella home, oppure Menu › Impostazioni › Sistema › HeadE2. Lì puoi anche spegnere HeadE2: tutti i tasti tornano come in OpenATV standard.\n"
    "• Immagini dei programmi, cast e voti arrivano da TMDB e serve la connessione a internet.",

    "In alto: il canale in onda con programma, avanzamento, descrizione, locandina e sfondo, poi orologio, data e meteo.\n\n"
    "• SINISTRA / DESTRA: ti sposti sulle card. OK: apri.\n"
    "• GIÙ: le righe sotto le card, una dopo l'altra: Ora in diretta (i canali del bouquet), Preferiti (i canali che guardi di più), Continua a guardare (registrazioni iniziate e non finite). L'etichetta a destra indica la riga successiva.\n"
    "• OK su un canale: lo guardi. OK su una registrazione: riparte da dove eri.\n"
    "• SU: torni alle card. INFO: dettagli del programma in onda, o del canale selezionato in una riga. EPG: guida TV.\n"
    "• I Preferiti si riempiono da soli: un canale conta dopo un minuto di visione, e la visione recente pesa di più.",

    "Bouquet e canali a card, con il programma in onda, la sua barra di avanzamento e un pannello a destra con locandina e descrizione.\n\n"
    "• OK: guardi il canale, oppure apri un bouquet. La card '..' sale di un livello.\n"
    "• CH+ / CH−: bouquet successivo / precedente. 0–9: scrivi il numero del canale.\n"
    "• BLU: passi dai canali TV alla radio e ritorno. La card Radio e il tasto RADIO aprono direttamente la radio.\n"
    "• Al primo livello: Tutti i canali, Satelliti e Provider.\n"
    "• EXIT: torni alla TV. ROSSO (o la card '..'): sali ai bouquet. Nelle impostazioni di HeadE2 EXIT può invece salire di un livello.\n"
    "• GIALLO: lista classica di OpenATV, per modificare i bouquet. INFO: dettagli programma (TMDB). EPG: guida TV.",

    "I canali in righe, i programmi lungo due ore; la linea colorata è adesso.\n\n"
    "• Frecce: ti sposti tra programmi e canali. CH+ / CH−: pagina.\n"
    "• OK o INFO: dettagli del programma. VERDE: guarda. ROSSO: registra.\n"
    "• GIALLO / BLU: giorno precedente / successivo.\n"
    "• Generi: la striscia colorata a sinistra di un programma ne indica il genere: viola film, blu notizie, verde sport, giallo bambini, arancio spettacoli, magenta musica, turchese cultura. Il genere arriva dall'EPG; se l'EPG non lo indica, dal titolo (Tg, Calcio...).\n"
    "• 0: evidenzia un genere (gli altri si attenuano); premi di nuovo per il genere successivo, fino a tornare a tutti.\n"
    "• I colori dei generi si possono spegnere nelle impostazioni di HeadE2.",

    "INFO sulla TV, nella home, nei canali, oppure OK nella guida.\n\n"
    "• Sfondo e locandina del programma, da TMDB.\n"
    "• Sotto il titolo: anno, generi, voto (★), stagioni o durata, titolo originale (TMDB).\n"
    "• A destra: regia, interpreti (TMDB) e i prossimi passaggi dello stesso titolo su qualunque canale (EPG).\n"
    "• Pulsanti: Guarda il canale, Registra, Promemoria, Rimuovi timer / promemoria. VERDE guarda, ROSSO registra, GIALLO promemoria.\n"
    "• BLU: la trama di TMDB (con lo slogan) al posto del testo EPG, e ritorno.\n"
    "• SU / GIÙ: scorri una descrizione lunga.\n"
    "• TMDB trova film e serie dal titolo: un telegiornale o uno spettacolo possono non avere immagini né cast.",

    "La cartella delle registrazioni a card, con le locandine TMDB e quanto hai già visto.\n\n"
    "• OK: riproduci (da dove eri rimasto) o apri una cartella. EXIT: cartella su.\n"
    "• GIALLO: ordina per data o per nome.\n"
    "• BLU: lista classica di OpenATV, per cancellare, spostare o rinominare.\n"
    "• Le registrazioni iniziate e non finite compaiono anche nella home, in Continua a guardare.",

    "Timer di registrazione e promemoria HeadE2 a card, con lo stato colorato.\n\n"
    "• OK: modifica un timer. ROSSO: elimina. BLU: lista classica dei timer di OpenATV (nuovo timer manuale, registro).\n"
    "• Il promemoria si mette con GIALLO nei dettagli del programma o nei dettagli della guida. Qualche minuto prima dell'inizio compare un avviso: OK passa al canale, EXIT lo chiude. Il canale non cambia mai da solo.\n"
    "• Quanti minuti prima: impostazioni HeadE2 › Promemoria.",

    "Trova un canale per nome o un programma nell'EPG.\n\n"
    "• Scrivi con la tastiera virtuale (almeno 2 lettere).\n"
    "• Risultati a card: Canale, In onda, Più tardi.\n"
    "• OK su un canale o su un programma in onda: lo guardi. OK su un programma più tardi: dettagli, con Registra e Promemoria.\n"
    "• VERDE: nuova ricerca. INFO: dettagli.",

    "Serve un plugin meteo (Plugin › Scarica plugin): OAWeather, oppure il plugin Weather (MSN) su OpenPLi.\n"
    "\n"
    "• Adesso: temperatura, condizioni, percepita, umidità, vento.\n"
    "• Prossimi giorni: SINISTRA / DESTRA scelgono il giorno. Con OAWeather, sotto le previsioni ora per ora.\n"
    "• OK: il plugin meteo completo. BLU: impostazioni meteo (città).",

    "Un pannello a destra, sopra l'immagine: traccia audio, sottotitoli, formato immagine, spegnimento programmato, registra ora, impostazioni video, informazioni canale.\n\n"
    "• Si apre dalla card Rapide oppure assegnandolo a un tasto nei tasti rapidi (HeadE2 impostazioni rapide).",

    "HeadE2 apre le sue schermate dove OpenATV aprirebbe quelle classiche, con i tasti dell'immagine.\n\n"
    "• MENU home, EPG guida, INFO dettagli, PVR / VIDEO registrazioni, TIMER timer, tasto plugin app, tasti della lista canali, RADIO radio.\n"
    "• VERDE: senza sottoservizi apre i timer o le app di HeadE2, come scelto in OpenATV (Impostazioni › Uso › tasto verde).\n"
    "• Tasti rapidi (Menu › Impostazioni › Sistema › Tasti rapidi): nell'elenco ci sono home, guida, canali, radio, cerca, registrazioni, timer, app, meteo, dettagli programma, impostazioni rapide e aiuto di HeadE2. I tasti rapidi impostati su Plugin Browser o Timer aprono la versione HeadE2.\n"
    "• Ogni tasto si può restituire a OpenATV nelle impostazioni di HeadE2.",

    "Versione, crediti e licenza: la card Info e crediti nella home oppure BLU nelle impostazioni di HeadE2.\n\n"
    "• Aggiornamenti: la schermata Info e crediti dice se su GitHub c'è una versione più recente; il VERDE ricontrolla oppure la installa e poi riavvia la GUI. Un minuto dopo l'accensione HeadE2 lo chiede anche da solo quando c'è una nuova versione (impostazione Cerca aggiornamenti all'avvio).\n"
    "• HeadE2 è software libero (GNU GPL v3).\n"
    "• Se ti piace, puoi offrire un caffè allo sviluppatore con il QR code PayPal o Ko-fi di quella schermata. Grazie!",

    # The second info bar note, a paragraph of its own in help.py (added to
    # the settings topic).
    "• Con l'InfoBar HeadE2, anche la seconda barra informazioni (OK due volte) prende lo stile HeadE2, sulle immagini che la disegnano solo dalla skin (OpenPLi): programma in onda e successivo con la descrizione completa.",

    "Impostazioni HeadE2: la card HeadE2 nella home oppure Menu › Impostazioni › Sistema › HeadE2.\n\n"
    "• Tema (Notte blu, Grafite, Viola, Nero OLED, Rosso, Chiaro, Natale con neve, lucine e alberello nella home) e colore di accento.\n"
    "• Impostazioni con grafica HeadE2: tutte le pagine di impostazioni di OpenATV prendono lo stile HeadE2.\n"
    "• InfoBar HeadE2 (sperimentale): la barra che compare quando cambi canale prende lo stile HeadE2: locandina, programma in onda e successivo, avanzamento, formato video, traccia audio, tuner, segnale, codifica, registrazione, meteo e orologio. Serve riavviare la GUI. Se qualcosa non va, spegnila da lì.\n"
    "• Tracce audio con grafica HeadE2: il tasto audio apre la schermata audio e sottotitoli di OpenATV come una card a destra dell'immagine.\n"
    "• Finestre di dialogo con grafica HeadE2: messaggi e domande, liste di scelta, inserimento testo, volume, muto e l'indicatore di pausa / avanti veloce.\n"
    "• Schermate di sistema con grafica HeadE2: informazioni canale, tasti rapidi, dispositivi di input, lingua, configurazione tuner, scansione automatica e manuale, blind scan, misuratore di segnale, gestione plugin, aggiornamento software, flash in linea, backup immagine, multiboot, backup impostazioni, rete, montaggi di rete, password, dispositivi e script. Sono ricavate dalle schermate della tua skin, quindi ogni funzione resta la stessa; se una non va bene, spegni l'opzione.\n"
    "• Righe della home, minuti del promemoria, chiave TMDB, cache delle immagini su hard disk o USB.\n"
    "• Nelle impostazioni: GIALLO questa guida, BLU info e crediti.",
]
