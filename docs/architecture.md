# Architekturentscheidungen

## Statisches Astro ohne UI-Framework

Die Seiten bestehen aus Text, Bildern, Links und nativen HTML-Details. Client-Hydration würde dafür keine zusätzliche Fähigkeit liefern. Astro-Komponenten teilen wiederverwendbare Darstellung, Slots nehmen individuelle Inhalte auf. Die Seiten bleiben auch ohne JavaScript nutzbar.

## Inhalte und Darstellung

Projekttexte werden einmal in JSON gepflegt. Die Content Collection validiert Struktur und erlaubte Projekt-IDs beim Build. `ProjectSection` übernimmt konsistente Überschriften, Beschriftung und Details; Illustrationen bleiben eigenständige Komponenten. Ein CMS wäre für vier Projekte und einen Autor unnötige Infrastruktur.

Die persönlichen Seiten behalten bewusst freien Astro-Inhalt. Wiederkehrende Stärken verwenden typisierte Daten und eine gemeinsame Komponente. Private Reflexionsunterlagen werden weder kopiert noch ausgeliefert.

## UML als erklärendes Modell

`DomainModel.astro` zeigt ein vereinfachtes UML-Klassendiagramm als zugängliches SVG. Verwendungsabhängigkeiten sind gestrichelt mit offenen Pfeilen, Assoziationen durchgezogen und mit Multiplizitäten beschriftet. Klassen und Operationen sind getrennt. Ein Text beschreibt das Diagramm und die Modellgrenzen.

Es ist eine Rekonstruktion nach Rolands Schilderung, keine Kopie des damaligen Codes. Die Annahme `0..1` Sammelflächen pro Container ist explizit; sie erlaubt vorübergehend unzugeordnete Container. Es gibt keine Lebenszyklusbindung, daher keine Komposition. Operationssignaturen sind illustrativ. Transaktionsgrenzen, Kapazitätsregeln und Nebenläufigkeit sind nicht modelliert.

`diagrams/containerlogistik.puml` dokumentiert dieselbe Struktur in PlantUML. Bei fachlichen Änderungen müssen SVG und PlantUML gemeinsam aktualisiert werden. Das SVG wird bewusst ohne JavaScript oder externen Diagrammserver ausgeliefert.

## Bilder und Styling

Astros Image-Komponente erzeugt mehrere Bildgrößen im Build. Das Porträt wird nicht retuschiert. Gemeinsame Tokens, Layouts und Typografie sind global; neue individuelle Komponenten kapseln ihre spezifischen Regeln. Die globale CSS-Datei ist formatiert und kann schrittweise weiter verkleinert werden.

## Prüfungen und Deployment

Build und Tests laufen ohne Produktions-Secrets. Der getrennte Deploy-Job verwendet das geprüfte Artefakt und nur auf `main` die Secrets des Environments `production`. Pull Requests deployen nicht. Actions sind auf Commit-SHAs festgelegt, pnpm und direkte Pakete versioniert.

SFTP prüft den bekannten Hostschlüssel. Assets werden vor HTML geladen, jede Datei wird über temporären Upload und atomare POSIX-Umbenennung ersetzt. Der gesamte Release ist nicht atomar. Bei einem Fehler bleiben bereits übertragene Dateien bestehen; ein erneuter Lauf oder ein altes Artefakt kann erneut deployt werden. Unbekannte Dateien und alte Assets werden nicht gelöscht. Diese konservative Strategie vermeidet Eingriffe in andere Inhalte auf dem Hosting.
