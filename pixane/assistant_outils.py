"""Outils du pilote par assistant IA (voir assistant.py) et panneau « Changements de l'assistant » : chaque changement
est dans l'historique (Ctrl+Z) et listé dans le panneau, où l'on peut tout garder ou tout refuser (retour au point de
restauration pris avant le premier changement de l'assistant).

Les outils passent par les mêmes fonctions que les menus : réglages, filtres, taille, rotations, sélection, calques et
les outils IA sans fenêtre (sujet, arrière-plan, Upscale, bruit) par le moteur des Actions (une étape d'Annuler
chacun) ; Effacer et Récupérer le fond ouvrent la fenêtre des propositions : l'utilisateur choisit lui-même."""
from __future__ import annotations

import json
import time
from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import QBuffer, QEventLoop, QIODevice, QRect, Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QImage
from PySide6.QtWidgets import (QApplication, QDockWidget, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
                               QMessageBox, QPushButton, QVBoxLayout, QWidget)

from . import assistant, calque_forme, calque_pinceau
from .assistant import Outil, Reponse
from .assistant_calques import CHOIX, TEXTE, Echec as _Echec, OutilsCalques, outils_calques
from .composition import MODES as MODES_FUSION
from .langue import tr

INSTRUCTIONS = (
    "You are controlling Pixane Photo, a photo editor open on the user's computer. Call read_state first (image size, "
    "layers, selection), view_image to look at the picture, and again after changes. Coordinates are in pixels of the "
    "image, from the top-left corner. Adjustments and filters apply to the chosen layer, inside the selection if there "
    "is one. Every change is in the editor's undo history (Ctrl+Z) and listed in the panel \"Changements de "
    "l'assistant\" where the user can keep or refuse them all. Files must be given as full Windows paths. Erasing an "
    "object (ai_erase, ai_remove_object) needs a selection around it, a little larger than the object. The AI tools "
    "that make proposals (ai_erase, ai_remove_object, ai_fill, ai_outpaint, ai_edit, ai_colorize, ai_sharpen, "
    "ai_remove_people) return a picture of all the proposals: compare them, check the best ones with view_proposal "
    "(region at 100 %), then pick_proposal, more_proposals (new ones, or variants of one), mix_proposals (the good "
    "parts of several) or cancel_proposals. "
    "WAY OF WORKING: always use Pixane Photo's own tools first and check the result with view_image (region at "
    "100 %). Only if it is still not clean enough after more proposals or variants, you may do better with your own "
    "means on this computer (for example a Python script), save the result as a PNG file and bring it back with "
    "import_layer, so that it stays in the undo history; tell the user what you did and why. Never change the "
    "user's original files. Most tools act on one layer (index from read_state, default the chosen "
    "layer): transform_layer resizes and places a layer without changing the image size, canvas_size changes the "
    "image size without stretching. Use view_image with region to check details at 100 %. Answer the user in their "
    "language.")


def _s(t: str) -> dict:
    return {"type": "string", "description": t}


def _n(t: str) -> dict:
    return {"type": "number", "description": t}


def _i(t: str) -> dict:
    return {"type": "integer", "description": t}


def _b(t: str) -> dict:
    return {"type": "boolean", "description": t}


def _schema(props: dict, requis: list | None = None) -> dict:
    s = {"type": "object", "properties": props}
    if requis:
        s["required"] = requis
    return s


def _png(img: QImage) -> bytes:
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return bytes(buf.data().data())


# noms anglais des paramètres (les clés des réglages et filtres sont en français)
ANGLAIS = {"amount": "quantite", "size": "taille", "radius": "rayon", "strength": "force", "color": "couleur",
           "colour": "couleur", "tones": "tons", "threshold": "seuil", "width": "largeur", "softness": "douceur",
           "round": "rond", "details": "details", "highlights": "reflets", "method": "zoom", "distance": "distance",
           "angle": "angle", "distortion": "deformation", "vignetting": "vignetage", "fringes": "franges"}


class PiloteAssistant(OutilsCalques):
    """Rattaché à la fenêtre (fenetre.assistant). Le serveur ne tourne que si la case des Préférences est cochée."""

    def __init__(self, fenetre):
        self.f = fenetre
        self.serveur: assistant.Serveur | None = None
        self.session = False                       # point de restauration pris, changements en attente
        self.point = None                          # (pile d'annulation, index) avant le premier changement
        self.outils = self._outils()
        self._panneau()
        # pastille « Assistant IA » de la barre d'état (comme Pixane Video)
        self.client = ""                           # nom de l'assistant connecté
        self.probleme = ""
        self.heure_connexion = self.heure_action = ""
        self.attente = 0.0                         # « Ouvrir Claude Code » : orange jusqu'à la connexion (90 s au plus)
        self.pastille = QLabel()
        self.pastille.setObjectName("pastille_etat")
        fenetre.statusBar().insertPermanentWidget(0, self.pastille)
        self.maj_pastille()

    # ------------------------------------------------------------------ marche
    def actif(self) -> bool:
        return self.f.reglages.value(assistant.CLE, False, type=bool)

    def mettre_a_jour(self):
        """Démarre ou arrête le serveur selon la case des Préférences."""
        from . import journal_bord
        journal_bord.info("assistant : " + ("activé" if self.actif() else "désactivé (Préférences > IA)"),
                          "Assistant")
        if not self.actif():
            if self.serveur is not None:
                self.serveur.arreter()
            self.maj_pastille()
            return
        if self.serveur is None:
            self.serveur = assistant.Serveur(self.f, self.outils, self.executer, INSTRUCTIONS)
            self.serveur.connecte.connect(self._connecte)
            self.serveur.presence.connect(self._presence)
            self.serveur.refuse.connect(self._refuse)
            self.serveur.avancement = self.avancement
        self.probleme = ""
        if not self.serveur.demarrer():
            self.probleme = tr("L'assistant IA ne peut pas être branché : aucun port libre sur cet ordinateur.")
            self.f.statusBar().showMessage(self.probleme, 8000)
        self.maj_pastille()

    # ------------------------------------------------------------------ pastille de la barre d'état
    def _connecte(self, client: str):
        self.client = assistant.nom_client(client)
        self.heure_connexion = time.strftime("%H:%M")
        self.f.statusBar().showMessage(tr("Un assistant IA est connecté à Pixane Photo ({client}).",
                                          client=self.client), 8000)
        self.maj_pastille()

    def _presence(self, n: int):
        if n > 0:
            self.probleme = ""
            self.heure_connexion = self.heure_connexion or time.strftime("%H:%M")
        else:
            self.heure_connexion = ""              # la prochaine connexion aura sa propre heure
        self.maj_pastille()

    def _refuse(self):
        self.probleme = tr("Une demande a été refusée (clé fausse) : relancez l'assistant.")
        self.maj_pastille()

    def maj_pastille(self):
        from . import pastille
        p, c = self.pastille, self.f.couleurs
        p.setVisible(self.actif())
        if not self.actif():
            return
        present = self.serveur is not None and self.serveur.presents() > 0
        if present:
            self.attente = 0.0
        if self.probleme and not present:
            p.setText(tr("Assistant IA : problème"))
            p.setToolTip(self.probleme)
            pastille.colorer(p, pastille.ROUGE, c)
        elif present:
            p.setText(tr("Assistant IA connecté : {client}", client=self.client or tr("assistant")))
            heures = [tr("Connecté à {heure}.", heure=self.heure_connexion)] if self.heure_connexion else []
            if self.heure_action:
                heures.append(tr("Dernière action à {heure}.", heure=self.heure_action))
            p.setToolTip(" ".join(heures) + "\n" + tr("Ses changements sont dans le panneau « Changements de "
                                                      "l'assistant » (Garder / Tout refuser)."))
            pastille.colorer(p, pastille.VERT, c)
        elif self.attente and time.monotonic() - self.attente < 90:
            p.setText(tr("Assistant IA : connexion…"))
            p.setToolTip(tr("Claude Code démarre et se branche à Pixane Photo."))
            pastille.colorer(p, pastille.ORANGE, c, clignote=True)
        else:
            p.setText(tr("Assistant IA : non connecté"))
            p.setToolTip(tr("Pixane Photo est prêt à être piloté : ouvrez Claude Code (menu IA) ou votre assistant. Un "
                            "assistant déjà ouvert se rebranche à sa prochaine demande."))
            pastille.colorer(p, pastille.GRIS, c)

    def ouvrir_claude_code(self):
        """IA > Ouvrir Claude Code : coche la case (elle reste modifiable) et ouvre Claude Code déjà branché."""
        f = self.f
        if not self.actif():
            f.reglages.setValue(assistant.CLE, True)
            self.mettre_a_jour()
        ok, message, _pid = assistant.ouvrir_claude_code(assistant.dossier_claude_code(f.reglages))
        if ok:
            self.attente = time.monotonic()
            self.maj_pastille()
            QTimer.singleShot(91000, f, self.maj_pastille)        # plus orange après 90 s
            f.statusBar().showMessage(tr("Claude Code s'ouvre, déjà branché à Pixane Photo : décrivez-lui la retouche "
                                         "voulue."), 10000)
            return
        boite = QMessageBox(QMessageBox.Warning, tr("Ouvrir Claude Code"), message, QMessageBox.Close, f)
        page = None
        if not assistant.trouver_claude_code():
            boite.setInformativeText(tr("Claude Code est l'assistant IA d'Anthropic (compte Claude nécessaire). Après son "
                                        "installation, revenez ici : rien d'autre à régler."))
            page = boite.addButton(tr("Page d'installation de Claude Code"), QMessageBox.ActionRole)
        boite.exec()
        if page is not None and boite.clickedButton() is page:
            QDesktopServices.openUrl(QUrl("https://claude.com/claude-code"))

    def arreter(self):
        if self.serveur is not None:
            self.serveur.arreter()

    # ------------------------------------------------------------------ panneau des changements
    def _panneau(self):
        f = self.f
        self.dock = QDockWidget(tr("Changements de l'assistant"), f)
        self.dock.setObjectName("dock_assistant")
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(6, 6, 6, 6)
        self.etat = QLabel()
        self.etat.setWordWrap(True)
        self.etat.setObjectName("discret")
        self.liste = QListWidget()
        self.b_garder = QPushButton(tr("Garder"))
        self.b_garder.setToolTip(tr("Garder les changements de l'assistant (ils restent dans Annuler)"))
        self.b_refuser = QPushButton(tr("Tout refuser"))
        self.b_refuser.setToolTip(tr("Remettre l'image comme avant le premier changement de l'assistant"))
        rang = QHBoxLayout()
        rang.addWidget(self.b_garder)
        rang.addWidget(self.b_refuser)
        rang.addStretch(1)
        lay.addWidget(self.etat)
        lay.addWidget(self.liste, 1)
        lay.addLayout(rang)
        self.dock.setWidget(w)
        f.addDockWidget(Qt.RightDockWidgetArea, self.dock)
        self.dock.hide()
        self.b_garder.clicked.connect(self._finir)
        self.b_refuser.clicked.connect(self.tout_refuser)
        self._finir()

    def _finir(self):
        self.session = False
        self.point = None
        self.liste.clear()
        self.b_garder.setEnabled(False)
        self.b_refuser.setEnabled(False)
        self.etat.setText(tr("Aucun changement en attente. Le prochain changement de l'assistant prendra un nouveau "
                             "point de restauration."))

    def tout_refuser(self):
        if self.point is not None:
            pile, index = self.point
            if pile is not None and 0 <= index <= pile.count():
                pile.setIndex(index)              # (Ctrl+Y retrouve les changements)
            self.f.statusBar().showMessage(tr("Image remise comme avant l'assistant (Ctrl+Y pour retrouver ses "
                                              "changements)."), 8000)
        self._finir()

    # ------------------------------------------------------------------ exécution
    def executer(self, nom: str, args: dict) -> Reponse:
        outil = next((o for o in self.outils if o.nom == nom), None)
        if outil is None:
            return Reponse(f"Unknown tool: {nom}", True)
        f = self.f
        self._dernier_outil = time.monotonic()
        if nom != "reload_image":
            self._reporter_question()
        self.heure_action = time.strftime("%H:%M")
        self.maj_pastille()
        if outil.modifie and f.doc and f.canevas.transfo is not None:
            # Ctrl+T pas encore validé par l'utilisateur : son aperçu n'est que des pixels. Il est validé avant
            # (une étape à part dans Annuler, qui n'est pas à l'assistant) ; pour Annuler, il est abandonné.
            if nom in ("undo", "redo"):
                f._annuler_transfo()
            else:
                f._valider_transfo()
        pile = f.historique if f.doc else None
        avant = (pile, pile.index()) if pile is not None else None
        self._avant_force = None
        try:
            ouvert = f.choix_ouvert
            if outil.modifie and nom != "pick_proposal" and ouvert is not None and not getattr(ouvert, "_ferme", True):
                raise _Echec("A proposals window is already open in Pixane Photo: pick_proposal, more_proposals or "
                             "cancel_proposals first.")
            r = getattr(self, "_" + nom)(args)
        except _Echec as e:
            r = Reponse(str(e), True)
        except (TypeError, ValueError, KeyError) as e:
            r = Reponse(f"Wrong arguments for {nom}: {e}", True)
        if self._avant_force is not None:         # changement fait dans une autre image (copy_layer_to)
            avant, self._avant_force = self._avant_force, None
        pile_apres = f.historique if f.doc else None
        if outil.modifie and pile_apres is not None and (avant is None or avant[0] is not pile_apres
                                                          or pile_apres.index() != avant[1]):
            if not self.session or self.point is None or self.point[0] is not pile_apres:
                self.session = True
                # nouvelle image ouverte par l'assistant : le point de restauration est son état d'ouverture
                self.point = avant if avant is not None and avant[0] is pile_apres else (pile_apres, 0)
                self.liste.clear()
            item = QListWidgetItem(time.strftime("%H:%M  ") + (pile_apres.undoText() or nom))
            item.setToolTip(r.texte[:400])
            self.liste.addItem(item)
            self.liste.scrollToBottom()
            self.b_garder.setEnabled(True)
            self.b_refuser.setEnabled(True)
            self.etat.setText(tr("{n} changement(s) de l'assistant. « Tout refuser » remet l'image comme avant le "
                                 "premier.", n=self.liste.count()))
            self.dock.show()
            self.dock.raise_()
        return r

    PAUSE = 600.0                    # secondes sans outil : l'assistant ne travaille plus

    def travaille(self) -> bool:
        """L'assistant est en train de travailler : pas de question à l'utilisateur, qui est peut-être absent."""
        if self.serveur is None:
            return False
        c = self.f.choix_ouvert
        return (self.serveur._en_cours is not None or (c is not None and not getattr(c, "_ferme", True))
                or time.monotonic() - getattr(self, "_dernier_outil", float("-inf")) < self.PAUSE)

    def _reporter_question(self):
        """« Fichier modifié… Le recharger ? » était ouvert quand l'assistant arrive : fermé, et reposé plus tard."""
        b = QApplication.activeModalWidget()
        if self.f._question_fichier and isinstance(b, QMessageBox):
            self.f._question_reportee = True
            b.done(int(QMessageBox.No.value))

    def _close_message(self, a: dict) -> Reponse:
        b = QApplication.activeModalWidget()
        if b is None:
            return Reponse("No window is waiting in Pixane Photo.")
        if not isinstance(b, QMessageBox):
            raise _Echec(f"The window \"{b.windowTitle()}\" is for the user: ask them.")
        boutons = [x.text().replace("&", "") for x in b.buttons()]
        if len(boutons) > 1:
            raise _Echec(f"This window asks the user a question, they must answer it: \"{b.text()[:600]}\" "
                         f"(buttons: {', '.join(boutons)}).")
        texte = b.text()[:600]
        b.done(int(QMessageBox.Ok.value))
        return Reponse(f"Closed. The message was: \"{texte}\"")

    def _doc(self):
        if not self.f.doc:
            raise _Echec("No image is open in Pixane Photo. Use open_image or new_image first.")
        return self.f.doc

    def _sans_cadenas(self, tous: bool = False):
        doc = self._doc()
        calques = doc.calques if tous else [doc.calque_actif]
        bloques = [c.nom for c in calques if c.verrou]
        if bloques:
            raise _Echec(f"Locked layer(s): {', '.join(bloques)}. The user must unlock them (padlock in the Layers "
                         "panel) first.")

    def _pousser(self, apres, titre: str):
        from .fenetre import CommandeEtat
        doc = self._doc()
        if apres is None:
            raise _Echec(f"{titre}: nothing to do here (see read_state).")
        self.f.historique.push(CommandeEtat(doc, doc.etat(), apres, titre))

    def _attendre(self, limite: float = 3500.0, fini=None):
        """Attend la fin d'un travail lancé (calcul de l'IA, fenêtre des propositions) sans bloquer l'interface.
        fini() : s'arrêter plus tôt (propositions prêtes pour l'assistant)."""
        from .dialogues import Attente
        boucle = QEventLoop()
        debut = time.monotonic()

        def regarder():
            occupe = bool(self.f._taches) or QApplication.activeModalWidget() is not None or any(
                isinstance(w, Attente) and w.isVisible() for w in QApplication.topLevelWidgets())
            if not occupe or (fini is not None and fini()) or time.monotonic() - debut > limite:
                boucle.quit()
            else:
                QTimer.singleShot(250, regarder)
        QTimer.singleShot(300, regarder)
        boucle.exec()

    def _action(self, etape: dict, titre: str) -> str:
        """Une étape du moteur des Actions (sans fenêtre), une étape d'Annuler."""
        pile = self.f.historique
        avant = pile.index()
        self.f.jouer_action({"nom": titre, "etapes": [etape]})
        self._attendre()
        if pile is not self.f.historique or pile.index() == avant:
            raise _Echec(f"{titre}: not done (cancelled, nothing to change, or the AI engine is not ready — see "
                         "read_state).")
        return f"Done: {titre}. Undo with the undo tool."

    # ------------------------------------------------------------------ outils : lecture
    def _outils(self) -> list[Outil]:
        from . import ajustements, filtres
        reglages = ", ".join(ajustements.TYPES)
        noms_filtres = ", ".join(filtres.FONCTIONS)
        params_filtres = "; ".join(f"{t} (" + ", ".join(f"{r[0]} {r[2]}-{r[3]} ={r[4]}" for r in filtres.FILTRES[t]) + ")"
                                   if t in filtres.FILTRES else t for t in filtres.FONCTIONS)
        return [
            Outil("read_state", "Read the open image: file, size, colour mode and depth, layers (index from bottom, "
                  "name, kind, visible, opacity, locked, chosen), selection box, undo history, other open images, "
                  "marks (defects the user outlined for you with the Mark tool: box in pixels and note; look at "
                  "them with view_image, region), and which AI tools are installed and ready."),
            Outil("view_image", "Look at the image as it is shown (all layers), scaled down to max_size pixels; or a "
                  "region at 100 % (to check sharpness or an erased area); or one layer alone.",
                  _schema({"max_size": _i("Longest side in pixels (default 1024, at most 2048). 318 shows a "
                                             "thumbnail as in a media library: is the artist name readable?"),
                           "x": _i("Region: left"), "y": _i("Region: top"), "width": _i("Region: width"),
                           "height": _i("Region: height"),
                           "layer": _i("Show only this layer (index), on transparency"),
                           "seams": {"type": "boolean",
                                     "description": "Control view: the differences with a very blurred copy, amplified 5 "
                                                    "times, on grey. Joins, bands and stains almost invisible to the eye "
                                                    "stand out (after an outpainting, a fill or an erasing)"},
                           "marks": {"type": "boolean",
                                     "description": "Draw the user's marks (numbered boxes) on the whole view"}})),
            Outil("clear_marks", "Remove marks made by the user with the Mark tool, once the defects are fixed (they are "
                  "not part of the image).", _schema({"number": _i("Only this mark (default: all)")})),
            Outil("list_adjustments", "List adjustment types and filter types, with their parameters and default "
                  "values (for adjust and apply_filter)."),
            Outil("open_image", "Open an image file in a new tab (or switch to it if it is already open).",
                  _schema({"file": _s("Full path")}, ["file"]), True),
            Outil("new_image", "Create a new empty image.",
                  _schema({"width": _i("Pixels"), "height": _i("Pixels"),
                           "color": _s("Background #RRGGBB (default white; \"transparent\" for none)")},
                          ["width", "height"]), True),
            Outil("export_image", "Save a flattened copy of the image (JPEG, PNG, TIFF, WebP…) to a file. The open image "
                  "does not change.", _schema({"file": _s("Full path with extension"),
                                               "quality": _i("JPEG / WebP quality 1-100 (default 95)")}, ["file"])),
            Outil("save_project", "Save the open image as a Pixane Photo project (.piximg): all layers kept, text "
                  "layers still editable, blend modes, opacity, layer styles. Without file: saved again where its "
                  "project already is (like Ctrl+S). Never replaces another existing file, nor its own file if another "
                  "program rewrote it since it was opened, unless overwrite is true.",
                  _schema({"file": _s("Full path ending in .piximg (the extension is added if missing)"),
                           "overwrite": _b("Replace the file if it exists (default false)")})),
            Outil("close_image", "Close an open image (its tab). Refused if it has unsaved changes, unless discard "
                  "is true. Default: the image shown.",
                  _schema({"index": _i("Position in open_images of read_state (0 = first)"),
                           "name": _s("Or its name, as in open_images"),
                           "discard": _b("Close even with unsaved changes (they are lost)")})),
            Outil("reload_image", "Read an open image again from its file, after another program (or your script) rewrote "
                  "it. Refused if it has unsaved changes, unless discard is true. Default: the image shown. No need to "
                  "close and open it.",
                  _schema({"index": _i("Position in open_images of read_state (0 = first)"),
                           "name": _s("Or its name, as in open_images"),
                           "discard": _b("Reload even with unsaved changes (they are lost)")})),
            Outil("close_message", "Close an information or error message shown by Pixane Photo (one button only) and read "
                  "its text. Works while another tool waits behind it. A real question stays for the user."),
            Outil("undo", "Undo the last change (like Ctrl+Z).", _schema({"steps": _i("How many (default 1)")}), True),
            Outil("redo", "Redo the last undone change (like Ctrl+Y).", _schema({"steps": _i("How many (default 1)")}),
                  True),
            Outil("select", "Change the selection: all, none, invert, rectangle or ellipse (x, y, width, height); or an "
                  "exact shape: text (the letters themselves, found by Pixane Photo), color (every pixel close to a "
                  "colour) or mask (a black and white PNG file, white = selected). For text, color and mask, x, y, "
                  "width and height are optional and limit the search to that rectangle. To erase a title, prefer "
                  "text or color to rectangles: everything between the letters stays untouched. With mode add or "
                  "subtract, the shape is added to or removed from the current selection.",
                  _schema({"kind": _s("all, none, invert, rectangle, ellipse, text, color or mask"), "x": _i("Left"),
                           "y": _i("Top"), "width": _i("Width"), "height": _i("Height"),
                           "color": _s("color: #RRGGBB, for example #FFFFFF for a white title"),
                           "tolerance": _i("color: 1-200 (default 40), how far from the colour"),
                           "file": _s("mask: full path of the PNG, same proportions as the image"),
                           "grow": _i("text, color, mask: enlarge the shape by this many pixels, to include the soft edge of "
                                      "the letters (default: 0.2 % of the image, at least 2; 0 = exact)"),
                           "mode": _s("replace (default), add or subtract")}, ["kind"]), True),
            Outil("crop", "Crop the image to a rectangle (or to the selection box if no rectangle is given).",
                  _schema({"x": _i("Left"), "y": _i("Top"), "width": _i("Width"), "height": _i("Height")}), True),
            Outil("resize", "Change the image size (all layers), by width and height or by a percentage.",
                  _schema({"width": _i("Pixels"), "height": _i("Pixels"),
                           "percent": _n("Scale in % (keeps proportions)")}), True),
            Outil("rotate", "Rotate the whole image by 90, -90 or 180 degrees.",
                  _schema({"angle": _i("90 (clockwise), -90 or 180")}, ["angle"]), True),
            Outil("flip", "Flip the whole image.", _schema({"direction": _s("horizontal or vertical")}, ["direction"]),
                  True),
            Outil("adjust", f"Apply an adjustment to the chosen layer (inside the selection if any). Types: {reglages}. "
                  "Parameters: see list_adjustments (missing ones keep their default).",
                  _schema({"type": _s("Adjustment type"), "params": {"type": "object", "description": "Parameters"}},
                          ["type"]), True),
            Outil("apply_filter", f"Apply a filter to the chosen layer (inside the selection if any). Types and "
                  f"parameters (name min-max =default; English names such as amount, size, radius, strength, color "
                  f"are accepted too): {params_filtres}.",
                  _schema({"type": _s("Filter type"), "params": {"type": "object", "description": "Parameters"}},
                          ["type"]), True),
            Outil("layer", "Layer command: new (empty layer above the chosen one), duplicate, merge_down, flatten, "
                  "delete, move_up, move_down, move_to (position from the bottom, 0 = bottom), rename, clear (make "
                  "the selected area of the chosen layer transparent, like the Delete key; select first).",
                  _schema({"action": _s("new, duplicate, merge_down, flatten, delete, move_up, move_down, move_to, "
                                        "rename or clear"),
                           "index": _i("Layer index (default: the chosen layer)"),
                           "position": _i("move_to: new index (0 = bottom)"),
                           "name": _s("Name of the new layer (new) or new name (rename)")}, ["action"]), True),
            Outil("choose_layer", "Choose the layer that the next changes apply to.",
                  _schema({"index": _i("Layer index from read_state (0 = bottom)")}, ["index"])),
            Outil("set_layer", "Change a layer: name, visible, opacity (0-100), blend mode.",
                  _schema({"index": _i("Layer index (0 = bottom)"), "name": _s("New name"), "visible": _b("Shown"),
                           "opacity": _n("0 to 100"), "blend_mode": _s("Blend mode: " + ", ".join(MODES_FUSION))},
                          ["index"]), True),
            Outil("add_text", "Add a text layer (editable later with edit_text).", _schema(dict(TEXTE), ["text"]), True),
            Outil("ai_select_subject", "AI: select the main subject (person, animal, object) of the image.", {}, True),
            Outil("ai_remove_background", "AI: make the background of the chosen layer transparent (keeps the "
                  "subject).", {}, True),
            Outil("ai_upscale", "AI: enlarge the whole image 2 or 4 times with more detail; or, with index, only one "
                  "layer (the image size does not change; the layer becomes bigger, centred on its place). A window "
                  "may open for the user to confirm the result.",
                  _schema({"factor": _i("2 or 4 (default 2)"),
                           "original_part": _i("0-100 (default 0): part of the original, simply enlarged, mixed into "
                                               "the result: 20-40 looks more natural, with fewer invented details"),
                           "protect_faces": _b("Default true: small faces keep the features and colours of the photo "
                                               "(the AI changed mouths and eyes); large faces are not affected"),
                           "index": _i("Enlarge only this layer (index from read_state)"),
                           "fit_to_canvas": _s("With index: then size the layer to the image: contain (all of it "
                                               "visible) or cover (fills the image)"), **CHOIX}), True),
            Outil("ai_denoise", "AI: reduce the noise (grain) of the chosen layer, inside the selection if any.", {},
                  True),
            Outil("ai_erase", "AI: erase what is selected (select it first, a little larger than the object; for a title, "
                  "select with kind text or color rather than rectangles) and "
                  "rebuild what was behind. On a plain colour, a gradient or paper, a \"Lisse (sans IA)\" proposal "
                  "(smooth fill, the best for a logo or text on such a background) is added, and every proposal has "
                  "its tone matched to the surroundings at the edge. A glowing object (neon): include its whole halo "
                  "in the selection. Proposals are made: see the choose parameter. For thin letters over clothes, lace, "
                  "hair or a face, use exact: only the selected pixels are redone, nothing is invented around them.",
                  _schema({"exact": _b("Redo ONLY the selected pixels (select kind text, color or mask first), from what "
                                       "surrounds them, in a few seconds; applied at once, no proposals. Large areas come "
                                       "out blurred: for thin shapes only"), **CHOIX}), True),
            Outil("ai_remove_object", "AI: remove the selected object or person with its shadow and recover the "
                  "background hidden behind it (best for big objects). Proposals are made: see the choose parameter.",
                  _schema(dict(CHOIX)), True),
        ] + outils_calques()

    def _read_state(self, a: dict) -> Reponse:
        f = self.f
        moteur = getattr(f.moteur, "etat", "?")
        from . import recettes
        etat = {"engine": moteur, "ai_tools_installed": {
            "erase_and_fill": True, "remove_object": bool(recettes.fond_disponible()),
            "subject_and_background": bool(recettes.detourage_disponible()),
            "denoise": bool(recettes.debruitage_disponible())}}
        etat["open_images"] = [d.nom_affiche() for d in f.documents]
        etat["open_images_files"] = [{"name": d.nom_affiche(), "file": str(d.chemin) if d.chemin else None,
                                      "project": bool(d.chemin) and Path(str(d.chemin)).suffix.lower() == ".piximg",
                                      "modified": bool(d.modifie),
                                      **({"changed_on_disk": True} if f.fichier_change(d) else {})}
                                     for d in f.documents]
        if self.serveur is not None and self.serveur._en_cours is not None:
            outil, debut = self.serveur._en_cours
            if outil != "read_state":
                etat["busy"] = {"tool": outil, "seconds": int(time.monotonic() - debut),
                                "progress": self.avancement().strip()}
        if not f.doc:
            etat["image"] = None
            return Reponse(json.dumps(etat, ensure_ascii=False, indent=1))
        doc = f.doc
        w, h = doc.taille()
        calques = []
        en_cours = f.canevas._transfo_index if f.canevas.transfo is not None else None
        for i, c in enumerate(doc.calques):
            trace = ("svg" if c.forme is not None and c.forme.svg else "shape" if c.forme is not None
                     else "brush" if c.pinceau is not None else None)
            # pixels changés depuis : le tracé ne sert plus (pendant un Ctrl+T, l'image n'est qu'un aperçu)
            perdu = (trace is not None and i != en_cours and calque_forme.valide(c) is None
                     and calque_pinceau.valide(c) is None)
            genre = ("group" if c.groupe else "adjustment" if c.reglage is not None else "text" if c.texte is not None
                     else trace if trace is not None and not perdu
                     else "fill" if c.remplissage is not None else "pixels")
            e = {"index": i, "name": c.nom, "kind": genre, "visible": c.visible,
                 "opacity": round(c.opacite * 100), "locked": c.verrou, "blend_mode": c.mode}
            if c.texte is not None:
                t = c.texte
                e["text"] = t.texte[:200]
                e["font"], e["size"] = t.police, round(t.taille, 1)
                if abs(t.lettres) > 0.01:
                    e["letter_spacing"] = round(t.taille * t.lettres / 100, 1)
                if abs(t.echelle_h - 100) > 0.05:
                    e["width_scale"] = round(t.echelle_h, 1)
            if perdu and genre == "pixels":
                e["was"] = trace
                e["note"] = f"No longer vector: its pixels were changed after it was a {trace} layer; it blurs when enlarged."
            if i == en_cours:
                e["transform_in_progress"] = True
                e["note"] = ("The user is transforming this layer (Ctrl+T, not validated yet): what you see is a preview. "
                             "A tool that changes the image validates it first.")
            if i == doc.actif:
                e["chosen"] = True
            calques.append(e)
        r = doc.rect_selection()
        pile = f.historique
        etat["image"] = {"name": doc.nom_affiche(), "file": str(doc.chemin) if doc.chemin else None,
                         "width": w, "height": h, "mode": doc.mode, "bits": doc.profondeur,
                         "modified": bool(doc.modifie)}
        etat["layers"] = calques
        etat["selection"] = None if r is None else {"x": r.x(), "y": r.y(), "width": r.width(), "height": r.height()}
        if doc.marques:
            etat["marks"] = [{"number": m["n"], "x": m["x"], "y": m["y"], "width": m["l"], "height": m["h"],
                              "note": m["note"], **({} if m["taille"] == (w, h) else {
                                  "warning": f"made when the image was {m['taille'][0]} x {m['taille'][1]}"})}
                             for m in doc.marques]
        etat["undo"] = {"can_undo": pile.canUndo(), "next_undo": pile.undoText(), "can_redo": pile.canRedo()}
        return Reponse(json.dumps(etat, ensure_ascii=False, indent=1))

    def _view_image(self, a: dict) -> Reponse:
        doc = self._doc()
        cote = max(32, min(2048, int(a.get("max_size") or 1024)))
        img = doc.image
        w, h = img.width(), img.height()
        quoi = ""
        if a.get("layer") is not None:
            from .document import fusionner
            i = self._index({"index": a["layer"]})
            c = doc.calques[i]
            img = fusionner([replace(c, visible=True, dans=None)], w, h)
            quoi = f", layer {i} ({c.nom}) alone"
        if a.get("seams"):
            import numpy as np
            from .document import FORMAT_IMAGE, a_plat, qimage_rgb, tableau
            from .fusion_versions import raccords
            img = qimage_rgb(np.ascontiguousarray(raccords(a_plat(tableau(img.convertToFormat(FORMAT_IMAGE))))))
            quoi += ", joins amplified"
        if any(a.get(k) is not None for k in ("x", "y", "width", "height")):
            r = self._rect({"x": a.get("x") or 0, "y": a.get("y") or 0, "width": a.get("width") or w,
                            "height": a.get("height") or h})
            img = img.copy(r)
            if max(r.width(), r.height()) > 2048:
                img = img.scaled(2048, 2048, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            return Reponse(f"{doc.nom_affiche()} ({w} x {h} px){quoi}: region {r.x()},{r.y()} {r.width()} x "
                           f"{r.height()} shown at {img.width()} x {img.height()}"
                           f"{' (100 %)' if img.width() == r.width() else ''}.", png=_png(img))
        if max(w, h) > cote:
            from .apercu_petit import reduite
            img = reduite(img, cote)
        if a.get("marks") and doc.marques:
            img = self._avec_marques(img, doc.marques, img.width() / w)
        return Reponse(f"{doc.nom_affiche()} ({w} x {h} px){quoi}, shown at {img.width()} x {img.height()}.",
                       png=_png(img))

    @staticmethod
    def _avec_marques(img, marques: list, k: float):
        from PySide6.QtCore import QPoint, QRectF
        from PySide6.QtGui import QColor, QImage, QPainter, QPen
        img = img.convertToFormat(QImage.Format_ARGB32_Premultiplied)
        p = QPainter(img)
        for m in marques:
            p.setPen(QPen(QColor(226, 0, 122), 2))
            r = QRectF(m["x"] * k, m["y"] * k, m["l"] * k, m["h"] * k)
            p.drawRect(r)
            p.drawText(r.topLeft() + QPoint(3, -3 if r.top() > 14 else 13), str(m["n"]))
        p.end()
        return img

    def _clear_marks(self, a: dict) -> Reponse:
        doc = self._doc()
        n = a.get("number")
        avant = len(doc.marques)
        doc.marques[:] = [m for m in doc.marques if n is not None and m["n"] != int(n)]
        self.f.canevas.update()
        return Reponse(f"{avant - len(doc.marques)} mark(s) removed, {len(doc.marques)} left.")

    def _list_adjustments(self, a: dict) -> Reponse:
        from . import ajustements, filtres
        r = {"adjustments": {t: {"name": ajustements.nom(t), "defaults": ajustements.defaut(t)}
                             for t in ajustements.TYPES},
             "filters": {t: {"name": filtres.noms().get(t, t), "defaults": filtres.defauts(t)}
                         for t in filtres.FONCTIONS}}
        return Reponse(json.dumps(r, ensure_ascii=False, default=str))

    # ------------------------------------------------------------------ outils : fichiers
    def _open_image(self, a: dict) -> Reponse:
        chemin = Path(str(a["file"]))
        if not chemin.is_file():
            raise _Echec(f"File not found: {chemin}")
        def montree() -> bool:
            d = self.f.doc
            return d is not None and d.chemin is not None and Path(d.chemin).resolve() == chemin.resolve()
        deja = any(d.chemin is not None and Path(d.chemin).resolve() == chemin.resolve() for d in self.f.documents)
        self.f.charger(str(chemin))
        if not montree():
            raise _Echec(f"Could not open {chemin}.")
        w, h = self.f.doc.taille()
        if deja:
            return Reponse(f"{chemin.name} was already open: it is now the image shown ({w} x {h} px)." + (
                " Its file changed on disk since: reload_image to read it again."
                if self.f.fichier_change(self.f.doc) else ""))
        return Reponse(f"Opened {chemin.name} ({w} x {h} px).")

    def _new_image(self, a: dict) -> Reponse:
        from PySide6.QtGui import QColor
        from .document import Document
        w, h = int(a["width"]), int(a["height"])
        if not (1 <= w <= 30000 and 1 <= h <= 30000):
            raise _Echec("Width and height must be between 1 and 30000 pixels.")
        img = QImage(w, h, QImage.Format_ARGB32)
        couleur = str(a.get("color") or "#ffffff")
        img.fill(Qt.transparent if couleur.lower() == "transparent" else QColor(couleur))
        self.f._installer_document(Document(img))
        return Reponse(f"New image {w} x {h} px.")

    def _export_image(self, a: dict) -> Reponse:
        doc = self._doc()
        chemin = Path(str(a["file"]))
        if not chemin.suffix:
            raise _Echec("Give the file extension (.jpg, .png, .tif, .webp…).")
        if not chemin.parent.is_dir():
            raise _Echec(f"Folder not found: {chemin.parent}")
        doc.exporter(chemin, int(a.get("quality") or 95))
        return Reponse(f"Exported to {chemin}.")

    def _save_project(self, a: dict) -> Reponse:
        doc = self._doc()
        ancien = Path(str(doc.chemin)) if doc.chemin else None
        if a.get("file"):
            chemin = Path(str(a["file"]))
            if chemin.suffix.lower() != ".piximg":
                if chemin.suffix.lower() in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp", ".psd", ".ora"):
                    raise _Echec("save_project writes a .piximg project; for a flat copy use export_image.")
                chemin = chemin.with_name(chemin.name + ".piximg")
        elif ancien is not None and ancien.suffix.lower() == ".piximg":
            chemin = ancien
        else:
            raise _Echec("This image has no project file yet: give file (full path ending in .piximg).")
        if not chemin.parent.is_dir():
            raise _Echec(f"Folder not found: {chemin.parent}")
        if chemin.exists() and chemin != ancien and not a.get("overwrite"):
            raise _Echec(f"{chemin} already exists: give another name, or overwrite: true to replace it.")
        if chemin == ancien and self.f.fichier_change(doc) and not a.get("overwrite"):
            raise _Echec(f"{chemin} was changed by another program since it was opened: saving would lose those changes. "
                         "reload_image to read it again, file with another name, or overwrite: true.")
        try:
            self.f._ecrire(chemin, muet=True)
        except Exception as e:
            raise _Echec(f"Could not save {chemin}: {e}")
        return Reponse(f"Saved as a Pixane Photo project: {chemin} ({len(doc.calques)} layer(s)). modified is now "
                       f"false.")

    def _quel_document(self, a: dict) -> int:
        """Position de l'image demandée (index, name, sinon celle montrée) ; refusé si elle a une fenêtre ouverte ou des
        changements pas enregistrés (sauf discard)."""
        f = self.f
        docs = list(f.documents)
        if not docs:
            raise _Echec("No image is open.")
        if a.get("index") is not None:
            k = int(a["index"])
            if not 0 <= k < len(docs):
                raise _Echec(f"index must be 0 to {len(docs) - 1} (see open_images in read_state).")
        elif a.get("name"):
            noms = [d.nom_affiche() for d in docs]
            if str(a["name"]) not in noms:
                raise _Echec(f"No open image named {a['name']}. Open images: {', '.join(noms)}.")
            k = noms.index(str(a["name"]))
        else:
            k = docs.index(f.doc) if f.doc in docs else 0
        doc = docs[k]
        nom = doc.nom_affiche()
        if doc.modifie and not a.get("discard"):
            raise _Echec(f"{nom} has unsaved changes: save_project (or export_image) first, or discard: true.")
        if f.choix_ouvert is not None and not getattr(f.choix_ouvert, "_ferme", True) and doc is f.doc:
            raise _Echec("A proposals window is open for this image: pick_proposal or cancel_proposals first.")
        return k

    def _oublier_point(self):
        """Point de restauration d'une image fermée ou relue."""
        f = self.f
        if self.point is not None and self.point[0] not in [f._piles.get(id(d)) for d in f.documents]:
            self.session, self.point = False, None
            self.liste.clear()

    def _reload_image(self, a: dict) -> Reponse:
        from PySide6.QtWidgets import QMessageBox as Boite
        f = self.f
        k = self._quel_document(a)
        doc = f.documents[k]
        if doc.chemin is None or not Path(doc.chemin).is_file():
            raise _Echec(f"{doc.nom_affiche()} has no file to read again.")
        question = QApplication.activeModalWidget()
        if f._question_fichier and isinstance(question, Boite):
            question.done(int(Boite.No.value))        # « Le recharger ? » était posé à l'utilisateur : c'est fait ici
        try:
            f.recharger(doc, muet=True)
        except Exception as e:
            raise _Echec(f"Could not read {doc.chemin}: {e}. The open image was kept as it was.")
        self._oublier_point()
        w, h = f.doc.taille()
        return Reponse(f"Reloaded {f.doc.nom_affiche()} ({w} x {h} px, {len(f.doc.calques)} layer(s)). It is the image "
                       "shown.")

    def _close_image(self, a: dict) -> Reponse:
        f = self.f
        k = self._quel_document(a)
        doc = f.documents[k]
        nom = doc.nom_affiche()
        doc.modifie = False                       # (discard) : pas de question à l'utilisateur
        if not f.fermer_onglet(k):
            raise _Echec(f"{nom} was not closed.")
        self._oublier_point()
        reste = [d.nom_affiche() for d in f.documents]
        return Reponse(f"Closed {nom}. Open images: {', '.join(reste) if reste else 'none'}."
                       + (f" Image shown now: {f.doc.nom_affiche()}." if f.doc else ""))

    def _undo(self, a: dict) -> Reponse:
        pile = self.f.historique if self.f.doc else None
        if pile is None or not pile.canUndo():
            raise _Echec("Nothing to undo.")
        for _ in range(max(1, int(a.get("steps") or 1))):
            if pile.canUndo():
                pile.undo()
        return Reponse("Undone. " + (f"Next undo: {pile.undoText()}" if pile.canUndo() else "Nothing more to undo."))

    def _redo(self, a: dict) -> Reponse:
        pile = self.f.historique if self.f.doc else None
        if pile is None or not pile.canRedo():
            raise _Echec("Nothing to redo.")
        for _ in range(max(1, int(a.get("steps") or 1))):
            if pile.canRedo():
                pile.redo()
        return Reponse("Redone.")

    # ------------------------------------------------------------------ outils : image
    def _rect(self, a: dict) -> QRect:
        doc = self._doc()
        w, h = doc.taille()
        r = QRect(int(a["x"]), int(a["y"]), int(a["width"]), int(a["height"])).intersected(QRect(0, 0, w, h))
        if r.isEmpty():
            raise _Echec(f"The rectangle is outside the image ({w} x {h} px).")
        return r

    def _select(self, a: dict) -> Reponse:
        import numpy as np
        import cv2
        doc = self._doc()
        genre = str(a["kind"]).lower()
        if genre in ("all", "none", "invert"):
            quoi = {"all": "tout", "none": "rien", "invert": "inverser"}[genre]
            self._pousser(_etat_selection(doc, quoi), tr("Sélection"))
            return Reponse(f"Selection: {genre}.")
        if genre in ("text", "color", "mask"):
            m, dit = self._forme_exacte(genre, a)
            return self._poser_forme(m, a, dit)
        if genre not in ("rectangle", "ellipse"):
            raise _Echec("kind must be all, none, invert, rectangle, ellipse, text, color or mask.")
        r = self._rect(a)
        w, h = doc.taille()
        m = np.zeros((h, w), np.uint8)
        if genre == "rectangle":
            m[r.y():r.y() + r.height(), r.x():r.x() + r.width()] = 255
        else:
            cv2.ellipse(m, (r.x() + r.width() // 2, r.y() + r.height() // 2), (r.width() // 2, r.height() // 2), 0, 0,
                        360, 255, -1)
        return self._poser_forme(m, a, f"{genre} {r.x()},{r.y()} {r.width()} x {r.height()}")

    def _poser_forme(self, m, a: dict, dit: str) -> Reponse:
        import numpy as np
        from .document import masque
        doc = self._doc()
        mode = str(a.get("mode") or "replace").lower()
        if mode != "replace" and not doc.selection_vide():
            ancien = masque(doc.selection)
            m = np.maximum(ancien, m) if mode == "add" else np.minimum(ancien, 255 - m)
        self.f._poser_selection(m, tr("Sélection"))
        return Reponse(f"Selection: {dit} ({mode}).")

    def _forme_exacte(self, genre: str, a: dict):
        """Sélection par la forme des lettres : texte repéré, couleur, ou masque PNG (Lady Gaga : avec trois rectangles,
        Effacer refaisait aussi toute la dentelle entre les lettres, 25/12/2026). -> (masque 0..255, description)"""
        import cv2
        import numpy as np
        from pathlib import Path
        doc = self._doc()
        w, h = doc.taille()
        cadre = np.ones((h, w), bool)
        if all(a.get(k) is not None for k in ("x", "y", "width", "height")):
            r = self._rect(a)
            cadre[:] = False
            cadre[r.y():r.y() + r.height(), r.x():r.x() + r.width()] = True
        if genre == "mask":
            from PIL import Image
            f = Path(str(a.get("file") or ""))
            if not f.is_file():
                raise _Echec("mask: give file, the full path of an existing PNG.")
            try:
                im = Image.open(f)
                if im.size[0] * h != im.size[1] * w and abs(im.size[0] / im.size[1] - w / h) > 0.01 * w / h:
                    raise _Echec(f"The mask is {im.size[0]} x {im.size[1]} px, the image {w} x {h}: not the same proportions.")
                if im.mode in ("RGBA", "LA", "PA"):                 # blanc sur fond transparent : le transparent est noir
                    im = im.convert("RGBA")
                    im = Image.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, 255)), im)
                m = np.asarray(im.convert("L").resize((w, h), Image.LANCZOS))
            except (OSError, ValueError) as e:
                raise _Echec(f"The mask cannot be read: {e}")
        elif genre == "color":
            from PySide6.QtGui import QColor
            from . import plage_couleurs
            from .document import FORMAT_IMAGE, tableau
            c = QColor(str(a.get("color") or ""))
            if not c.isValid():
                raise _Echec("color: give color as #RRGGBB.")
            rgba = tableau(doc.base_ia().convertToFormat(FORMAT_IMAGE))
            m = plage_couleurs.masque_couleurs(rgba, {"couleurs": [[c.red(), c.green(), c.blue()]],
                                                     "tolerance": max(1, min(200, int(a.get("tolerance") or 40)))})
        else:
            from . import fond_auto
            if not fond_auto.modele_texte_present():
                raise _Echec("The text finder is not installed: use color, mask or a rectangle.")
            rgb = np.ascontiguousarray(doc.rgb_pour_ia())
            # un mot est pris si le cadre en contient l'essentiel ; ses lettres ne sortent pas du cadre
            liste = [b for b in fond_auto.mots(rgb) if (b & cadre).sum() > 0.5 * b.sum()]
            if not liste:
                raise _Echec("No text found there: try color, mask or a rectangle.")
            unies = fond_auto.lettres_unies(rgb, liste, cadre)
            reste = liste if unies is None else [b for k, b in enumerate(liste) if k not in unies[1]]
            m = fond_auto.lettres(rgb, reste) if reste else np.zeros((h, w), bool)
            m = np.where(m if unies is None else m | unies[0], 255, 0).astype(np.uint8)
        m = np.where(cadre, m, 0).astype(np.uint8)
        if not (m > 127).any():
            raise _Echec("Nothing found: selection unchanged.")
        n = max(2, round(0.002 * max(w, h))) if a.get("grow") is None else max(0, min(100, int(a["grow"])))
        if n:                                              # le bord adouci des lettres : sinon il en reste un fantôme
            m = np.where(cadre, cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1,) * 2)), 0)
        ys, xs = np.nonzero(m > 127)
        return m.astype(np.uint8), (f"{genre}, {100 * len(ys) / (w * h):.1f} % of the image, in the box {xs.min()},{ys.min()} "
                                    f"{np.ptp(xs) + 1} x {np.ptp(ys) + 1}, enlarged by {n} px")

    def _crop(self, a: dict) -> Reponse:
        doc = self._doc()
        self._sans_cadenas(tous=True)
        if all(k in a for k in ("x", "y", "width", "height")):
            r = self._rect(a)
        else:
            r = doc.rect_selection()
            if r is None:
                raise _Echec("Give x, y, width and height, or make a selection first.")
        self._pousser(doc.etat_recadre(r), tr("Recadrer"))
        return Reponse(f"Cropped to {r.width()} x {r.height()} px.")

    def _resize(self, a: dict) -> Reponse:
        doc = self._doc()
        self._sans_cadenas(tous=True)
        w, h = doc.taille()
        if a.get("percent"):
            p = float(a["percent"]) / 100
            W, H = max(1, round(w * p)), max(1, round(h * p))
        elif a.get("width") or a.get("height"):
            W = int(a.get("width") or round(w * int(a["height"]) / h))
            H = int(a.get("height") or round(h * W / w))
        else:
            raise _Echec("Give width and/or height, or percent.")
        if not (1 <= W <= 30000 and 1 <= H <= 30000):
            raise _Echec("The new size must be between 1 and 30000 pixels.")
        self._pousser(doc.etat_taille(W, H), tr("Taille de l'image"))
        return Reponse(f"Resized from {w} x {h} to {W} x {H} px.")

    def _rotate(self, a: dict) -> Reponse:
        doc = self._doc()
        self._sans_cadenas(tous=True)
        angle = int(a["angle"])
        if angle not in (90, -90, 180, 270):
            raise _Echec("angle must be 90, -90 or 180.")
        angle = -90 if angle == 270 else angle
        self._pousser(doc.etat_pivote(angle), tr("Rotation"))
        return Reponse(f"Rotated {angle}°.")

    def _flip(self, a: dict) -> Reponse:
        doc = self._doc()
        self._sans_cadenas(tous=True)
        d = str(a["direction"]).lower()
        if d not in ("horizontal", "vertical"):
            raise _Echec("direction must be horizontal or vertical.")
        self._pousser(doc.etat_miroir(d == "horizontal"), tr("Miroir"))
        return Reponse(f"Flipped {d}ly.")

    def _parametres(self, defauts: dict, donnes) -> dict:
        p = dict(defauts)
        if donnes:
            if not isinstance(donnes, dict):
                raise _Echec("params must be an object (see list_adjustments).")
            donnes = {(ANGLAIS.get(k.lower(), k) if k not in defauts and ANGLAIS.get(k.lower()) in defauts else k): v
                      for k, v in donnes.items()}
            inconnus = [k for k in donnes if k not in defauts]
            if inconnus:
                raise _Echec(f"Unknown parameter(s): {', '.join(inconnus)}. Known: {', '.join(defauts)}.")
            p.update(donnes)
        return p

    def _adjust(self, a: dict) -> Reponse:
        from . import ajustements
        self._doc()
        self._sans_cadenas()
        t = str(a["type"])
        if t not in ajustements.TYPES:
            raise _Echec(f"Unknown adjustment: {t}. Types: {', '.join(ajustements.TYPES)}.")
        if self.f.doc.calque_actif.special:
            raise _Echec("The chosen layer has no pixels (group or adjustment layer): choose another one.")
        p = self._parametres(ajustements.defaut(t), a.get("params"))
        return Reponse(self._action({"genre": "reglage", "type": t, "params": p}, ajustements.nom(t)))

    def _apply_filter(self, a: dict) -> Reponse:
        from . import filtres
        self._doc()
        self._sans_cadenas()
        t = str(a["type"])
        if t not in filtres.FONCTIONS:
            raise _Echec(f"Unknown filter: {t}. Types: {', '.join(filtres.FONCTIONS)}.")
        if self.f.doc.calque_actif.special:
            raise _Echec("The chosen layer has no pixels (group or adjustment layer): choose another one.")
        p = self._parametres(filtres.defauts(t), a.get("params"))
        return Reponse(self._action({"genre": "filtre", "type": t, "params": p}, filtres.noms().get(t, t)))

    # ------------------------------------------------------------------ outils : calques et texte
    def _layer(self, a: dict) -> Reponse:
        doc = self._doc()
        q = str(a["action"]).lower()
        if a.get("index") is not None and q != "new":
            self._choose_layer({"index": a["index"]})
        i = doc.actif
        if q in ("delete", "move_up", "move_down", "move_to", "rename"):
            return self._layer_plus(q, i, a)
        if q == "new":
            from .document import Calque, image_vide
            nom = str(a.get("name") or "").strip()
            if not nom or nom in {c.nom for c in doc.calques}:     # nom donné gardé tel quel s'il est libre
                nom = doc.nom_libre(nom or tr("Calque"))
            self._pousser(doc.inserer(Calque(nom, image_vide(*doc.taille()))), tr("Nouveau calque"))
        elif q == "duplicate":
            self._pousser(doc.etat_dupliquer(), tr("Dupliquer le calque"))
        elif q == "merge_down":
            self._pousser(doc.etat_fusionner_bas(), tr("Fusionner les calques"))
        elif q == "flatten":
            self._pousser(doc.etat_aplatir(), tr("Aplatir l'image"))
        elif q == "clear":
            self._sans_cadenas()
            if doc.selection_vide():
                raise _Echec("clear: select the area first (select).")
            if doc.calque_actif.groupe or doc.calque_actif.reglage is not None:
                raise _Echec("clear: choose a pixel layer (not a group or an adjustment layer).")
            self._pousser(doc.etat_effacer_selection(), tr("Supprimer la sélection"))
            return Reponse(f"The selected area of layer {doc.actif} ({doc.calque_actif.nom}) is now transparent.")
        else:
            raise _Echec("action must be new, duplicate, merge_down, flatten, delete, move_up, move_down, move_to, "
                         "rename or clear.")
        return Reponse(f"Layer: {q}. Chosen layer: {doc.actif} ({doc.calque_actif.nom}).")

    def _layer_plus(self, q: str, i: int, a: dict) -> Reponse:
        doc = self._doc()
        c = doc.calques[i]
        if q == "rename":
            nom = str(a.get("name") or "").strip()
            if not nom:
                raise _Echec("Give the new name (name).")
            self._pousser(doc.etat_calque_modifie(i, nom=nom), tr("Renommer le calque"))
            return Reponse(f"Layer {i} renamed « {nom} ».")
        if q == "delete":
            if c.verrou:
                raise _Echec(f"Layer « {c.nom} » is locked.")
            if len(doc.calques) < 2:
                raise _Echec("The last layer cannot be deleted.")
            self._pousser(doc.etat_supprimer(), tr("Supprimer le calque"))
            return Reponse(f"Layer « {c.nom} » deleted. Chosen layer: {doc.actif} ({doc.calque_actif.nom}).")
        n = len(doc.calques)
        if q == "move_to":
            if a.get("position") is None:
                raise _Echec("Give position (new index, 0 = bottom).")
            but = max(0, min(n - 1, int(a["position"])))
        else:
            but = i + (1 if q == "move_up" else -1)
        if not 0 <= but < n or but == i:
            raise _Echec(f"Layer « {c.nom} » is already at index {i} (0 to {n - 1}).")
        avant = doc.etat()                         # une place à la fois (groupes compris), une seule étape d'Annuler
        k = i
        try:
            for _ in range(n):
                if k == but:
                    break
                e = doc.etat_deplacer(k, k + (1 if but > k else -1))
                if e is None:
                    break
                doc.appliquer_etat(e)
                k = doc.actif
            apres = doc.etat()
        finally:
            doc.appliquer_etat(avant)
        if k == i:
            raise _Echec(f"Layer « {c.nom} » cannot move there.")
        titre = tr("Monter le calque") if k > i else tr("Descendre le calque")
        self._pousser(apres, titre)
        return Reponse(f"Layer « {c.nom} » moved from index {i} to {k}" + ("" if k == but else
                                                                         f" (could not reach {but})") + ".")

    def _index(self, a: dict) -> int:
        doc = self._doc()
        i = int(a["index"])
        if not 0 <= i < len(doc.calques):
            raise _Echec(f"Layer index out of range (0 to {len(doc.calques) - 1}).")
        return i

    def _choose_layer(self, a: dict) -> Reponse:
        doc = self._doc()
        i = self._index(a)
        doc.actif = i
        doc.calques_changes.emit()
        doc.change.emit()
        return Reponse(f"Chosen layer: {i} ({doc.calques[i].nom}).")

    def _set_layer(self, a: dict) -> Reponse:
        from . import composition
        doc = self._doc()
        i = self._index(a)
        c = doc.calques[i]
        ch = {}
        if a.get("name"):
            ch["nom"] = str(a["name"])
        if "visible" in a:
            ch["visible"] = bool(a["visible"])
        if "opacity" in a or "blend_mode" in a:
            if c.verrou:
                raise _Echec(f"Layer « {c.nom} » is locked.")
            if "opacity" in a:
                ch["opacite"] = max(0.0, min(1.0, float(a["opacity"]) / 100))
            if "blend_mode" in a:
                mode = str(a["blend_mode"])
                if mode not in composition.MODES:
                    raise _Echec(f"Unknown blend mode: {mode}. Modes: {', '.join(composition.MODES)}.")
                ch["mode"] = mode
        if not ch:
            raise _Echec("Nothing to change: give name, visible, opacity or blend_mode.")
        self._pousser(doc.etat_calque_modifie(i, **ch), tr("Calque"))
        return Reponse(f"Layer {i} changed: {', '.join(ch)}.")

    def _add_text(self, a: dict) -> Reponse:
        doc = self._doc()
        w, h = doc.taille()
        if not str(a.get("text") or "").strip():
            raise _Echec("The text is empty.")
        # style neutre (Texte()) : le dernier style du panneau Texte de l'utilisateur n'est plus repris (espacement
        # -14 %, largeur 112 % : une police cursive sortait « MachineGunKelly's », lettres chevauchées, 21/12/2026)
        from .texte import CENTRE, Texte
        base = Texte(x=w / 2, y=h / 2, taille=float(max(12, round(min(w, h) / 12))), alignement=CENTRE)
        t = self._texte_change(base, a)
        self._pousser(doc.etat_nouveau_texte(t), tr("Nouveau texte"))
        return Reponse(f"Text layer added. " + self._place(doc.actif) + getattr(self, "_avis_police", ""))

    # ------------------------------------------------------------------ outils : IA
    def _moteur_pret(self):
        if getattr(self.f.moteur, "etat", "") != "prêt":
            raise _Echec("The AI engine is not ready yet (see read_state: engine). Wait a little and try again.")

    def _ai_select_subject(self, a: dict) -> Reponse:
        self._doc()
        self._moteur_pret()
        return Reponse(self._action({"genre": "ia", "quoi": "sujet"}, tr("Sélectionner le sujet")))

    def _ai_remove_background(self, a: dict) -> Reponse:
        self._doc()
        self._sans_cadenas()
        self._moteur_pret()
        return Reponse(self._action({"genre": "ia", "quoi": "arriere_plan"}, tr("Supprimer l'arrière-plan")))

    def _ai_upscale(self, a: dict) -> Reponse:
        self._doc()
        self._sans_cadenas(tous=True)
        self._moteur_pret()
        facteur = int(a.get("factor") or 2)
        if facteur not in (2, 4):
            raise _Echec("factor must be 2 or 4.")
        part = max(0, min(100, int(a.get("original_part") or 0)))
        visages = a.get("protect_faces", True) is not False
        if a.get("index") is None:
            if a.get("fit_to_canvas"):
                raise _Echec("fit_to_canvas needs index (one layer).")
            return Reponse(self._action({"genre": "ia", "quoi": "upscale", "facteur": facteur,
                                         **({"fidelite": part} if part else {}),
                                         **({} if visages else {"visages": False})}, "Upscale"))
        doc = self._doc()
        i = self._index(a)
        c = self._modifiable(i)
        if c.texte is not None:
            raise _Echec("A text layer is redrawn sharp at any size: use transform_layer instead.")
        bornes = doc.bornes([i])
        if bornes is None:
            raise _Echec(f"Layer « {c.nom} » is empty.")
        ajuster = a.get("fit_to_canvas")
        ajuster = "contain" if ajuster is True else str(ajuster or "").lower()
        if ajuster and ajuster not in ("contain", "cover", "false"):
            raise _Echec("fit_to_canvas must be contain or cover.")
        def ensuite() -> str:                    # après le choix de la proposition (tout de suite, ou pick_proposal)
            texte = f"Upscale x{facteur} of layer {i}: " + self._place(i)
            if ajuster in ("contain", "cover"):
                try:
                    texte += " Then fitted to the image: " + self._transform_layer({"index": i, "fit": ajuster}).texte
                except _Echec:                   # déjà à la bonne taille
                    texte += " It already fits the image."
            return texte
        return self._propositions(
            lambda: self.f._upscale_calque(i, bornes, {"facteur": facteur, "net": False, "force": 0.0,
                                                      "cible": "agrandi", "fidelite": part, "visages": visages}, nouveau=False),
            "Upscale", a, ensuite)

    def _ai_denoise(self, a: dict) -> Reponse:
        self._doc()
        self._sans_cadenas()
        self._moteur_pret()
        return Reponse(self._action({"genre": "ia", "quoi": "debruiter"}, tr("Réduire le bruit")))

    def _fenetre_ia(self, lancer, titre: str, a: dict | None = None) -> Reponse:
        doc = self._doc()
        self._sans_cadenas()
        self._moteur_pret()
        if doc.selection_vide():
            raise _Echec("Select the object first (select with a rectangle or an ellipse a little larger than it, "
                         "or ai_select_subject).")
        return self._propositions(lancer, titre, a or {})

    def _ai_erase(self, a: dict) -> Reponse:
        if not a.get("exact"):
            return self._fenetre_ia(self.f.ia_effacer, tr("Effacer"), a)
        from .document import masque, peut_recevoir_ia
        doc = self._doc()
        self._sans_cadenas()
        self._moteur_pret()
        if doc.selection_vide():
            raise _Echec("Select the letters first (select, kind text, color or mask).")
        if not peut_recevoir_ia(doc.calque_actif):
            raise _Echec("The chosen layer cannot receive the result (text, hidden, locked…): choose_layer the picture.")
        m = masque(doc.selection).copy()
        pile, erreurs = self.f.historique, []
        avant = pile.index()
        self.f.suppression.forme(m, lambda message: erreurs.append(message or "stopped"))
        self._attendre(600)
        if erreurs or pile.index() == avant:
            raise _Echec("Not erased: " + (erreurs[0] if erreurs else "no result."))
        return Reponse(f"Erased: {100 * float((m > 127).mean()):.1f} % of the image redone, nothing else changed. Check with "
                       "view_image at 100 %. Undo with the undo tool.")

    def _ai_remove_object(self, a: dict) -> Reponse:
        from . import recettes
        if not recettes.fond_disponible():
            raise _Echec("\"Recover the background\" (Qwen-Image-Edit) is not installed: use ai_erase, or the user "
                         "can install it (AI > Install or complete the AI engine).")
        return self._fenetre_ia(self.f.ia_recuperer_fond, tr("Récupérer le fond"), a)


def _etat_selection(doc, quoi: str):
    avant = doc.etat()
    {"tout": doc.tout_selectionner, "rien": doc.deselectionner, "inverser": doc.inverser_selection}[quoi]()
    apres = doc.etat()
    doc.appliquer_etat(avant)
    return apres
