"""Bruitages de la façon 1 : (temps, son, volume). Uniquement pour ce qu'on voit."""
def sons(ch):
    m = lambda l, w, n=0: [x for x in ch["lignes"][l]["mots"] if x[0] == w][n][1]
    L = [x["t"] for x in ch["lignes"]]; rev, piz, chat = m(1, "deux") + .22, m(2, "deux") + .22, m(3, "deux") + .30
    cent, nez, g = m(3, "cent") - .12, m(5, "nez") + .33, ch["total"] - 1.15
    return [(.25, "brille", .5), (m(0, "dédoublait") + .05, "brille", .55),
            (L[1] - .04, "reveil", .30, m(1, "réveil") + .2), (m(1, "réveil") + .2, "tape", .7), (rev, "pop", .8), (rev + .05, "reveil", .38, L[2] - .05),
            (piz, "pop", .8), (piz + .02, "whoosh", .5), (chat, "pop", .8), (chat + .15, "miaou", .55), (m(3, "quatre") + .05, "pop", .7), (m(3, "quatre") + .13, "pop", .6), (m(3, "quatre") + .25, "miaou", .4),
            *[(cent + .09 * i, "pop", .55) for i in range(6)], (cent + .2, "chats", .42), (L[4], "chats", .40), (L[4] + .65, "cri", .28),
            (nez - .05, "brille", .4), (nez + .05, "pop", 1.), (m(6, "tard") + .95, "whoosh", .25), (g - .2, "whoosh", .4), (g, "pop", 1.), (g + .1, "pop", .8), (g + .12, "cri", .45)]
