# Podcasts

Ein Podcast ist ein Feed im Internet, der neue Folgen bekommt. Die Box streamt die Folgen; zum Abspielen braucht sie also
Internet, außer du lädst sie herunter.

## Abonnieren

Öffne in der Bibliothek **Podcasts** und tippe auf **Podcast abonnieren**:

- **Suchen.** Mit dem Plugin *Podcast-Verzeichnisse* (nach dem Setup eingeschaltet; Einstellungen → Plugins schaltet es aus) durchsucht der Dialog Apple Podcasts,
  fyyd (ein deutsches Verzeichnis) und, mit einem kostenlosen Schlüssel, Podcast Index. Tippe einen Namen ein oder lass das
  Feld leer, um die beliebten zu sehen, und abonniere mit einem Tipp. Jedes Verzeichnis hat in den Einstellungen des
  Plugins einen Schalter; was du eintippst, geht an die eingeschalteten Verzeichnisse.
- **Per Adresse.** Kennst du die Adresse des Feeds, nimm *Per Adresse hinzufügen*.
- **ARD Sounds.** Viele Sendungen von ARD Sounds (früher ARD Audiothek) haben keinen RSS-Feed. Schalte unter Einstellungen →
  Plugins *ARD Sounds* ein; dann kannst du bei *Per Adresse hinzufügen* die Adresse der Sendungsseite einfügen (z. B.
  `https://www.ardsounds.de/sendung/…/urn:ard:show:…/`), und die Suche fragt auch ARD Sounds. Manche Folgen erlaubt die
  ARD nur zum Streamen; die lassen sich nicht auf die Box laden.

Jede Folge macht dort weiter, wo sie aufgehört hat, und gilt als gehört, sobald sie bis zum Ende gespielt wurde.

## Auf einer Karte

Spiel eine Folge ab und tippe im Player auf das Karten-Symbol, oder wähle beim Registrieren in der Kartenliste *Podcast
abspielen*. Die Karte speichert zwei Dinge:

- **Folge:** eine bestimmte, dann spielt die Karte immer diese, oder die nächste ungehörte.
- **Nach der Folge:** anhalten oder mit der nächsten neueren oder älteren Folge weitermachen.

Ohne bestimmte Folge beginnt die Karte mit der neuesten ungehörten. Steht *Nach der Folge* auf der nächsten neueren,
beginnt sie mit der ältesten ungehörten, so läuft eine Fortsetzungsgeschichte der Reihe nach. Sind alle gehört, geht es
von vorn los.

## Nach einer Folge weiterspielen

Normalerweise hält die Box am Ende einer Folge an. Soll es weitergehen, spiel eine Folge ab, tippe im Player auf **Nach
dieser Folge** und wähle, was dann kommt. Die Box merkt sich die letzte Wahl für jeden Podcast. Eine Karte bringt ihre
eigene Wahl mit, die dann gilt:

- **Nächste neuere Folge** passt zu Fortsetzungsgeschichten: Fang mit der ältesten Folge an.
- **Nächste ältere Folge** passt, wenn du mit der neuesten beginnst, wie es eine Karte ohne gewählte Folge tut.

Schon gehörte Folgen werden übersprungen; gibt es keine ungehörte mehr, hält die Box an. Stopp und der Einschlaftimer
*nach der aktuellen Folge* beenden die Wiedergabe wie gewohnt.

## Folgen herunterladen

Das Menü einer Folge hat **Auf die Box laden**. Eine heruntergeladene Folge spielt ohne Internet und macht dort weiter,
wo du sie angehalten hast. Downloads teilen sich die Platzeinstellungen unter Einstellungen → Bibliothek → Cache; ist
*Alte entfernen* an, werden bei vollem Speicher zuerst gehörte Folgen gelöscht. Wer einen Podcast abbestellt, entfernt auch
seine heruntergeladenen Folgen.

## Von und zu anderen Apps

Das Menü neben *Podcast abonnieren* importiert und exportiert eine **OPML-Datei**, das Listenformat der Podcast-Apps. Um
von AntennaPod umzuziehen, exportiere dort deine Abos (Einstellungen → Import/Export → OPML-Export) und wähle *Aus OPML-Datei
importieren*. Podcasts, denen du schon folgst, werden übersprungen.

## Einstellungen

| Einstellung | Bedeutung | Standard |
| --- | --- | --- |
| `podcasts.refresh_minutes` | einen Feed neu laden, wenn seine Folgen älter sind | 60 |
| `podcasts.max_episodes` | gespeicherte Folgen pro Podcast | 100 |
| `podcasts.rewind_sec` | so weit beim Fortsetzen zurückgehen | 10 |
