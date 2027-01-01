"""Bruitages de la façon 2 : (temps, son, volume[, fin])."""
def sons(ch):
    m = lambda l, w, n=0: [x for x in ch["lignes"][l]["mots"] if x[0] == w][n][1]
    L = [x["t"] for x in ch["lignes"]]; past, chat, cam, crash, mar, lune = m(1, "dédouble") - .12, m(2, "Deux") + .25, m(3, "Deux") + .05, m(3, "camions") + .10, m(4, "Deux") + .05, m(5, "lune") + .28
    return [(0, "roule", .55, L[1] - .05), (0, "foule", .40, m(0, "C'est")), (m(0, "faute") + .12, "tape", .9), (m(0, "faute") + .12, "pop", .4),
            (L[1] + .3, "brille", .5), (past, "pop", 1.), (past + .2, "pop", .8), (past + .33, "pop", .7), (past + .42, "pop", .6), (past + .48, "pop", .5), (past + .3, "roule", .35, L[2] - .05),
            (chat, "pop", .8), (chat + .15, "miaou", .55), (m(2, "Adorable") - .05, "brille", .3),
            (L[3] - .05, "klaxon", .45), (cam, "pop", 1.), (cam + .25, "whoosh", .6), (crash, "crash", 1.), (crash + .1, "foule", .35, L[4]),
            (mar, "pop", .9), (m(4, "fois"), "grogne", .4), (L[5] - .9, "grogne", .35, L[5]),
            (lune - .45, "brille", .5), (lune, "lune", .9), (lune + .05, "pop", .7), (L[6] + .5, "oh", .5), (L[6] + 1.3, "foule", .45), (L[6] + 1.5, "lune", .6), (L[6] + 1.75, "cri", .4)]
