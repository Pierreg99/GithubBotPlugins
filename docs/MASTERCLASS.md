# Plugin workshop · DE / EN

## 1 · Triage

**DE** Starte die beiden Beispiele aus der README. Ändere in einer Kopie des Issues die Labels zu `[{"name":"BUG"}]`. Die Ausgabe enthält nur noch `needs-info`. Setze im PR die Anzahl der hinzugefügten Zeilen auf 479. Zusammen mit 20 Löschungen entfällt der Größenvorschlag.

**EN** Run both README examples. Copy the issue and set labels to `[{"name":"BUG"}]`. Only `needs-info` remains. Change PR additions to 479. With 20 deletions the change now falls below the large threshold.

## 2 · Python SDK

**DE** Ergänze eine lokale Regel für Übersetzungen. Der Titel liegt bereits in Kleinschreibung vor. Eigene Regeln laufen als vertrauenswürdiger Python-Code mit den Rechten des Prozesses.

**EN** Add a translation rule using the case-folded title. Custom callbacks execute with full process privileges. Review their code and keep reasons free of user data.

```python
from pathlib import Path
from botplugins import DEFAULTS, Rule, parse, plan

event = parse(Path("examples/issue.json").read_bytes())
event["issue"]["title"] = "i18n: German translation"
translation = Rule("i18n", "translation", "Translation marker",
                   lambda ctx: ctx.title.startswith("i18n:"))
report = plan("issues", event, "demo/project", rules=DEFAULTS + (translation,))
assert [p["label"] for p in report["proposals"]] == ["needs-info", "translation"]
```

## 3 · Regression

**DE** Prüfe mit `python3 -m unittest discover -s tests -v` die Grenzfälle. Ein verändertes Byte muss die Signaturprüfung scheitern lassen. Ein Entwurf darf keinen Review-Vorschlag erzeugen.

**EN** Run the same suite after every rule change. Check the signature rejection and draft cases. Add one matching example and one counterexample for each new rule. Review the [contract](CONTRACT.md) before connecting an event source.

## 4 · Engineering catalog

**DE** Verwende `botplugins.catalog.preview("engineering", event, payload, repo)` mit vertrauenswürdig gewähltem Profil. Ein Titel mit `ci:` erzeugt einen CI-Label-Vorschlag; das klassische Profil bleibt unverändert.

**EN** Select the engineering profile in trusted configuration, not from an incoming event. Compare its CI label suggestion with the unchanged classic profile.

## 5 · App and Actions Studio

**DE** Generiere ein privates Manifest mit `python3 -m botplugins.appforge --help` und ein Workflow-Template mit `python3 -m botplugins.actions_studio`. Prüfe Berechtigungen und unveränderliche Action-Referenzen vor jeder Verwendung.

**EN** Generate a private app manifest and a workflow template. Review permissions and pinned action references before installing anything. Neither command makes network requests.

## 6 · Local webhook lab

**DE** Starte das [lokale Studio](WAVE-02.md#run-locally), öffne den Katalog und führe die Tests aus. Prüfe, dass falsche Signaturen mit 403 und zu große Bodies mit 413 abgewiesen werden. Kein öffentliches Hosting.

**EN** Start the loopback Studio, inspect the catalog, and run tests. Verify signature rejection, oversized requests and duplicate body handling. Production ingress needs a separate security review and durable replay protection.
