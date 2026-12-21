"""Calque de forme (comme les calques de forme de Photoshop) : le calque garde le tracé de la forme (points et
poignées de courbe), son remplissage et son contour, pas seulement les pixels. Changer la couleur, le contour ou son
épaisseur redessine la forme ; la déplacer, la redimensionner ou la tourner la garde nette et modifiable ; la Plume
(et l'outil Formes) peut en déplacer les points, en ajouter (clic sur le contour), en supprimer (Ctrl+clic, Suppr)
et passer un point d'angle en courbe ou l'inverse (Alt+clic).

Les formes dessinées d'un glissé (rectangle, rectangle arrondi, ellipse, étoile, polygone) gardent leurs paramètres
(`params` : genre, coins a et b, côtés, arrondi, creux, transformation) : côtés, arrondi des coins et creux de
l'étoile se changent après coup. Une fois ses points modifiés à la main, la forme devient libre (params oubliés).

Comme le calque de pinceau : le calque n'est un calque de forme que tant que son image est celle dessinée ici (même
objet) ; une gomme, un filtre, l'IA… en font un calque d'image ordinaire.

Calque SVG (genre « svg ») : la forme garde le fichier SVG lui-même (`svg`) ; params["t"] place le dessin (taille
naturelle params["l"] × params["h"]) dans l'image. Il est redessiné net à chaque déplacement, agrandissement ou rotation ;
ses tracés ne sont que son cadre (la Plume ne le modifie pas).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen, QPolygonF, QTransform

FORMAT = QImage.Format_ARGB32_Premultiplied
GENRES = ("rectangle", "arrondi", "ellipse", "ligne", "fleche", "etoile", "polygone", "points", "libre")
OUVERTS = ("ligne", "fleche")


def noms_genres() -> dict:
    from .langue import tr
    return {"rectangle": tr("Rectangle"), "arrondi": tr("Rectangle arrondi"), "ellipse": tr("Ellipse"),
            "ligne": tr("Ligne"), "fleche": tr("Flèche"), "etoile": tr("Étoile"), "polygone": tr("Polygone"),
            "points": tr("Par points"), "libre": tr("Main levée")}


# Un point du tracé : (x, y, ax, ay, bx, by) : le point, la poignée d'arrivée (a) et celle de départ (b), en px de
# l'image. Poignée = point lui-même : angle vif. Un sous-tracé : (ferme, (point, point, …)).

def _point(x, y, ax=None, ay=None, bx=None, by=None) -> tuple:
    return (float(x), float(y), float(x if ax is None else ax), float(y if ay is None else ay),
            float(x if bx is None else bx), float(y if by is None else by))


@dataclass(frozen=True, eq=False)
class Forme:
    traces: tuple = ()              # ((ferme, (point, …)), …)
    remplissage: str = "#ff000000"  # #aarrggbb ; "" : pas de remplissage
    contour: str = ""               # "" : pas de contour
    epaisseur: float = 4.0          # du contour (px)
    fleche: bool = False            # pointe de flèche au bout des tracés ouverts
    genre: str = "plume"            # d'où vient la forme (nom du calque, rien d'autre)
    rendu: QImage | None = None     # l'image du calque dessinée d'après cette forme (même objet que Calque.image)
    params: dict | None = None      # forme d'un glissé : {genre, a, b, cotes, arrondi, creux, t} (voir plus haut)
    svg: bytes | None = None        # calque SVG : le fichier (dessin vectoriel gardé tel quel)

    def avec(self, **changements) -> "Forme":
        return replace(self, rendu=None, **changements)

    # ---------------------------------------------------------- géométrie
    def transforme(self, t: QTransform) -> "Forme":
        det = t.m11() * t.m22() - t.m12() * t.m21()
        k = math.sqrt(abs(det)) or 1.0

        def m(x, y):
            q = t.map(QPointF(x, y))
            return q.x(), q.y()
        traces = tuple((ferme, tuple(m(x, y) + m(ax, ay) + m(bx, by) for (x, y, ax, ay, bx, by) in pts))
                       for ferme, pts in self.traces)
        params = self.params
        if params:                                 # la transformation s'ajoute à celle déjà retenue
            params = dict(params, t=_vers_liste(_depuis_liste(params.get("t")) * t))
        return replace(self, rendu=None, traces=traces, epaisseur=max(0.5, self.epaisseur * k), params=params)

    def deplace(self, dx: float, dy: float) -> "Forme":
        return self.transforme(QTransform.fromTranslate(dx, dy))

    def chemin(self) -> QPainterPath:
        ch = QPainterPath()
        ch.setFillRule(Qt.WindingFill)
        for ferme, pts in self.traces:
            if not pts:
                continue
            ch.moveTo(pts[0][0], pts[0][1])
            suite = list(pts[1:]) + ([pts[0]] if ferme and len(pts) > 1 else [])
            prec = pts[0]
            for p in suite:
                if (prec[4], prec[5]) == (prec[0], prec[1]) and (p[2], p[3]) == (p[0], p[1]):
                    ch.lineTo(p[0], p[1])
                else:
                    ch.cubicTo(prec[4], prec[5], p[2], p[3], p[0], p[1])
                prec = p
            if ferme:
                ch.closeSubpath()
        return ch

    def ouverts(self) -> bool:
        return any(not ferme for ferme, _pts in self.traces)

    # ---------------------------------------------------------- fichier
    def vers_dict(self) -> dict:
        d = {"traces": [{"f": ferme, "p": [[round(v, 2) for v in p] for p in pts]} for ferme, pts in self.traces],
             "remplissage": self.remplissage, "contour": self.contour, "epaisseur": self.epaisseur,
             "fleche": self.fleche, "genre": self.genre}
        if self.params:
            d["params"] = self.params
        if self.svg:
            import base64
            d["svg"] = base64.b64encode(self.svg).decode("ascii")
        return d

    @classmethod
    def depuis_dict(cls, d: dict) -> "Forme":
        traces = tuple((bool(t.get("f")), tuple(_point(*p[:6]) for p in t.get("p", []) if len(p) >= 6))
                       for t in d.get("traces", []))
        return cls(traces=traces, remplissage=str(d.get("remplissage", "")), contour=str(d.get("contour", "")),
                   epaisseur=float(d.get("epaisseur", 4)), fleche=bool(d.get("fleche", False)),
                   genre=str(d.get("genre", "plume")),
                   params=d["params"] if isinstance(d.get("params"), dict) else None,
                   svg=_svg_depuis(d.get("svg")))


def _svg_depuis(v) -> bytes | None:
    if not v:
        return None
    import base64
    try:
        return base64.b64decode(v)
    except ValueError:
        return None


def _depuis_liste(v) -> QTransform:
    return QTransform(*v[:4], 0, 0) * QTransform.fromTranslate(v[4], v[5]) if v and len(v) == 6 else QTransform()


def _vers_liste(t: QTransform) -> list:
    return [t.m11(), t.m12(), t.m21(), t.m22(), t.dx(), t.dy()]


def valide(c) -> Forme | None:
    """La forme du calque, s'il est encore un calque de forme (son image n'a pas été changée autrement)."""
    f = getattr(c, "forme", None)
    return f if f is not None and f.rendu is not None and f.rendu is c.image else None


# ---------------------------------------------------------------- construction
def traces_depuis_chemin(ch: QPainterPath) -> tuple:
    """QPainterPath (lignes et courbes) -> sous-tracés de points avec poignées."""
    traces = []
    pts: list = []
    i, n = 0, ch.elementCount()

    def finir():
        if not pts:
            return
        ferme = len(pts) > 2 and abs(pts[0][0] - pts[-1][0]) < 1e-6 and abs(pts[0][1] - pts[-1][1]) < 1e-6
        if ferme:                                  # dernier point = premier : on fusionne leurs poignées
            der = pts.pop()
            x, y, _ax, _ay, bx, by = pts[0]
            pts[0] = (x, y, der[2], der[3], bx, by)
        traces.append((ferme, tuple(pts)))

    while i < n:
        e = ch.elementAt(i)
        if e.isMoveTo():
            finir()
            pts = [_point(e.x, e.y)]
            i += 1
        elif e.isLineTo():
            pts.append(_point(e.x, e.y))
            i += 1
        else:                                      # courbe : 2 poignées puis le point
            c1, c2, fin = e, ch.elementAt(i + 1), ch.elementAt(i + 2)
            x, y, ax, ay, _bx, _by = pts[-1]
            pts[-1] = (x, y, ax, ay, c1.x, c1.y)
            pts.append(_point(fin.x, fin.y, c2.x, c2.y))
            i += 3
    finir()
    return tuple(traces)


ARRONDI, CREUX = 18, 45           # % par défaut : rayon des coins (part du petit côté), creux de l'étoile
PARAMETRES = {"arrondi": ("arrondi",), "etoile": ("cotes", "creux"), "polygone": ("cotes",)}


def chemin_genre(genre: str, a: QPointF, b: QPointF, cotes: int = 5, arrondi: float = ARRONDI,
                 creux: float = CREUX) -> QPainterPath:
    """arrondi : rayon des coins en % du petit côté (0 à 50) ; creux : rayon intérieur de l'étoile en %."""
    r = QRectF(a, b).normalized()
    ch = QPainterPath()
    if genre == "rectangle":
        ch.addRect(r)
    elif genre == "arrondi":
        k = min(r.width(), r.height()) * max(0.0, min(50.0, arrondi)) / 100
        if k > 0:
            ch.addRoundedRect(r, k, k)
        else:
            ch.addRect(r)
    elif genre == "ellipse":
        ch.addEllipse(r)
    elif genre in ("etoile", "polygone"):
        c, rx, ry = r.center(), r.width() / 2, r.height() / 2
        n = max(3, cotes)
        sommets = n * 2 if genre == "etoile" else n
        poly = QPolygonF()
        for i in range(sommets):
            ang = -math.pi / 2 + i * 2 * math.pi / sommets
            k = max(5.0, min(95.0, creux)) / 100 if genre == "etoile" and i % 2 else 1.0
            poly.append(QPointF(c.x() + math.cos(ang) * rx * k, c.y() + math.sin(ang) * ry * k))
        ch.addPolygon(poly)
        ch.closeSubpath()
    else:                                          # ligne, flèche
        ch.moveTo(a)
        ch.lineTo(b)
    return ch


def params_genre(genre: str, a: QPointF, b: QPointF, cotes: int = 5, arrondi: float = ARRONDI,
                 creux: float = CREUX) -> dict | None:
    """Paramètres gardés d'une forme dessinée d'un glissé (None : ligne, flèche, points, main levée)."""
    if genre not in ("rectangle", "arrondi", "ellipse", "etoile", "polygone"):
        return None
    return {"genre": genre, "a": [a.x(), a.y()], "b": [b.x(), b.y()], "cotes": int(cotes), "arrondi": float(arrondi),
            "creux": float(creux), "t": [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]}


def avec_parametres(f: Forme, **changements) -> Forme:
    """La forme redessinée avec d'autres paramètres (cotes, arrondi, creux), à la même place."""
    if not f.params:
        return f
    if f.svg:
        return f
    p = dict(f.params, **changements)
    ch = chemin_genre(p["genre"], QPointF(*p["a"]), QPointF(*p["b"]), int(p.get("cotes", 5)),
                      float(p.get("arrondi", ARRONDI)), float(p.get("creux", CREUX)))
    ch = _depuis_liste(p.get("t")).map(ch)
    return replace(f, rendu=None, traces=traces_depuis_chemin(ch), params=p)


def depuis_genre(genre: str, a: QPointF, b: QPointF, couleur: QColor, remplir: bool, epaisseur: float,
                 cotes: int = 5, contour: QColor | None = None) -> Forme:
    """La forme dessinée d'un glissé de a à b. Ligne et flèche : un trait (contour) de la couleur choisie."""
    traces = traces_depuis_chemin(chemin_genre(genre, a, b, cotes))
    nom = couleur.name(QColor.HexArgb)
    if genre in OUVERTS:
        return Forme(traces, "", nom, max(1.0, epaisseur), genre == "fleche", genre)
    trait = contour.name(QColor.HexArgb) if contour is not None else ("" if remplir else nom)
    return Forme(traces, nom if remplir else "", trait, max(1.0, epaisseur), False, genre)


def depuis_points(points: list, genre: str = "points") -> Forme | None:
    """Forme fermée passant par ces points (QPointF), dans l'ordre ; moins de 3 points différents : None."""
    pts = []
    for q in points:
        if not pts or math.hypot(q.x() - pts[-1][0], q.y() - pts[-1][1]) > 0.5:
            pts.append(_point(q.x(), q.y()))
    if len(pts) > 2 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= 0.5:
        pts.pop()
    return Forme(((True, tuple(pts)),), genre=genre) if len(pts) >= 3 else None


def simplifier(points: list, ecart: float) -> list:
    """Tracé à main levée allégé : les points inutiles (à moins de `ecart` px de la ligne) partent."""
    import cv2
    import numpy as np
    if len(points) < 4:
        return points
    a = np.array([[q.x(), q.y()] for q in points], np.float32).reshape(-1, 1, 2)
    return [QPointF(float(x), float(y)) for x, y in cv2.approxPolyDP(a, max(0.1, ecart), True).reshape(-1, 2)]


# ---------------------------------------------------------------- rendu
def _pointe(a: QPointF, b: QPointF, epaisseur: float) -> QPolygonF:
    t = max(12.0, epaisseur * 3.5)
    ang = math.atan2(b.y() - a.y(), b.x() - a.x())
    g, d = ang + math.radians(150), ang - math.radians(150)
    return QPolygonF([b, b + QPointF(math.cos(g), math.sin(g)) * t, b + QPointF(math.cos(d), math.sin(d)) * t])


_rendeurs: dict = {}


def _rendeur_svg(donnees: bytes):
    from PySide6.QtCore import QByteArray
    from PySide6.QtSvg import QSvgRenderer
    r = _rendeurs.get(donnees)
    if r is None:
        if len(_rendeurs) > 16:
            _rendeurs.clear()
        r = QSvgRenderer(QByteArray(donnees))
        _rendeurs[donnees] = r
    return r


def dessiner_svg(p: QPainter, f: Forme):
    r = _rendeur_svg(f.svg)
    if not r.isValid() or not f.params:
        return
    p.save()
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    p.setTransform(_depuis_liste(f.params.get("t")), True)
    r.render(p, QRectF(0, 0, float(f.params.get("l", 1)), float(f.params.get("h", 1))))
    p.restore()


def depuis_svg(donnees: bytes, x: float, y: float, largeur: float, hauteur: float) -> Forme:
    """Calque SVG : le dessin posé dans le rectangle (x, y, largeur, hauteur) de l'image."""
    from PySide6.QtCore import QByteArray
    from PySide6.QtSvg import QSvgRenderer
    r = QSvgRenderer(QByteArray(donnees))
    if not r.isValid():
        raise ValueError("SVG")
    s = r.defaultSize()
    l, h = float(s.width()), float(s.height())
    if l <= 0 or h <= 0:
        b = r.viewBoxF()
        l, h = b.width() or 100.0, b.height() or 100.0
    t = QTransform.fromScale(largeur / l, hauteur / h) * QTransform.fromTranslate(x, y)
    cadre = QPainterPath()
    cadre.addRect(QRectF(0, 0, l, h))
    return Forme(traces_depuis_chemin(t.map(cadre)), "", "", 1.0, False, "svg",
                 params={"genre": "svg", "l": l, "h": h, "t": _vers_liste(t)}, svg=bytes(donnees))


def dessiner(p: QPainter, f: Forme):
    """La forme sur un peintre déjà placé (image du calque ou aperçu)."""
    if f.svg:
        dessiner_svg(p, f)
        return
    p.setRenderHint(QPainter.Antialiasing)
    ch = f.chemin()
    if f.remplissage:
        p.fillPath(ch, QColor(f.remplissage))
    if f.contour and f.epaisseur > 0:
        couleur = QColor(f.contour)
        ouvert = f.ouverts()
        trace = ch
        if f.fleche:                           # le trait s'arrête avant la pointe, pour qu'elle reste fine
            trace = QPainterPath()
            for ferme, pts in f.traces:
                sous = Forme(((ferme, pts),)).chemin()
                if not ferme and len(pts) >= 2:
                    t = max(12.0, f.epaisseur * 3.5) * 0.8
                    long = sous.length()
                    if long > t:
                        fin = sous.percentAtLength(long - t)
                        coupe = QPainterPath()
                        coupe.moveTo(sous.pointAtPercent(0))
                        for i in range(1, 41):
                            coupe.lineTo(sous.pointAtPercent(fin * i / 40))
                        sous = coupe
                trace.addPath(sous)
        p.setPen(QPen(couleur, f.epaisseur, Qt.SolidLine, Qt.RoundCap if ouvert else Qt.SquareCap,
                      Qt.RoundJoin if ouvert else Qt.MiterJoin))
        p.setBrush(Qt.NoBrush)
        p.drawPath(trace)
        if f.fleche:
            p.setPen(Qt.NoPen)
            p.setBrush(couleur)
            for ferme, pts in f.traces:
                if not ferme and len(pts) >= 2:
                    sous = Forme(((ferme, pts),)).chemin()
                    long = sous.length()
                    avant = sous.pointAtPercent(sous.percentAtLength(max(0.0, long - 2)))
                    fin = QPointF(pts[-1][0], pts[-1][1])
                    p.drawPolygon(_pointe(avant, fin, f.epaisseur))


def rendre(f: Forme, W: int, H: int) -> QImage:
    img = QImage(W, H, FORMAT)
    img.fill(Qt.transparent)
    p = QPainter(img)
    dessiner(p, f)
    p.end()
    return img


def calque(c, f: Forme, W: int, H: int):
    """Le calque c devenu (ou resté) calque de forme f, redessiné sur W × H."""
    img = rendre(f, W, H)
    return replace(c, image=img, forme=replace(f, rendu=img), texte=None, hors=None, pinceau=None)


# ---------------------------------------------------------------- édition des points (Plume)
def deplacer_point(f: Forme, i: int, j: int, quoi: str, x: float, y: float, symetrique: bool = True) -> Forme:
    """Point j du sous-tracé i : quoi = "p" (le point et ses poignées), "a" ou "b" (une poignée ; l'autre suit en
    miroir si `symetrique` et si elle n'était pas un angle vif)."""
    if f.svg:                                   # calque SVG : son cadre ne se modifie pas point par point
        return f
    traces = [list(t) for t in f.traces]
    ferme, pts = traces[i]
    pts = list(pts)
    px, py, ax, ay, bx, by = pts[j]
    if quoi == "p":
        dx, dy = x - px, y - py
        pts[j] = (x, y, ax + dx, ay + dy, bx + dx, by + dy)
    elif quoi == "a":
        if symetrique and (bx, by) != (px, py):
            bx, by = 2 * px - x, 2 * py - y
        pts[j] = (px, py, x, y, bx, by)
    else:
        if symetrique and (ax, ay) != (px, py):
            ax, ay = 2 * px - x, 2 * py - y
        pts[j] = (px, py, ax, ay, x, y)
    traces[i] = (ferme, tuple(pts))
    return replace(f, rendu=None, traces=tuple(tuple(t) for t in traces), params=None)


def _bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def _segments(f: Forme):
    """(i, j, p0, p1, p2, p3) : segment du point j au suivant dans le sous-tracé i (courbe de Bézier)."""
    for i, (ferme, pts) in enumerate(f.traces):
        n = len(pts)
        for j in range(n if ferme and n > 1 else n - 1):
            a, b = pts[j], pts[(j + 1) % n]
            yield i, j, (a[0], a[1]), (a[4], a[5]), (b[2], b[3]), (b[0], b[1])


def point_sur_contour(f: Forme, x: float, y: float, tolerance: float):
    """(i, j, t) : le contour passe à moins de `tolerance` px de (x, y), sur le segment j du sous-tracé i, à t."""
    mieux = None
    for i, j, p0, p1, p2, p3 in _segments(f):
        for k in range(1, 60):
            t = k / 60
            qx, qy = _bezier(p0, p1, p2, p3, t)
            d = math.hypot(qx - x, qy - y)
            if d <= tolerance and (mieux is None or d < mieux[0]):
                mieux = (d, i, j, t)
    return None if mieux is None else mieux[1:]


def inserer_point(f: Forme, i: int, j: int, t: float) -> tuple[Forme, int]:
    """Nouveau point sur le segment j du sous-tracé i, à t (courbe coupée sans changer de forme). -> (forme, index)."""
    if f.svg:
        return f, j
    ferme, pts = f.traces[i]
    pts = list(pts)
    n = len(pts)
    a, b = pts[j], pts[(j + 1) % n]
    p0, p1, p2, p3 = (a[0], a[1]), (a[4], a[5]), (b[2], b[3]), (b[0], b[1])
    lin = lambda u, v: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t)
    q0, q1, q2 = lin(p0, p1), lin(p1, p2), lin(p2, p3)          # de Casteljau
    r0, r1 = lin(q0, q1), lin(q1, q2)
    m = lin(r0, r1)
    droit = p1 == p0 and p2 == p3
    pts[j] = a if droit else (a[0], a[1], a[2], a[3], q0[0], q0[1])
    nb = b if droit else (b[0], b[1], q2[0], q2[1], b[4], b[5])
    nouveau = _point(m[0], m[1]) if droit else _point(m[0], m[1], r0[0], r0[1], r1[0], r1[1])
    pts.insert(j + 1, nouveau)
    pts[(j + 2) % len(pts)] = nb
    traces = list(f.traces)
    traces[i] = (ferme, tuple(pts))
    return replace(f, rendu=None, traces=tuple(traces), params=None), j + 1


def supprimer_point(f: Forme, i: int, j: int) -> Forme | None:
    """Le point j du sous-tracé i enlevé. None : il ne resterait plus assez de points (la forme est à effacer)."""
    if f.svg:
        return f
    traces = list(f.traces)
    ferme, pts = traces[i]
    pts = list(pts)
    del pts[j]
    if len(pts) < (3 if ferme else 2):
        del traces[i]
    else:
        traces[i] = (ferme, tuple(pts))
    if not traces:
        return None
    return replace(f, rendu=None, traces=tuple(traces), params=None)


def convertir_point(f: Forme, i: int, j: int) -> Forme:
    """Point en courbe -> angle vif (poignées rentrées) ; angle -> courbe douce (poignées vers ses voisins)."""
    if f.svg:                                   # calque SVG : son cadre ne se modifie pas point par point
        return f
    traces = list(f.traces)
    ferme, pts = traces[i]
    pts = list(pts)
    x, y, ax, ay, bx, by = pts[j]
    if (ax, ay) != (x, y) or (bx, by) != (x, y):
        pts[j] = _point(x, y)
    else:
        n = len(pts)
        prec = pts[j - 1] if (j > 0 or ferme) else None
        suiv = pts[(j + 1) % n] if (j < n - 1 or ferme) else None
        if prec is None and suiv is None:
            return f
        px, py = (prec[0], prec[1]) if prec is not None else (2 * x - suiv[0], 2 * y - suiv[1])
        sx, sy = (suiv[0], suiv[1]) if suiv is not None else (2 * x - px, 2 * y - py)
        dx, dy = (sx - px) / 6, (sy - py) / 6                     # tangente : de voisin à voisin
        pts[j] = _point(x, y, x - dx, y - dy, x + dx, y + dy)
    traces[i] = (ferme, tuple(pts))
    return replace(f, rendu=None, traces=tuple(traces), params=None)
