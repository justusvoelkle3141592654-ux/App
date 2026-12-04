# IP-Wechsler (Android)

Verbindet das Gerät per WireGuard mit einem eigenen Server. Websites sehen dann die IP-Adresse dieses Servers statt deiner eigenen.

Die App kann die öffentliche IP nicht selbst ändern. Sie braucht einen WireGuard-Server (z. B. auf einem gemieteten Server) und dessen Client-Konfiguration (`.conf`).

## Benutzung

1. Konfiguration einfügen oder aus Datei laden, speichern.
2. „Verbinden“ drücken und die VPN-Anfrage von Android bestätigen.
3. Die angezeigte öffentliche IP wird nach dem Verbinden neu abgefragt (Dienst api.ipify.org).

Die Konfiguration (inkl. privatem Schlüssel) liegt unverschlüsselt im privaten App-Speicher. Backups sind deaktiviert.

## Bauen

Voraussetzung: Android Studio oder JDK 17+ mit Android SDK 35.

```
cd android
gradle wrapper   # einmalig, falls gradlew fehlt
./gradlew assembleDebug
```

Die APK liegt danach unter `app/build/outputs/apk/debug/`.

Status: noch nicht gebaut und nicht auf einem Gerät getestet.
