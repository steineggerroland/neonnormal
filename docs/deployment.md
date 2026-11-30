# GitHub zu Strato per SFTP

## Einmalige Einrichtung

1. Strato-SFTP-Zugang und ein ausschließlich dieser Website zugeordnetes Zielverzeichnis einrichten. Die Domain `neonnormal.eu` muss auf dieses Verzeichnis zeigen.
2. Im GitHub-Repository das Environment `production` anlegen.
3. Dort folgende Environment-Secrets hinterlegen:

| Secret             | Inhalt                                                       |
| ------------------ | ------------------------------------------------------------ |
| `SFTP_HOST`        | Strato-SFTP-Hostname, ohne `sftp://`                         |
| `SFTP_USER`        | SFTP-Benutzername                                            |
| `SFTP_PASSWORD`    | Passwort des SFTP-Zugangs                                    |
| `SFTP_TARGET`      | Absoluter Pfad aus Sicht des SFTP-Kontos, etwa `/neonnormal` |
| `SFTP_KNOWN_HOSTS` | Verifizierter OpenSSH-known_hosts-Eintrag für diesen Host    |

Bei abweichendem Port Repository-Variable `SFTP_PORT` setzen; Standard ist 22. Bei abweichendem Port muss der known_hosts-Name `[hostname]:port` verwenden.
Bei einem SFTP-Konto, das bereits auf den Website-Ordner begrenzt ist, ist `SFTP_TARGET=/` korrekt. Maßgeblich ist der Pfad innerhalb der SFTP-Verbindung.

Den Hostschlüssel/Fingerprint über eine vertrauenswürdige Strato-Quelle verifizieren. Eine ungeprüfte `ssh-keyscan`-Ausgabe allein ist keine Identitätsprüfung. Private Zugangsdaten nicht committen oder in Issues schreiben.

4. Nach Einrichtung Repository-Variable `DEPLOY_ENABLED=true` setzen. Zuvor wird nur gebaut und geprüft.
5. Für den öffentlichen Start Repository-Variable `SITE_INDEXABLE=true` setzen. Der Build übernimmt das als `PUBLIC_SITE_INDEXABLE`.
6. Workflow auf `main` manuell starten oder eine Änderung nach `main` pushen.

## Ablauf

Pull Request / main → Installation aus Lockfile → Formatierung → Typprüfung → Tests → Build → Prüfung der statischen Seiten → Build-Artefakt.

Nur main und nur bei aktivierter Deployment-Variable: Artefakt herunterladen → SFTP-Hostschlüssel prüfen → Dateien nach Strato laden.

Der Server muss die OpenSSH-Erweiterung `posix-rename@openssh.com` unterstützen. Das wird beim ersten Test-Deploy geprüft; ohne Unterstützung bricht der Upload ab, statt bestehende Dateien zu löschen. Verwende zuerst ein separates Testverzeichnis.

## Verhalten bei Fehlern

Keine Löschsynchronisation. Alte Dateien bleiben liegen; entfernte Seiten werden daher nicht automatisch vom Server entfernt. Solche Dateien gezielt nach einem erfolgreichen Deploy und einer Bestandsprüfung entfernen. Assets werden vor HTML geladen; jede einzelne Datei wird vollständig hochgeladen und dann umbenannt. Es gibt keine atomare Umschaltung der ganzen Website.

Ein Wiederholungslauf ist möglich. Für ein Rollback einen vorherigen Commit auf main wiederherstellen und bauen oder ein bekanntes früheres Build-Artefakt mit demselben Uploadskript ausliefern. Artefakte bleiben 14 Tage in GitHub erhalten.

## Lokal nur prüfen

```sh
pnpm verify
python3 -m venv /tmp/neonnormal-tests
/tmp/neonnormal-tests/bin/python -m pip install -r scripts/requirements-deploy.txt
/tmp/neonnormal-tests/bin/python -m unittest discover -s tests -p 'test_*.py'
```

Die Tests verwenden einen simulierten SFTP-Server und benötigen keine Zugangsdaten. Ein echter Strato-Deploy kann erst nach Hinterlegen der Secrets geprüft werden.
