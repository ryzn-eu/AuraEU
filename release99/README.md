# Aura Music 8.4.8 (99) · Android di prova

Base verificata [AuraEU 8.4.7](https://github.com/ryzn-eu/AuraEU/releases/tag/8.4.7). La modifica agisce sul bytecode di questa specifica build. Per ricostruire il pacchetto, usare una cartella vuota con Android Build Tools (apksigner nel PATH), Java 21, Python 3, Apktool 2.11.1 come apktool.jar, l'APK originale come base.apk e i file testkey.pk8 e testkey.x509.pem pubblici di AOSP. Eseguire `bash /percorso/Home848/build.sh`. Questa chiave è pubblica e va usata solo per prove.

La Home usa il metodo di ricerca della scheda Brani e conserva gli oggetti SongItem con il serializzatore dell'app. La prima ricerca di Aura+ è “hit del momento”. Le sette griglie mantengono le ricerche tematiche italiane. La cache giornaliera è separata dai dati della 98. Al primo avvio offline le griglie possono essere vuote. Aura Exclusive usa PL-s-2iEQcaPDzUaPtDcG9mFFM8RatZDR2 e cerca su ryzn-eu/Cover il titolo esatto con estensione .png.

## Verifiche da eseguire su Android

- Aggiornare la 98 e verificare che la libreria sia conservata.
- Avviare online, confrontare Aura+ e le griglie con le stesse ricerche nella scheda Brani. Controllare miniature, artisti e riproduzione.
- Confrontare Aura Exclusive con la playlist e verificare le corrispondenze tra titoli e file PNG.
- Chiudere e riaprire offline per provare la cache. Ripetere online il giorno successivo per verificare il rinnovo.

La volpe viene ridotta del 5,6% attorno al centro. La lettura HTTP usa 40 secondi e Aura AI distingue sessione scaduta, timeout e limite HTTP 429.

Per il modulo di ordinamento servono anche ECJ 3.39.0 (ecj.jar) e R8 8.3.37 (r8.jar) nella cartella di lavoro. HomeRank seleziona fino a otto brani dai primi 24 risultati di ogni categoria. Dà priorità all’artista preferito e agli artisti dei suggerimenti dell’app, limita le ripetizioni e riduce la precedenza di karaoke e compilazioni. I gusti restano sul dispositivo. Aura Exclusive conserva l’ordine della playlist.
