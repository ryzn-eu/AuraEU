# Aura Music Android 100
Per ricostruire la build firmata usare la 8.4.8 (99) pubblicata su AuraEU come dizionario.

    zstd -d --long=30 --patch-from=../AuraMusic-8.4.8-99.apk release100/patch.zst -o europee.aura.horizon.global.apk
    echo '20c454abc479cb50bef25577372819d63791177b68487b6a7537d3da051d4740  europee.aura.horizon.global.apk' | sha256sum -c -

Per modificare il bytecode, ripartire dalla cartella unpack generata con Apktool 2.11.1 e gli script patch.py e finish.py di release99, a partire dalla 8.4.7. Dalla cartella unpack eseguire patch100.py, hero.py e fox.py, quindi ricompilare con Apktool. make.sh usa la struttura temporanea dell’ambiente di build, ECJ 3.39, R8 8.3.37, android.jar API 34, Kotlin 2.1.20 e la chiave pubblica AOSP di prova. Stubs.java descrive solo i tipi già forniti dall’APK e non viene distribuito nel dex.

tests/test.sh verifica classifiche, date, gusti, filtri ed esclusioni. navigation.py e check.py verificano i flussi nativi su Android.
