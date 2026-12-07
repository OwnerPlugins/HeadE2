# -*- coding: utf-8 -*-
"""Hand-written translations (de, fr, es, pt) of the strings added after 0.1.1.

EXTRA = {msgid: {lang: text}}.  apply.py fills them into empty msgstr only, after checking
placeholders, line breaks and product names.  The long help texts are in HELP (same format),
kept apart for readability.
"""
EXTRA = {
    "Same as the receiver": {"de": "Wie der Receiver", "fr": "Comme le récepteur", "es": "Como el receptor", "pt": "Como o recetor"},
    "Language of titles, plots and posters from TMDB. Same as the receiver follows the language set in OpenATV.": {
        "de": "Sprache von Titeln, Handlungen und Postern von TMDB. Wie der Receiver folgt der in OpenATV eingestellten Sprache.",
        "fr": "Langue des titres, résumés et affiches de TMDB. Comme le récepteur suit la langue réglée dans OpenATV.",
        "es": "Idioma de títulos, sinopsis y pósteres de TMDB. Como el receptor sigue el idioma configurado en OpenATV.",
        "pt": "Idioma de títulos, sinopses e cartazes do TMDB. Como o recetor segue o idioma definido no OpenATV."},
    "%d fps": {"de": "%d fps", "fr": "%d i/s", "es": "%d fps", "pt": "%d fps"},
    "%d tracks": {"de": "%d Tonspuren", "fr": "%d pistes", "es": "%d pistas", "pt": "%d faixas"},
    "Audio tracks with HeadE2 look": {"de": "Tonspuren im HeadE2-Stil", "fr": "Pistes audio au style HeadE2", "es": "Pistas de audio con estilo HeadE2", "pt": "Faixas de áudio com estilo HeadE2"},
    "Channel information, hotkey settings, input devices, language, tuner configuration, scans, signal finder, plugin management, software update, flashing, backups, multiboot, network, mounts, devices, passwords and scripts take the HeadE2 look. Made from the skin's own screens: if one looks wrong, turn this off.": {
        "de": "Kanalinformationen, Schnelltasten, Eingabegeräte, Sprache, Tuner-Konfiguration, Suchläufe, Signalfinder, Plugin-Verwaltung, Software-Aktualisierung, Flashen, Sicherungen, Multiboot, Netzwerk, Einhängepunkte, Geräte, Passwörter und Skripte erhalten den HeadE2-Stil. Sie entstehen aus den Bildschirmen des Skins: Sieht einer falsch aus, schalte dies aus.",
        "fr": "Informations sur la chaîne, touches rapides, périphériques d'entrée, langue, configuration du tuner, recherches, pointage, gestion des plugins, mise à jour logicielle, flashage, sauvegardes, multiboot, réseau, montages, périphériques, mots de passe et scripts prennent le style HeadE2. Ils sont faits à partir des écrans du skin : si l'un s'affiche mal, désactivez cette option.",
        "es": "Información del canal, teclas rápidas, dispositivos de entrada, idioma, configuración del sintonizador, búsquedas, buscador de señal, gestión de plugins, actualización de software, flasheo, copias de seguridad, multiboot, red, montajes, dispositivos, contraseñas y scripts toman el estilo HeadE2. Se crean a partir de las pantallas del skin: si alguna se ve mal, desactiva esta opción.",
        "pt": "Informações do canal, teclas rápidas, dispositivos de entrada, idioma, configuração do sintonizador, pesquisas, localizador de sinal, gestão de plugins, atualização de software, flash, cópias de segurança, multiboot, rede, montagens, dispositivos, palavras-passe e scripts ganham o estilo HeadE2. São feitos a partir dos ecrãs do skin: se algum ficar mal, desligue esta opção."},
    "Christmas": {"de": "Weihnachten", "fr": "Noël", "es": "Navidad", "pt": "Natal"},
    "Close the list": {"de": "Liste schließen", "fr": "Fermer la liste", "es": "Cerrar la lista", "pt": "Fechar a lista"},
    "Close the list: EXIT goes back to TV, RED or the Back card goes up to the bouquets. Go up one level: EXIT goes from the channels to the bouquets, then to TV.": {
        "de": "Liste schließen: EXIT geht zurück zum Fernsehen, ROT oder die Zurück-Karte gehen zu den Bouquets. Eine Ebene nach oben: EXIT geht von den Kanälen zu den Bouquets, dann zum Fernsehen.",
        "fr": "Fermer la liste : EXIT revient à la TV, ROUGE ou la carte Retour remonte aux bouquets. Remonter d'un niveau : EXIT passe des chaînes aux bouquets, puis à la TV.",
        "es": "Cerrar la lista: EXIT vuelve a la TV, ROJO o la tarjeta Atrás suben a los bouquets. Subir un nivel: EXIT pasa de los canales a los bouquets y luego a la TV.",
        "pt": "Fechar a lista: EXIT volta à TV, VERMELHO ou o cartão Voltar sobem aos bouquets. Subir um nível: EXIT passa dos canais aos bouquets e depois à TV."},
    "Dialogs with HeadE2 look": {"de": "Dialoge im HeadE2-Stil", "fr": "Dialogues au style HeadE2", "es": "Diálogos con estilo HeadE2", "pt": "Diálogos com estilo HeadE2"},
    "EXIT in the channel list": {"de": "EXIT in der Kanalliste", "fr": "EXIT dans la liste des chaînes", "es": "EXIT en la lista de canales", "pt": "EXIT na lista de canais"},
    "Encrypted": {"de": "Verschlüsselt", "fr": "Crypté", "es": "Codificado", "pt": "Codificado"},
    "Free to air": {"de": "Frei empfangbar", "fr": "En clair", "es": "En abierto", "pt": "Em aberto"},
    "Go up one level": {"de": "Eine Ebene nach oben", "fr": "Remonter d'un niveau", "es": "Subir un nivel", "pt": "Subir um nível"},
    "Gold": {"de": "Gold", "fr": "Or", "es": "Oro", "pt": "Dourado"},
    "Light": {"de": "Hell", "fr": "Clair", "es": "Claro", "pt": "Claro"},
    "Looks up the programme on air on TMDB and shows its poster and backdrop. Needs an internet connection. It works with the key included in HeadE2; you can set your own key below.": {
        "de": "Sucht die laufende Sendung bei TMDB und zeigt Poster und Hintergrund. Benötigt eine Internetverbindung. Funktioniert mit dem in HeadE2 enthaltenen Schlüssel; unten kannst du einen eigenen eintragen.",
        "fr": "Recherche le programme en cours sur TMDB et affiche son affiche et son fond. Une connexion Internet est nécessaire. Fonctionne avec la clé incluse dans HeadE2 ; vous pouvez indiquer la vôtre ci-dessous.",
        "es": "Busca en TMDB el programa en emisión y muestra su póster y fondo. Necesita conexión a Internet. Funciona con la clave incluida en HeadE2; abajo puedes poner la tuya.",
        "pt": "Procura no TMDB o programa em emissão e mostra o seu cartaz e fundo. Precisa de ligação à Internet. Funciona com a chave incluída no HeadE2; abaixo pode indicar a sua."},
    "Messages and questions, lists of choices, text input, volume, mute and the pause / fast forward sign take the HeadE2 look. The screens stay the ones of the image.": {
        "de": "Meldungen und Fragen, Auswahllisten, Texteingabe, Lautstärke, Stummschaltung und die Anzeige für Pause / Vorspulen erhalten den HeadE2-Stil. Die Bildschirme bleiben die des Images.",
        "fr": "Messages et questions, listes de choix, saisie de texte, volume, sourdine et l'indication pause / avance rapide prennent le style HeadE2. Les écrans restent ceux de l'image.",
        "es": "Mensajes y preguntas, listas de opciones, entrada de texto, volumen, silencio y la indicación de pausa / avance rápido toman el estilo HeadE2. Las pantallas siguen siendo las de la imagen.",
        "pt": "Mensagens e perguntas, listas de escolha, introdução de texto, volume, silêncio e a indicação de pausa / avanço rápido ganham o estilo HeadE2. Os ecrãs continuam a ser os da imagem."},
    "No TMDB plot for this programme.": {"de": "Keine TMDB-Handlung für diese Sendung.", "fr": "Pas de résumé TMDB pour ce programme.", "es": "No hay sinopsis de TMDB para este programa.", "pt": "Não há sinopse do TMDB para este programa."},
    "OK open  ·  INFO details  ·  EPG guide  ·  BLUE classic menu  ·  EXIT TV": {
        "de": "OK öffnen  ·  INFO Details  ·  EPG Programmführer  ·  BLAU klassisches Menü  ·  EXIT TV",
        "fr": "OK ouvrir  ·  INFO détails  ·  EPG guide  ·  BLEU menu classique  ·  EXIT TV",
        "es": "OK abrir  ·  INFO detalles  ·  EPG guía  ·  AZUL menú clásico  ·  EXIT TV",
        "pt": "OK abrir  ·  INFO detalhes  ·  EPG guia  ·  AZUL menu clássico  ·  EXIT TV"},
    "OK select  ·  AUDIO audio / subtitles  ·  MENU languages  ·  EXIT close": {
        "de": "OK wählen  ·  AUDIO Ton / Untertitel  ·  MENU Sprachen  ·  EXIT schließen",
        "fr": "OK choisir  ·  AUDIO audio / sous-titres  ·  MENU langues  ·  EXIT fermer",
        "es": "OK elegir  ·  AUDIO audio / subtítulos  ·  MENU idiomas  ·  EXIT cerrar",
        "pt": "OK escolher  ·  AUDIO áudio / legendas  ·  MENU idiomas  ·  EXIT fechar"},
    "Red": {"de": "Rot", "fr": "Rouge", "es": "Rojo", "pt": "Vermelho"},
    "SUB": {"de": "UT", "fr": "ST", "es": "SUB", "pt": "LEG"},
    "Stream": {"de": "Stream", "fr": "Flux", "es": "Stream", "pt": "Stream"},
    "System screens with HeadE2 look": {"de": "Systembildschirme im HeadE2-Stil", "fr": "Écrans système au style HeadE2", "es": "Pantallas del sistema con estilo HeadE2", "pt": "Ecrãs do sistema com estilo HeadE2"},
    "TMDB is turned off in the HeadE2 settings.": {"de": "TMDB ist in den HeadE2-Einstellungen ausgeschaltet.", "fr": "TMDB est désactivé dans les réglages de HeadE2.", "es": "TMDB está desactivado en los ajustes de HeadE2.", "pt": "O TMDB está desligado nas definições do HeadE2."},
    "TMDB plot": {"de": "TMDB-Handlung", "fr": "résumé TMDB", "es": "sinopsis TMDB", "pt": "sinopse TMDB"},
    "TMDB: still looking, try again in a moment.": {"de": "TMDB: Suche läuft, versuche es gleich noch einmal.", "fr": "TMDB : recherche en cours, réessayez dans un instant.", "es": "TMDB: buscando, inténtalo de nuevo en un momento.", "pt": "TMDB: a procurar, tente novamente daqui a pouco."},
    "TXT": {"de": "TXT", "fr": "TXT", "es": "TXT", "pt": "TXT"},
    "The audio key opens OpenATV's audio track and subtitle screen as a HeadE2 card on the right of the picture. Every function stays the same.": {
        "de": "Die Audiotaste öffnet den Ton- und Untertitelbildschirm von OpenATV als HeadE2-Karte rechts im Bild. Alle Funktionen bleiben gleich.",
        "fr": "La touche audio ouvre l'écran des pistes audio et sous-titres d'OpenATV sous forme de carte HeadE2 à droite de l'image. Toutes les fonctions restent les mêmes.",
        "es": "La tecla de audio abre la pantalla de pistas de audio y subtítulos de OpenATV como una tarjeta HeadE2 a la derecha de la imagen. Todas las funciones siguen igual.",
        "pt": "A tecla de áudio abre o ecrã de faixas de áudio e legendas do OpenATV como um cartão HeadE2 à direita da imagem. Todas as funções continuam iguais."},
    "The channel info bar takes the HeadE2 look: programme poster, progress, next programme, and the channel data (video format, audio track, tuner, signal, encryption, recording) and the weather. A GUI restart is needed. If something goes wrong, turn it off here.": {
        "de": "Die Infoleiste des Kanals erhält den HeadE2-Stil: Poster der Sendung, Fortschritt, nächste Sendung, die Kanaldaten (Videoformat, Tonspur, Tuner, Signal, Verschlüsselung, Aufnahme) und das Wetter. Ein Neustart der GUI ist nötig. Wenn etwas nicht stimmt, schalte es hier aus.",
        "fr": "La barre d'infos de la chaîne prend le style HeadE2 : affiche du programme, progression, programme suivant, les données de la chaîne (format vidéo, piste audio, tuner, signal, cryptage, enregistrement) et la météo. Un redémarrage de la GUI est nécessaire. En cas de problème, désactivez-la ici.",
        "es": "La barra de información del canal toma el estilo HeadE2: póster del programa, progreso, programa siguiente, los datos del canal (formato de vídeo, pista de audio, sintonizador, señal, codificación, grabación) y el tiempo. Hay que reiniciar la GUI. Si algo va mal, desactívala aquí.",
        "pt": "A barra de informações do canal ganha o estilo HeadE2: cartaz do programa, progresso, programa seguinte, os dados do canal (formato de vídeo, faixa de áudio, sintonizador, sinal, codificação, gravação) e a meteorologia. É preciso reiniciar a GUI. Se algo correr mal, desligue-a aqui."},
    "Tuner %s": {"de": "Tuner %s", "fr": "Tuner %s", "es": "Sintonizador %s", "pt": "Sintonizador %s"},
    "bouquets": {"de": "Bouquets", "fr": "bouquets", "es": "bouquets", "pt": "bouquets"},
    "details, cast, plot": {"de": "Details, Besetzung, Handlung", "fr": "détails, distribution, résumé", "es": "detalles, reparto, sinopsis", "pt": "detalhes, elenco, sinopse"},
}
