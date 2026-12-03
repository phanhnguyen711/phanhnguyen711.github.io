# Gaussian Lab — interaktives 3DGS-Praktikum

Eine statische React-Website mit echtem Python/NumPy (Pyodide Web Worker), Spark/Three.js für anisotrope 3D-Splats und einem vereinfachten, tatsächlich berechneten 2D-Trainingslabor. Alle Aufgaben sind auf Deutsch. Es ist kein npm-Build erforderlich.

## Starten (Windows / VS Code)

1. ZIP entpacken und den Ordner `gaussian-lab` in VS Code öffnen.
2. Terminal in diesem Ordner öffnen.
3. `python -m http.server 8000` ausführen (alternativ `py -m http.server 8000`).
4. In Chrome, Edge oder Firefox `http://localhost:8000` öffnen.
5. Warten, bis oben „Python bereit“ erscheint. Internet ist für die CDN-Abhängigkeiten erforderlich. WebGL2 und Hardwarebeschleunigung sind für Spark erforderlich.

Alternativ: VS Code Live Server oder ein statischer Webhost (z. B. GitHub Pages). Alle Dateien inklusive `assets/` gemeinsam veröffentlichen. Nicht direkt über `file://` öffnen. Keine serverseitige Python-Ausführung; der HTTP-Server liefert nur Dateien aus.

## Unterricht (15 Minuten)

| Aufgabe | Min. | Ziel |
|---|---:|---|
| 00 PLY-Datei lesen | 2 | Felder und Rohwerte verstehen |
| 01 Farbe & Opazität | 1 | Rot und halbe Opazität |
| 02 Form & Rotation | 2 | Skalierung [3,1,1], Rotation 45° |
| 03 Dichte reduzieren | 1 | Jeden zehnten Gaussian behalten |
| 04 Loss-Funktion | 3 | L1 unter 0.035 |
| 05 Gradient Descent | 3 | Lernraten vergleichen, Loss unter 0.035 |
| 06 Adaptive Density Control | 3 | Cloning, Splitting, Pruning aktivieren |

Vor der Stunde die Seite auf allen Geräten laden und die Beispielaufgaben ausführen. Die Laufzeit lädt NumPy beim ersten Start aus dem Internet. Schüler können Code direkt bearbeiten, per Ctrl+Enter ausführen, Hinweise und Lösungen öffnen, .py-Dateien importieren/exportieren. Jede Ausführung startet mit dem unveränderten Modell und einer frischen Python-Umgebung; Änderungen aus Aufgaben werden nicht automatisch kumuliert. Ein heruntergeladenes .py-Snippet benötigt die Labor-Variablen und Hilfsfunktionen und ist kein eigenständiges Python-Programm.

## Eigene PLY-Dateien

„PLY öffnen“ unterstützt Standard-3DGS-PLY (ASCII, little-endian oder big-endian binär) mit `vertex` als erstem Element und skalaren Eigenschaften `x y z scale_0...2 rot_0...3 opacity f_dc_0...2`. Log-Skalen, Logit-Opazität, wxyz-Quaternionen und SH0 werden dekodiert. Höhere SH-Koeffizienten werden als Eigenschaftsnamen gezeigt, aber nicht gerendert. Komprimierte oder anders kodierte PLY-Varianten und gewöhnliche Punktwolken sind nicht unterstützt. Dateien maximal 150 MB, Labor maximal 80.000 gleichmäßig ausgewählte Einträge. Datei- und Laborgröße werden getrennt angezeigt. Bei stark geordneten großen Modellen kann Sampling Details verlieren. Bei großen Koordinaten kann Spark-Packung Präzision verlieren; normalisierte, kleine Szenen eignen sich am besten.

Die mitgelieferte Datei `assets/cactus.ply` ist ein selbst erzeugtes Modell mit 16.640 anisotropen Gaussians, keine fotografisch trainierte Rekonstruktion. Erzeuge sie erneut mit `python make_sample.py` (lokal NumPy erforderlich). Für eine echte Rekonstruktion eine eigene Standard-3DGS-PLY hochladen oder die Beispieldatei ersetzen.

## Implementierung und Grenzen

- Spark 2.4.0, Three.js r180, React 18.3.1 und Pyodide 0.27.7 werden über CDNs geladen; keine Telemetrie oder Upload-Funktion implementiert. Die PLY-Daten bleiben im Browser. Die Codeausführung erfolgt in einem separaten Worker mit 20-Sekunden-Abbruch; Schüler sollten nur vertrauenswürdigen Code ausführen (Python kann über JS auf Browser-APIs zugreifen).
- 3D-Renderer: echte anisotrope Gaussian-Splats mit Spark, jedoch nur SH0 (keine blickrichtungsabhängigen höheren Farbterme). Änderungen erzeugen einen neuen SplatMesh, Kamera bleibt erhalten. Der Z-Rotationshelfer verändert die Orientierung, nicht die Position.
- Training: echte 64×64 NumPy-Renderings, L1-Bildfehler, numerische Gradienten und kurze Optimierung. Das ist keine vollständige 3DGS-Trainingspipeline, kein SfM, keine Mehransichten und kein D-SSIM. Die 2D-Dichtekontrolle nutzt bewusst vereinfachte Kriterien und verfeinert Position/Skala nach jeder Operation. Der Loss muss durch eine einzelne Dichteoperation nicht immer sinken.
- Fortschritt wird nur während der geöffneten Sitzung gespeichert. Zielprüfung ist eine didaktische Heuristik, keine sichere Prüfungssoftware. Die erste Aufgabe prüft nur Konsolenausgabe; Der Zielstatus bezieht sich auf den zuletzt ausgeführten Code; nach einer Änderung muss erneut ausgeführt werden. Die früheren Reflexionsfragen erscheinen als Fun Facts mit direkt sichtbaren Antworten.
- Lokale Tests: siehe `test_lab.py` und `test_ply.mjs`. Ein vollständiger Browser-/WebGL-Test mit geladenen CDN-Paketen muss vor der Lehrveranstaltung noch auf dem Zielgerät durchgeführt werden.

Dokumentation: https://sparkjs.dev/docs/ · https://sparkjs.dev/docs/procedural-splats/ · https://pyodide.org/en/stable/usage/webworker.html
