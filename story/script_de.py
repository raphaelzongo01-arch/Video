# Une entrée par scène : (id_scène, texte dit). *mot* = mot clé coloré dans les sous-titres.
LINES = [
    ("hook", "Wenn im Nachtzug die *Zombie-Apokalypse* ausbricht, gibt es nur eine Regel:"),
    ("rule", "Bleib nie im *letzten Wagen*."),
    ("jonas", "Das ist *Jonas*, Zugbegleiter. Und das ist *Krümel*, sein Frettchen. Krümel riecht Ärger, bevor er passiert."),
    ("station", "Zwei Uhr nachts, letzter Halt vor den Bergen. Ein Mann steigt ein. Seine Hand *blutet*."),
    ("wagon9", "Zehn Minuten später ist *Wagen neun* still. Viel zu still."),
    ("hiss", "Krümel *faucht*. Jonas weiß sofort, was zu tun ist."),
    ("plan", "Zwischen Wagen acht und neun gibt es eine *Kupplung*. Wer sie löst, teilt den Zug in *zwei Hälften*."),
    ("crowd", "Er schickt alle nach vorne. *Zweihundert* Menschen. Dann geht er *allein* zurück."),
    ("door", "Das Licht flackert. Etwas *kratzt* an der Tür."),
    ("uncouple", "Ein Griff. Ein Ruck. Wagen neun rollt davon, in die *Dunkelheit*."),
    ("relief", "Geschafft. Denkt er."),
    ("behind", "Denn das Kratzen hat nicht aufgehört. Es kommt jetzt von *hinter ihm*."),
    ("end", "Teil zwei kommt bald."),
]
TEXT = " ".join(t.replace("*", "") for _, t in LINES)
if __name__ == "__main__":
    print(len(TEXT)); print(TEXT)
