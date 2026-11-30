# neonnormal.eu

Roland Steineggers persönliche Website: Softwareentwicklung, Architektur und Zusammenarbeit.
Astro erzeugt statische HTML-Seiten. Die Website braucht kein JavaScript zur Laufzeit, keine extern geladenen Schriften und kein Tracking.

## Entwicklung

Node 24 und pnpm 11.25.0 verwenden (siehe `.nvmrc` und `packageManager`).

```sh
pnpm install --frozen-lockfile
pnpm dev
```

`pnpm dev` aktualisiert die lokale Vorschau automatisch bei Änderungen. Die reine Build-Vorschau `pnpm preview` benötigt dagegen vorher `pnpm build`.

```sh
pnpm format
pnpm verify
python3 -m venv /tmp/neonnormal-tests
/tmp/neonnormal-tests/bin/python -m pip install -r scripts/requirements-deploy.txt
/tmp/neonnormal-tests/bin/python -m unittest discover -s tests -p 'test_*.py'
pnpm preview
```

`verify` prüft Astro/TypeScript, Inhaltseigenschaften, den statischen Build sowie interne Links, Sprungmarken, Bilder und Seitenstruktur. GitHub prüft zusätzlich Formatierung und den SFTP-Uploader.

## Aufbau

- `src/pages/`: schlanke Seiten, Routing und individuelle Seitentexte.
- `src/layouts/SiteLayout.astro`: HTML-Grundgerüst, Metadaten und gemeinsame Navigation.
- `src/components/site/`: Marke, Kopf- und Fußbereich.
- `src/components/ui/`: Porträt, aufklappbare Abschnitte, Schlagwörter und Stärken.
- `src/components/projects/`: Projektabschnitt und projektspezifische Illustrationen.
- `src/data/projects.json`: redaktionelle Projektinhalte, durch eine Astro Content Collection mit Zod-Schema geprüft.
- `src/data/strengths.ts`: öffentlich geeignete Stärken mit konkreten Beispielen.
- `src/assets/`: Porträt; Astro generiert responsive WebP-Bilder beim Build.
- `src/styles/global.css`: gemeinsames Gestaltungssystem; lokale Komponenten ergänzen scoped Styles.
- `scripts/`: Buildprüfung und SFTP-Deployment.
- `tests/`: Inhaltsverträge und Fehlerszenarien des Deployments.
- `docs/`: Architekturentscheidungen, Deployment und ergänzende Diagrammquelle.

## Veröffentlichung

Quellcode auf GitHub, Hosting bei Strato über SFTP; nicht GitHub Pages.
Die Pipeline baut ein geprüftes Artefakt und lädt genau dieses hoch. Details: [Deployment](docs/deployment.md).

Ohne `PUBLIC_SITE_INDEXABLE=true` bleibt der Build auf `noindex, nofollow`. Vor dem Start Hostingangaben und Rechtstexte abgleichen. Die Schriftstudie liegt als nicht ausgelieferte Referenz unter `docs/`.

## Bild und Schriften

Das Porträt, Texte und persönliche Inhalte gehören Roland Steinegger und erhalten durch die öffentliche Bereitstellung des Repositorys keine pauschale freie Lizenz.
Press Start 2P wird lokal unter der SIL Open Font License verwendet. Lizenztexte liegen unter `public/fonts/`.
Die Stärken-Analyse und privaten Bewerbungsunterlagen sind nicht Teil dieses Repositorys.
