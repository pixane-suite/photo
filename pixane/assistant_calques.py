"""Outils de l'assistant IA, suite de assistant_outils.py (demande de chrypox du 21/12/2026) : transformer un calque
(comme Ctrl+T), taille de la zone de travail, modifier un texte, polices, importer une image comme calque, copier un
calque vers une autre image, formes simples, Agrandir et Remplir (IA). Chaque changement passe par les mêmes
fonctions que les menus : il est dans l'historique (Ctrl+Z) et dans le panneau « Changements de l'assistant »."""
from __future__ import annotations

import json
import math
from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import QEventLoop, QPoint, QPointF, QRect, Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QImage, QPainter
from PySide6.QtWidgets import QApplication

from .assistant import Outil, Reponse
from .langue import tr


# choix de la proposition dans les outils IA à fenêtre (Effacer, Remplir, Agrandir, Modifier…)
CHOIX = {"choose": {"description": "Who picks the result: \"assistant\" (default: the tool returns a picture of all the "
                               "proposals; look at them, then call pick_proposal, more_proposals or cancel_proposals), "
                               "a number (apply that proposal at once, 1 = first) or \"user\" (the user picks in the "
                               "window; the tool waits)."}}


class Echec(Exception):
    """Outil non fait : le message est montré à l'assistant."""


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


ALIGNEMENTS = {"left": "gauche", "center": "centre", "centre": "centre", "right": "droite", "justify": "justifie"}
PLACES = {"center", "centre", "middle", "top", "bottom", "left", "right"}
FITS = ("contain", "cover", "width", "height")

GRAISSES = {"thin": 100, "hairline": 100, "extralight": 200, "ultralight": 200, "light": 300, "regular": 400,
            "normal": 400, "book": 400, "medium": 500, "semibold": 600, "demibold": 600, "bold": 700,
            "extrabold": 800, "ultrabold": 800, "black": 900, "heavy": 900}

# paramètres communs à add_text et edit_text
TEXTE = {"text": _s("The text (\\n for a new line)"), "x": _n("Centre of the text block, pixels"),
         "y": _n("Centre, pixels"),
         "size": _n("Font size in pixels (the body size: capital letters are about 65 to 75 % of it)"),
         "cap_height": _n("Instead of size: wanted height of the capital letters, in pixels (size is computed for "
                          "this font)"),
         "color": _s("#RRGGBB"),
         "font": _s("Font family (see list_fonts; default Segoe UI)"),
         "bold": _b("Bold (default false)"),
         "weight": _s("Exact weight: 100 to 900, or thin, extralight, light, regular, medium, semibold, bold, extrabold, "
                      "black (see list_fonts with family for the weights this font has)"),
         "italic": _b("Italic"),
         "angle": _n("Rotation in degrees"),
         "letter_spacing": _n("Extra space between letters, in pixels (0 = normal, negative = tighter; keep 0 for "
                              "script / handwriting fonts, whose letters are joined)"),
         "width_scale": _n("Width of the letters in % (100 = normal, 80 = narrower, 120 = wider)"),
         "line_spacing": _n("Distance from one line to the next, x the letter height (default 1.2)"),
         "align": _s("Alignment of the lines: left, center or right (new text: center)"),
         "outline_color": _s("Outline of the letters: #RRGGBB (none = no outline)"),
         "outline_width": _n("Outline thickness in pixels (0 = no outline; default 6 % of size)"),
         "shadow": _b("Drop shadow on or off"),
         "shadow_color": _s("Shadow colour #RRGGBB (default black)"),
         "shadow_opacity": _n("Shadow opacity 0 to 100 (default 70)"),
         "shadow_distance": _n("Shadow distance in pixels"),
         "shadow_angle": _n("Shadow direction in degrees: 0 = to the right, 90 = down (default 45)"),
         "shadow_blur": _n("Shadow blur in pixels (0 = hard shadow)"),
         "background": _b("Box behind the text (banner) on or off"),
         "background_color": _s("Box colour #RRGGBB or #AARRGGBB"),
         "background_padding": _n("Space between the text and the edge of the box, pixels"),
         "background_radius": _n("Corner radius of the box, pixels (0 = square corners)"),
         "curve": _n("Text on an arc, degrees: > 0 arched up, < 0 hollow, 360 = full circle (0 = straight)"),
         "path": {"type": "array", "items": {"type": "array", "items": {"type": "number"}},
                  "description": "Text along a line through these image points [[x, y], …] (e.g. a diagonal or a "
                                 "wave); [] = straight text again"},
         "path_start": _n("Where the text starts along path, % of its length (default 0)")}


# styles de calque : noms anglais -> pixane.styles
EFFETS_ANGLAIS = {"drop_shadow": "ombre", "shadow": "ombre", "inner_shadow": "ombre_interne", "outer_glow": "lueur",
                  "glow": "lueur", "inner_glow": "lueur_interne", "stroke": "contour", "outline": "contour",
                  "bevel": "biseau", "bevel_emboss": "biseau", "color_overlay": "couleur",
                  "gradient_overlay": "degrade", "gradient": "degrade", "pattern_overlay": "motif",
                  "ground_shadow": "ombre_sol", "extrusion": "extrusion", "3d": "extrusion",
                  "material": "matiere", "3d_material": "matiere"}
REGLAGES_ANGLAIS = {"color": "couleur", "opacity": "opacite", "size": "taille", "blur": "taille",
                    "width": "taille", "thickness": "taille", "spread": "etendue", "choke": "etendue",
                    "blend_mode": "mode", "global_light": "global", "realistic": "realiste", "depth": "profondeur",
                    "end_color": "couleur_fin", "far_color": "couleur_fin", "from_outline": "avec_contour",
                    "direction": "angle", "soften": "adoucir", "altitude": "altitude",
                    "highlight_color": "clair", "highlight_opacity": "opacite_clair", "shade_color": "sombre",
                    "shade_opacity": "opacite_sombre", "scale": "echelle", "reverse": "inverser",
                    "gradient_type": "forme", "bevel_style": "forme", "source": "source",
                    "x": "tx", "length": "ty", "near_blur": "flou", "far_blur": "flou_loin", "fade": "estompe",
                    "material": "matiere", "detail_size": "grain", "roughness": "relief", "edge": "bord",
                    "wear": "usure", "depth_direction": "direction", "tint_amount": "teinter", "variant": "variante"}
VALEURS_ANGLAIS = {"outside": "exterieur", "center": "centre", "centre": "centre", "inside": "interieur",
                   "inner": "interne", "outer": "externe", "emboss": "estampage", "up": "haut", "down": "bas",
                   "linear": "lineaire", "radial": "radial", "edge": "bord", "multiply": "produit", "screen": "ecran",
                   "stone": "pierre", "marble": "marbre", "gold": "or", "wood": "bois", "rust": "rouille",
                   "blood": "sang"}


def outils_calques() -> list[Outil]:
    return [
        Outil("trace_lettering", "Recover a title or a logo of the image as a clean vector (SVG) layer, at the same "
              "place, sharp at any size: the letters are traced from the pixels, never redrawn or invented (no AI). "
              "Give the rectangle around it (or use the selection), with a little background around the letters and as "
              "few other things as possible. The new layer can be scaled, recoloured (color) and styled "
              "(layer_style). The image below is not changed: use ai_erase to remove the old title. Best for letters "
              "of one colour; a second colour (outline, shadow) is another call with its ink colour. The answer shows "
              "the traced letters on a plain background: check them, then undo and try again with other settings if "
              "needed.",
              _schema({"x": _i("Left"), "y": _i("Top"), "width": _i("Width"), "height": _i("Height"),
                       "ink": _s("Colour of the letters in the image, #RRGGBB (default: found automatically)"),
                       "color": _s("Colour of the new layer, #RRGGBB (default: the ink)"),
                       "tolerance": _n("0-100 (50): higher accepts shades further from the ink (worn or graded "
                                       "letters)"),
                       "smooth": _n("0-100 (30): higher smooths bumps of a compressed image, lower keeps corners"),
                       "thickness": _n("Pixels added to (or, negative, removed from) the edges, -5 to 5 (0)"),
                       "remove_specks": _n("0-100 (20): higher removes bigger isolated bits (mind dots and accents)"),
                       "name": _s("Layer name")}), True),
        Outil("layer_style", "Layer style (non-destructive effects, like the fx button of Pixane Photo): outline "
              "(stroke), drop shadow, 3D extrusion, glow, bevel, colour or gradient overlay, ground shadow. Works on "
              "text, shape and image layers; the effects follow the layer when it is resized and stay editable. "
              "Give effects (replaces the style, or adds to it with add true), or a ready-made preset, or clear. "
              "Effect types and their settings (sizes in pixels, opacity 0-100, angle in degrees counter-clockwise, "
              "0 = light from the right): stroke {color, size, position outside|center|inside, opacity}; "
              "drop_shadow {color, opacity, angle (of the light, 120 = from top left), distance, size (blur), "
              "spread, blend_mode}; extrusion {color (near the letters), end_color (far end), depth, angle "
              "(direction the depth goes, like a compass seen on the screen: 0 = right, 90 = up, 180 = left, "
              "270 = down, 225 = down left, 315 = down right, the usual 3D title), from_outline (default true: "
              "extrude the outline too), opacity}; outer_glow / inner_glow {color, size, spread, opacity}; inner_shadow {color, angle, "
              "distance, size}; bevel {bevel_style inner|outer|emboss, size, depth (%), angle, altitude, soften}; "
              "color_overlay {color, opacity, blend_mode}; gradient_overlay {colors [#RRGGBB, …] from start to end, "
              "angle (90 = bottom to top), gradient_type linear|radial, scale, reverse}; ground_shadow {opacity, "
              "x, length, near_blur, far_blur}; material {material stone|marble|metal|gold|wood|rust|blood, detail_size "
              "(px, about a third of the letter height), roughness (%), edge (px, rounded border), wear (0-100, "
              "chipped edges), depth (px, thickness), depth_direction, angle and altitude of the light, color + "
              "tint_amount (0-100), variant (another pattern)}: realistic 3D letters without AI; add a drop_shadow "
              "with distance a little larger than depth. "
              "Example of a 3D cartoon title (yellow letters, orange outline and depth): add_text color #FFD43B, "
              "then layer_style effects [{type stroke, color #E8590C, size 8}, {type extrusion, color #E8590C, "
              "end_color #9C3600, depth 16}, {type drop_shadow, distance 10, size 16, opacity 45}].",
              _schema({"index": _i("Layer index (default: the chosen layer)"),
                       "effects": {"type": "array", "items": {"type": "object"},
                                   "description": "List of effects: {type, …settings} (see above)"},
                       "add": _b("Add the effects to the layer's style instead of replacing it"),
                       "preset": _s("Ready-made style instead of effects (an unknown name returns the list)"),
                       "fill_opacity": _n("Opacity of the layer's own pixels only, 0-100 (the effects stay): 0 = only "
                                          "the outline or the shadow"),
                       "clear": _b("Remove the layer's style")}), True),
        Outil("transform_layer", "Transform one layer, like Ctrl+T: size, position, rotation, flip. The image size does "
              "not change (what goes past the edges is kept). A text layer stays editable unless it is flipped. "
              "Returns the new size and place of the layer.",
              _schema({"index": _i("Layer index (default: the chosen layer)"),
                       "width": _n("New width in pixels"), "height": _n("New height in pixels"),
                       "scale": _n("Scale in % (100 = unchanged)"),
                       "keep_ratio": _b("Keep the proportions (default true; with width and height both given, the "
                                        "layer fits inside them)"),
                       "fit": _s("Size from the image: contain (all of the layer visible), cover (fills the image, "
                                 "may go past the edges), width or height (same width / height as the image)"),
                       "x": _n("New centre, pixels from the left"), "y": _n("New centre, pixels from the top"),
                       "align": _s("Place against the image: center, top, bottom, left, right, or two of them "
                                   "(top_left…). Default with fit: center"),
                       "angle": _n("Rotate by this many degrees (clockwise, added to the current angle)"),
                       "flip": _s("horizontal or vertical")}), True),
        Outil("canvas_size", "Change the size of the canvas without stretching the content (layers keep their size; "
              "the content is placed by anchor).",
              _schema({"width": _i("New width in pixels"), "height": _i("New height in pixels"),
                       "anchor": _s("Where the content stays: center (default), top_left, top, top_right, left, "
                                    "right, bottom_left, bottom, bottom_right"),
                       "color": _s("Colour of the added area, #RRGGBB, on the bottom layer (default \"transparent\")")}),
              True),
        Outil("edit_text", "Change an existing text layer. Only the parameters given change.",
              _schema(dict({"index": _i("Index of the text layer (default: the chosen layer)")}, **TEXTE)), True),
        Outil("list_fonts", "List the font families installed on this computer, or, with family, the styles and "
              "weights of one family.",
              _schema({"filter": _s("Only families whose name contains this (e.g. condensed, serif)"),
                       "family": _s("Give the styles of this family (name, weight 100 to 900, italic)")})),
        Outil("find_fonts", "Find the fonts that look the most like the letters of the image (installed fonts, and Google "
              "Fonts if the user turned that option on): to write missing letters in the style of a title. First select the "
              "letters themselves (select, kind text, color or mask, grow 0), or give the rectangle around them. Letters that "
              "do not touch each other give a better answer. Takes a few seconds to a minute.",
              _schema({"text": _s("The letters selected, exactly as written in the image (new line between the lines)"),
                       "x": _i("Left"), "y": _i("Top"), "width": _i("Width"), "height": _i("Height"),
                       "count": _i("Number of fonts, 1 to 20 (default 8)")}, ["text"]), False),
        Outil("add_sharp_version", "Merge two versions of the same photo, without AI: the open image is large but soft, the "
              "file is sharper but smaller or square. It is placed automatically at the right spot (scale, position, slight "
              "rotation), its colours are matched to the open image and its edge fades into it. Added as a new layer. "
              "Refused if it is not the same photo.",
              _schema({"file": _s("Full path of the sharper image"),
                       "index": _i("Layer that holds the soft version (default: the chosen layer)"),
                       "feather": _n("Width of the fade at the edge, % of the size of the sharp image (default 6)"),
                       "name": _s("Name of the new layer")}, ["file"]), True),
        Outil("copy_material", "Give letters or a shape the real material of a logo (chrome, gold, chalk, fire...): real pixels of "
              "the logo are rearranged on the new letters, following the edges, the bevel and the height. No AI. In the image "
              "that holds the logo: select the logo (select text / color / mask, or a rectangle around its letters) or choose "
              "its cut-out layer, then action copy. In the image that holds the letters (text, shape or cut-out layer): "
              "action paste. A new layer is added above, the letters layer is kept hidden. Works best when the strokes have a "
              "similar shape and the logo is large and clean.",
              _schema({"action": _s("copy or paste"), "index": _i("paste: letters layer (default: the chosen layer)")}, ["action"]), True),
        Outil("import_layer", "Add an image file as a new layer of the open image (above the chosen layer). An SVG "
              "file becomes a vector layer: it keeps the SVG and is redrawn sharp at any size (transform_layer), and "
              "layer_style effects can be added to it.",
              _schema({"file": _s("Full path of the image"), "x": _n("Centre, pixels (default: centre of the image)"),
                       "width": _n("SVG: width in pixels (proportions kept)"),
                       "height": _n("SVG: height in pixels (proportions kept)"),
                       "vector": _b("SVG: keep it vector (default true); false = plain pixels"),
                       "y": _n("Centre, pixels"), "fit": _s("Optional size: contain, cover, width or height of the "
                                                            "image (the original is kept for a sharp resize later)"),
                       "name": _s("Layer name (default: the file name)")}, ["file"]), True),
        Outil("copy_layer_to", "Copy a layer into another open image (as a new layer; that image becomes the shown "
              "one). Same place if both images have the same size, else centred.",
              _schema({"index": _i("Layer index in the shown image (default: the chosen layer)"),
                       "image": _s("Name of the other open image (read_state: open_images), or its number from 0"),
                       "x": _n("Centre in the other image, pixels"), "y": _n("Centre, pixels")}, ["image"]), True),
        Outil("draw_shape", "Draw a shape on a new vector shape layer (sharp at any size, editable later in Pixane "
              "Photo: corner radius, sides, colours). For a title banner: rounded_rectangle with radius, fill_color "
              "and outline_color. Effects (shadow, 3D extrusion…) can then be added with layer_style.",
              _schema({"type": _s("line, arrow, rectangle, rounded_rectangle, ellipse, star or polygon"),
                       "x": _n("Left (shapes) or start x (line, arrow)"), "y": _n("Top, or start y"),
                       "width": _n("Width (shapes)"), "height": _n("Height (shapes)"),
                       "x2": _n("End x (line, arrow)"), "y2": _n("End y (line, arrow)"),
                       "radius": _n("rounded_rectangle: corner radius in pixels (default 18 % of the short side; "
                                    "half the height = pill shape)"),
                       "sides": _i("star: number of points, polygon: number of sides (default 5)"),
                       "fill_color": _s("Fill colour #RRGGBB or #AARRGGBB, or none"),
                       "outline_color": _s("Outline colour #RRGGBB, or none"),
                       "color": _s("Old way: one colour (#RRGGBB, default black), used for the fill if fill is true, "
                                   "else for the outline"),
                       "fill": _b("Old way, with color: filled (default false = outline only)"),
                       "thickness": _n("Line or outline thickness in pixels (default 4)"),
                       "opacity": _n("0 to 100 (default 100)"), "name": _s("Layer name")}, ["type", "x", "y"]), True),
        Outil("ai_outpaint", "AI (outpainting): make the canvas bigger and let the AI continue the picture beyond its "
              "edges (e.g. 1920 x 1080 from a square image). Give the new width / height, or the pixels to add on "
              "each side. A layer that does not cover the whole image (a square cover placed in a 16:9 image) is also "
              "continued into the empty part around it: give its index and fill_canvas true to do only that, without "
              "changing the image size. Proposals are made: see the choose parameter.",
              _schema({"width": _i("New canvas width"), "height": _i("New canvas height"),
                       "anchor": _s("Where the original stays when width / height are given: center (default), "
                                    "left, right, top, bottom, top_left…"),
                       "top": _i("Pixels added at the top"), "bottom": _i("Pixels added at the bottom"),
                       "left": _i("Pixels added on the left"), "right": _i("Pixels added on the right"),
                       "index": _i("Layer to continue (default: the chosen layer, or the whole image if it has one "
                                   "layer)"),
                       "fill_canvas": _b("Fill the empty (transparent) part around the layer up to the image edges, "
                                         "without changing the image size"),
                       "keep_edge_tone": _b("Keep the light and colours of the addition close to those of the edge of the "
                                            "original (floor, wall, paper, smoke). Default false: better for a sky or a "
                                            "scene whose colours change"),
                       "without_ai": _b("Continue only the background, by calculation (plain colour, gradient, wall, paper, with "
                                        "the grain of the photo): a few seconds, nothing is invented, the AI engine is not "
                                        "needed, the result is applied directly (undo to go back). Refused if a subject "
                                        "touches the edge to continue. Check it with view_image and seams true"),
                       "proposals": _i("How many proposals to draw, 1 to 3 (default: the user's setting). 1 is by far the "
                                       "quickest; more_proposals adds another one later"),
                       "prompt": _s("Optional description of the SCENERY to continue (any language): colours, "
                                    "material, light, e.g. \"plain red background with soft grain\". Never name a "
                                    "person or object already in the picture (a singer, a leather cuff): the AI adds "
                                    "copies of it on the sides (look-alikes, extra arms). Describe only what should "
                                    "be there: negations (\"no people\") are removed, the AI would read them as a "
                                    "request; invented people and fake text are checked automatically. Empty is often "
                                    "best. On a dark, plain or nearly plain background (paper, scanned cover) a "
                                    "\"Fond prolongé\" proposal made without AI is added: compare it first"),
                       "repair_edges": _b("Also redraw a damaged or blurred border of the photo if one is found "
                                          "(default true)"), **CHOIX}), True),
        Outil("ai_fill", "AI: fill the selection (select first) with what the prompt describes, or, without a prompt, "
              "with what suits the surroundings. On a plain colour, a gradient or paper, a \"Lisse (sans IA)\" "
              "proposal (smooth fill from the edge of the selection, with the grain around) is added, and every "
              "proposal has its tone matched to the surroundings at the edge. Proposals are made: see the choose "
              "parameter.",
              _schema({"prompt": _s("What to paint in the selection (any language; empty = match the "
                                    "surroundings). Describe only what should be there: negations (\"no people\") "
                                    "are removed, the AI would read them as a request"),
                       "texture": _b("Just continue the surrounding background or texture (paper, wall, grain, "
                                     "sky): the prompt is ignored, nothing is painted as an object; a \"Texture from "
                                     "nearby\" proposal made without AI is added"), **CHOIX}), True),
        Outil("ai_edit", "AI (Flux Kontext): change the picture by an instruction (\"make it night\", \"remove the "
              "glasses\", \"turn the car red\"…), inside the selection if there is one. Proposals are made: see the "
              "choose parameter.",
              _schema({"instruction": _s("What to change (any language; English works best)"),
                       "proposals": _i("Number of proposals, 1 to 4 (default 2)"), **CHOIX}, ["instruction"]), True),
        Outil("ai_colorize", "AI: colorize a black and white photo. Proposals are made: see the choose parameter.",
              _schema(dict(CHOIX)), True),
        Outil("ai_sharpen", "AI: make the chosen layer sharper (inside the selection if any). Proposals are made: see "
              "the choose parameter.", _schema(dict(CHOIX)), True),
        Outil("ai_select_sky", "AI: select the sky of the image (the selection replaces the current one).", {}, True),
        Outil("ai_remove_people", "AI: find the people in the image; a window opens where the user ticks the ones to "
              "remove, then the background behind them is rebuilt.", _schema(dict(CHOIX)), True),
        # fenêtre des propositions laissée ouverte pour l'assistant (choose = assistant)
        Outil("view_proposal", "Look at one proposal of the open proposals window, whole or a region at 100 % (to "
              "check details: edges, leftovers, texture).",
              _schema({"n": _i("Proposal number (1 = first; 0 = the image before)"), "x": _i("Region left"),
                       "y": _i("Region top"), "width": _i("Region width"), "height": _i("Region height")}, ["n"])),
        Outil("pick_proposal", "Apply one proposal of the open proposals window (closes it). The user can still undo "
              "it or refuse it in the panel \"Changements de l'assistant\".",
              _schema({"n": _i("Proposal number (1 = first)")}, ["n"]), True),
        Outil("more_proposals", "Compute more proposals in the open window: new ones from the original image, or, with "
              "from, variants of one proposal (same overall shape, different details). Returns the picture of all "
              "proposals.",
              _schema({"from": _i("Make variants of this proposal (only for tools that allow it: erase, fill, "
                                  "outpaint)"),
                       "closeness": _i("With from: 0 = very close to it, 100 = freer (default 50)")})),
        Outil("mix_proposals", "Make one more proposal from the good parts of several, without any new computation: the "
              "left side of one and the right side of another (perfect after ai_outpaint: the original picture between "
              "them is the same in all), or rectangles taken from others (edges blended inside the rectangle). The "
              "result is added at the end of the list; check it with view_proposal, then pick_proposal.",
              _schema({"base": _i("Proposal to start from (default: the first one named in left, right, top, bottom)"),
                       "left": _i("Take the left half from this proposal"),
                       "right": _i("Take the right half from this proposal"),
                       "top": _i("Take the top half from this proposal"),
                       "bottom": _i("Take the bottom half from this proposal"),
                       "areas": {"type": "array", "items": {"type": "object"},
                                 "description": "Rectangles taken from other proposals: [{from, x, y, width, height}, …] "
                                                "in pixels, same coordinates as view_proposal"},
                       "blend": _i("Width of the soft edge in pixels (default 24)")})),
        Outil("cancel_proposals", "Close the open proposals window without changing anything. Also works while "
              "an AI tool is computing: it stops the computation. With keep_ready (outpainting that lasts too long "
              "on its checks): the checks stop and the proposals already made are given.",
              _schema({"keep_ready": _b("While computing: stop the checks only, and get what is ready")})),
    ]


class OutilsCalques:
    """Mélangé à PiloteAssistant (assistant_outils.py) : utilise self.f, _doc, _index, _pousser, _attendre…"""

    _avant_force = None             # (pile, index) : changement fait dans une autre image (copy_layer_to)

    # ------------------------------------------------------------------ aides
    def _indice(self, a: dict) -> int:
        doc = self._doc()
        return self._index(a) if a.get("index") is not None else doc.actif

    def _modifiable(self, i: int):
        c = self._doc().calques[i]
        if c.verrou:
            raise Echec(f"Layer « {c.nom} » is locked: the user must unlock it (padlock in the Layers panel) first.")
        if c.special:
            raise Echec(f"Layer « {c.nom} » is a group or an adjustment layer: it has no pixels.")
        return c

    @staticmethod
    def _couleur(v, transparent: bool = False) -> QColor | None:
        s = str(v).strip()
        if transparent and s.lower() in ("transparent", "none", ""):
            return None
        q = QColor(s)
        if not q.isValid():
            raise Echec(f"Colour not understood: {s} (use #RRGGBB).")
        return q

    @staticmethod
    def _mots(v) -> set:
        mots = set(str(v or "").lower().replace("-", "_").replace(" ", "_").split("_")) - {""}
        inconnus = mots - PLACES
        if inconnus:
            raise Echec(f"Unknown place: {', '.join(sorted(inconnus))}. Use center, top, bottom, left, right.")
        return mots

    @staticmethod
    def _taille_ajustee(fit: str, lw: float, lh: float, W: int, H: int) -> float:
        k = {"contain": min(W / lw, H / lh), "cover": max(W / lw, H / lh), "width": W / lw, "height": H / lh}.get(fit)
        if k is None:
            raise Echec("fit must be contain, cover, width or height.")
        return k

    def _transformation(self, i: int):
        """La Transformation (comme Ctrl+T) du calque entier i, depuis sa meilleure version s'il en a une."""
        from .document import FORMAT_CALQUE, image_entiere, origine_valide, tableau, transformation_depuis, vectoriel
        from .transformation import Transformation
        doc = self._doc()
        c = doc.calques[i]
        if c.texte is not None and c.texte.texte.strip():
            t = Transformation.de_texte(c.texte)
        elif (o := origine_valide(c)) is not None:
            t = transformation_depuis(o)
        else:
            img, ox, oy = image_entiere(c)
            alpha = tableau(img.convertToFormat(FORMAT_CALQUE))[:, :, 3]
            ys, xs = (alpha > 0).nonzero()
            if not len(ys):
                raise Echec(f"Layer « {c.nom} » is empty: nothing to transform.")
            from PySide6.QtCore import QRect
            rect = QRect(int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
            t = Transformation(img, rect, None, QPoint(ox, oy))
            if vectoriel(c):
                t.depart_pinceau = QPointF(ox + rect.x(), oy + rect.y())
        t.echelle_depart = abs(t.sx * t.sy) or 1.0
        return t

    def _place(self, i: int) -> str:
        doc = self._doc()
        r = doc.bornes([i])
        if r is None:
            return f"Layer {i} ({doc.calques[i].nom}) is empty."
        W, H = doc.taille()
        return (f"Layer {i} ({doc.calques[i].nom}): {r.width()} x {r.height()} px, top-left {r.x()},{r.y()}, centre "
                f"{r.x() + r.width() / 2:.0f},{r.y() + r.height() / 2:.0f} (image {W} x {H} px).")

    # ------------------------------------------------------------------ transformer un calque
    def _transform_layer(self, a: dict) -> Reponse:
        doc = self._doc()
        i = self._indice(a)
        self._modifiable(i)
        W, H = doc.taille()
        t = self._transformation(i)
        lw, lh = abs(t.sx) * t.bw, abs(t.sy) * t.bh               # taille actuelle (sans la rotation)
        kx = ky = 1.0
        fit = str(a.get("fit") or "").lower()
        if fit:
            kx = ky = self._taille_ajustee(fit, lw, lh, W, H)
        elif a.get("scale") is not None:
            kx = ky = float(a["scale"]) / 100
        elif a.get("width") or a.get("height"):
            kw = float(a["width"]) / lw if a.get("width") else None
            kh = float(a["height"]) / lh if a.get("height") else None
            if a.get("keep_ratio", True) is not False:
                kx = ky = min(k for k in (kw, kh) if k is not None)
            else:
                kx, ky = kw or 1.0, kh or 1.0
        if kx <= 0 or ky <= 0 or max(lw * kx, lh * ky) > 30000 or min(lw * kx, lh * ky) < 1:
            raise Echec("The new size must be between 1 and 30000 pixels.")
        t.sx *= kx
        t.sy *= ky
        flip = str(a.get("flip") or "").lower()
        if flip == "horizontal":
            t.sx = -t.sx
        elif flip == "vertical":
            t.sy = -t.sy
        elif flip:
            raise Echec("flip must be horizontal or vertical.")
        if a.get("angle"):
            t.angle += float(a["angle"])
        hw, hh = abs(t.sx) * t.bw / 2, abs(t.sy) * t.bh / 2      # demi-taille du cadre tourné
        r = math.radians(t.angle)
        ex = abs(hw * math.cos(r)) + abs(hh * math.sin(r))
        ey = abs(hw * math.sin(r)) + abs(hh * math.cos(r))
        cx, cy = t.centre.x(), t.centre.y()
        mots = self._mots(a.get("align") or ("center" if fit else ""))
        milieu = bool(mots & {"center", "centre", "middle"})
        if "left" in mots:
            cx = ex
        elif "right" in mots:
            cx = W - ex
        elif milieu:
            cx = W / 2
        if "top" in mots:
            cy = ey
        elif "bottom" in mots:
            cy = H - ey
        elif milieu:
            cy = H / 2
        if a.get("x") is not None:
            cx = float(a["x"])
        if a.get("y") is not None:
            cy = float(a["y"])
        if (kx, ky) == (1.0, 1.0) and not flip and not a.get("angle") and (cx, cy) == (t.centre.x(), t.centre.y()):
            raise Echec("Nothing to change: give a size (width, height, scale, fit), a place (x, y, align), angle or "
                        "flip.")
        t.centre = QPointF(cx, cy)
        apres, titre = self.f.etat_transfo(t, i)
        self._pousser(apres, titre)
        return Reponse("Done. " + self._place(i))

    # ------------------------------------------------------------------ zone de travail
    def _canvas_size(self, a: dict) -> Reponse:
        from .fenetre import CommandeZoneTravail
        doc = self._doc()
        self._sans_cadenas(tous=True)
        w, h = doc.taille()
        W, H = int(a.get("width") or w), int(a.get("height") or h)
        if not (1 <= W <= 30000 and 1 <= H <= 30000):
            raise Echec("Width and height must be between 1 and 30000 pixels.")
        if (W, H) == (w, h):
            raise Echec(f"The canvas is already {w} x {h} px.")
        mots = self._mots(a.get("anchor") or "center")
        dx = 0 if "left" in mots else W - w if "right" in mots else (W - w) // 2
        dy = 0 if "top" in mots else H - h if "bottom" in mots else (H - h) // 2
        couleur = self._couleur(a.get("color", "transparent"), transparent=True)
        avant = doc.etat()
        apres = doc.etat_zone_travail(W, H, dx, dy, couleur)
        decales = [(s, v + (dy if s == "h" else dx)) for s, v in doc.reperes]
        self.f.historique.push(CommandeZoneTravail(doc, avant, apres, tr("Taille de la zone de travail"),
                                                   doc.reperes, decales))
        return Reponse(f"Canvas {w} x {h} -> {W} x {H} px; the content moved by {dx},{dy} px.")

    # ------------------------------------------------------------------ style de calque
    def _layer_style(self, a: dict) -> Reponse:
        from . import styles
        doc = self._doc()
        i = int(a["index"]) if a.get("index") is not None else doc.actif
        if not 0 <= i < len(doc.calques):
            raise Echec(f"Layer index out of range (0 to {len(doc.calques) - 1}).")
        c = doc.calques[i]
        if c.special:
            raise Echec(f"Layer « {c.nom} » is a group or an adjustment layer: it has no style.")
        if c.verrou:
            raise Echec(f"Layer « {c.nom} » is locked.")
        if a.get("clear"):
            self._pousser(doc.etat_calque_modifie(i, style=None), tr("Enlever le style"))
            return Reponse(f"Style of layer {i} removed.")
        prets = dict(styles.styles_prets())
        if a.get("preset"):
            nom = str(a["preset"]).strip().lower()
            trouve = next((v for k, v in prets.items() if k.lower() == nom), None)
            if trouve is None:
                raise Echec(f"Unknown preset. Presets: {', '.join(prets)}.")
            st = trouve
        else:
            effets = a.get("effects")
            if not effets and a.get("fill_opacity") is None:
                raise Echec("Give effects, preset, fill_opacity or clear.")
            nouveaux = tuple(self._effet_style(e) for e in effets or [])
            base = c.style if (a.get("add") or not effets) and c.style is not None else styles.Style()
            st = replace(base, effets=base.effets + nouveaux)
        if a.get("fill_opacity") is not None:
            st = replace(st, remplissage=max(0.0, min(1.0, float(a["fill_opacity"]) / 100)))
        self._pousser(doc.etat_calque_modifie(i, style=st), tr("Style du calque"))
        noms = ", ".join(e.type for e in st.effets if e.actif) or "none"
        return Reponse(f"Style of layer {i} ({c.nom}): {noms}; fill {round(st.remplissage * 100)} %. "
                       "Look at it with view_image.")

    def _effet_style(self, e) -> "object":
        from . import styles
        if not isinstance(e, dict) or not e.get("type"):
            raise Echec("Each effect needs a type (stroke, drop_shadow, extrusion, outer_glow, bevel…).")
        brut = str(e["type"]).strip().lower().replace("-", "_").replace(" ", "_")
        type_ = EFFETS_ANGLAIS.get(brut, brut)
        if type_ not in styles.TYPES:
            raise Echec(f"Unknown effect type: {e['type']}. Types: {', '.join(EFFETS_ANGLAIS)}.")
        connus = {r[0]: r for r in styles.REGLAGES[type_]}
        reglages = {}
        for cle, v in e.items():
            if cle == "type":
                continue
            if cle == "colors" and type_ == "degrade":
                cols = [self._couleur(x).name() for x in (v or [])]
                if len(cols) < 2:
                    raise Echec("A gradient needs at least 2 colors.")
                reglages["degrade"] = styles._points(*[(c, k / (len(cols) - 1)) for k, c in enumerate(cols)])
                continue
            nom = REGLAGES_ANGLAIS.get(cle, cle)
            if type_ == "ombre_sol" and cle == "size":
                nom = "flou"
            if nom not in connus:
                raise Echec(f"{e['type']}: unknown setting {cle}. Settings: "
                            f"{', '.join(k for k, v2 in REGLAGES_ANGLAIS.items() if v2 in connus) or ', '.join(connus)}.")
            genre = connus[nom][2]
            if genre == "couleur":
                v = self._couleur(v).name()
            elif genre == "case":
                v = bool(v)
            elif genre == "choix":
                v = VALEURS_ANGLAIS.get(str(v).lower(), str(v).lower())
                if v not in connus[nom][4]:
                    raise Echec(f"{e['type']}.{cle}: {v} is not one of {', '.join(connus[nom][4])}.")
            else:
                v = float(v)
                if len(connus[nom]) > 5:
                    v = max(connus[nom][4], min(connus[nom][5], v))
            reglages[nom] = v
        if "angle" in reglages and "global" in connus:
            reglages["global"] = False                  # angle donné : pas la lumière commune
        return styles.Effet.nouveau(type_, **reglages)

    # ------------------------------------------------------------------ texte
    def _texte_change(self, t, a: dict):
        """Le texte t avec les paramètres donnés (les autres gardés)."""
        ch = {}
        if a.get("text") is not None:
            texte = str(a["text"]).replace("\\n", "\n")
            if not texte.strip():
                raise Echec("The text is empty.")
            ch["texte"] = texte
        for cle, champ in (("x", "x"), ("y", "y"), ("angle", "angle")):
            if a.get(cle) is not None:
                ch[champ] = float(a[cle])
        if a.get("size"):
            if not 1 <= float(a["size"]) <= 5000:
                raise Echec("size must be between 1 and 5000 pixels.")
            ch["taille"] = float(a["size"])
        if a.get("color"):
            ch["couleur"] = self._couleur(a["color"]).name(QColor.HexArgb)
        if a.get("font"):
            police = str(a["font"])
            familles = {f.lower(): f for f in QFontDatabase.families()}
            if police.lower() not in familles:
                raise Echec(f"Font not installed: {police} (see list_fonts).")
            ch["police"] = familles[police.lower()]
        if a.get("bold") is not None:
            ch["gras"] = bool(a["bold"])
            ch["graisse"] = 0
        if a.get("weight") not in (None, ""):
            g = GRAISSES.get(str(a["weight"]).strip().lower().replace("-", "").replace(" ", ""))
            if g is None:
                try:
                    g = int(round(float(a["weight"]) / 100)) * 100
                except ValueError:
                    g = 0
            if not 100 <= g <= 900:
                raise Echec("weight must be 100 to 900, or thin, extralight, light, regular, medium, semibold, bold, "
                            "extrabold, black.")
            ch["graisse"], ch["gras"] = g, g >= 600
        if a.get("cap_height"):
            from .texte import police as police_texte
            from PySide6.QtGui import QFontMetricsF
            essai = replace(t, **{**ch, "taille": 1000.0})
            cap = QFontMetricsF(police_texte(essai)).capHeight()
            if cap <= 0:
                raise Echec("This font does not give its capital height: use size.")
            taille_cap = float(a["cap_height"]) * 1000 / cap
            if not 1 <= taille_cap <= 5000:
                raise Echec("cap_height is too small or too big.")
            ch["taille"] = round(taille_cap, 2)
        if a.get("italic") is not None:
            ch["italique"] = bool(a["italic"])
        if a.get("line_spacing") is not None:
            ch["interligne"] = max(0.1, min(10.0, float(a["line_spacing"])))
        if a.get("align"):
            al = ALIGNEMENTS.get(str(a["align"]).lower())
            if al is None:
                raise Echec("align must be left, center or right.")
            ch["alignement"] = al
        taille = ch.get("taille", t.taille)
        if a.get("letter_spacing") is not None:                  # px -> % de la taille (comme le panneau Texte)
            ch["lettres"] = float(a["letter_spacing"]) * 100 / taille
        if a.get("width_scale") is not None:
            ch["echelle_h"] = max(10.0, min(400.0, float(a["width_scale"])))
        self._effets_texte(t, a, ch, taille)
        nouveau = replace(t, **ch)
        if a.get("path") is not None:
            from .texte import trace_depuis
            pts = a["path"]
            if not pts:
                nouveau = replace(nouveau, trace=())
            else:
                try:
                    points = [QPointF(float(p[0]), float(p[1])) for p in pts]
                except (TypeError, ValueError, IndexError):
                    raise Echec("path must be a list of [x, y] points.")
                if len(points) < 2:
                    raise Echec("path needs at least 2 points.")
                nouveau = replace(nouveau, trace=trace_depuis(nouveau, points), courbe=0.0)
        if a.get("path_start") is not None:
            nouveau = replace(nouveau, trace_debut=max(0.0, min(100.0, float(a["path_start"]))))
        self._avis_police = self._graisse_absente(nouveau)
        return nouveau

    def _effets_texte(self, t, a: dict, ch: dict, taille: float):
        """Contour, ombre, fond et courbe du texte (pixels -> % de la taille, comme le panneau Texte)."""
        pct = lambda px: float(px) * 100 / max(1e-3, taille)

        def teinte(v, alpha=None):
            c = self._couleur(v)
            if alpha is not None:
                c.setAlphaF(max(0.0, min(1.0, float(alpha) / 100)))
            return c.name(QColor.HexArgb)

        def aucun(v):
            return str(v).strip().lower() in ("none", "transparent", "")
        if a.get("outline_color") is not None:
            if aucun(a["outline_color"]):
                ch["contour"] = False
            else:
                ch["contour"], ch["contour_couleur"] = True, teinte(a["outline_color"])
        if a.get("outline_width") is not None:
            if float(a["outline_width"]) <= 0:
                ch["contour"] = False
            else:
                ch["contour_epaisseur"] = pct(a["outline_width"])
                ch.setdefault("contour", True)
        ombre = [k for k in ("shadow_color", "shadow_opacity", "shadow_distance", "shadow_angle", "shadow_blur")
                 if a.get(k) is not None]
        if ombre:
            ch["ombre"] = True
            if a.get("shadow_color") is not None or a.get("shadow_opacity") is not None:
                ancienne = QColor(t.ombre_couleur)
                base = a.get("shadow_color") or ancienne.name()
                op = a.get("shadow_opacity")
                ch["ombre_couleur"] = teinte(base, op if op is not None else
                                             (ancienne.alphaF() * 100 if a.get("shadow_color") is None else 70))
            if a.get("shadow_distance") is not None:
                ch["ombre_distance"] = pct(a["shadow_distance"])
            if a.get("shadow_angle") is not None:
                ch["ombre_direction"] = float(a["shadow_angle"]) % 360
            if a.get("shadow_blur") is not None:
                ch["ombre_flou"] = pct(max(0.0, float(a["shadow_blur"])))
        if a.get("shadow") is not None:
            ch["ombre"] = bool(a["shadow"])
        fond = [k for k in ("background_color", "background_padding", "background_radius") if a.get(k) is not None]
        if fond:
            ch["fond"] = True
            if a.get("background_color") is not None:
                if aucun(a["background_color"]):
                    ch["fond"] = False
                else:
                    ch["fond_couleur"] = teinte(a["background_color"])
            if a.get("background_padding") is not None:
                ch["fond_marge"] = pct(max(0.0, float(a["background_padding"])))
            if a.get("background_radius") is not None:
                ch["fond_arrondi"] = pct(max(0.0, float(a["background_radius"])))
        if a.get("background") is not None:
            ch["fond"] = bool(a["background"])
        if a.get("curve") is not None:
            ch["courbe"] = max(-360.0, min(360.0, float(a["curve"])))
            if ch["courbe"]:
                ch["trace"] = ()

    @staticmethod
    def _graisse_absente(t) -> str:
        """Graisse demandée sans fichier dans la famille installée (Montserrat sans Bold : Windows fabrique un faux
        gras, à peine plus épais) : l'assistant est prévenu, avec les graisses qui existent."""
        voulu = int(t.graisse) if 100 <= int(t.graisse or 0) <= 900 else (700 if t.gras else 0)
        if not voulu:
            return ""
        styles = [(s, int(QFontDatabase.weight(t.police, s))) for s in QFontDatabase.styles(t.police)
                  if bool(QFontDatabase.italic(t.police, s)) == bool(t.italique)]
        if not styles or any(abs(g - voulu) <= 50 for _s, g in styles):
            return ""
        autres = sorted({f for f in QFontDatabase.families() if f.lower().startswith(t.police.lower() + " ")})
        return (f" Warning: the installed font {t.police} has no file for weight {voulu}; Windows draws a fake one "
                f"(hardly bolder). Its real weights: {', '.join(f'{s} {g}' for s, g in styles)}"
                + (f"; related families: {', '.join(autres[:8])}" if autres else "")
                + ". Pick one of these, or another font (list_fonts).")

    def _edit_text(self, a: dict) -> Reponse:
        doc = self._doc()
        i = self._indice(a)
        c = doc.calques[i]
        if c.texte is None:
            raise Echec(f"Layer {i} ({c.nom}) is not a text layer (read_state: kind).")
        if c.verrou:
            raise Echec(f"Layer « {c.nom} » is locked.")
        t = self._texte_change(c.texte, a)
        if t == c.texte:
            raise Echec("Nothing to change: give at least one parameter.")
        self._pousser(doc.etat_texte_modifie(i, t), tr("Modifier le texte"))
        return Reponse(f"Text layer {i} changed. " + self._place(i) + getattr(self, "_avis_police", ""))

    def _list_fonts(self, a: dict) -> Reponse:
        if a.get("family"):
            familles = {f.lower(): f for f in QFontDatabase.families()}
            fam = familles.get(str(a["family"]).lower())
            if fam is None:
                raise Echec(f"Font not installed: {a['family']} (see list_fonts).")
            styles = [{"style": s, "weight": int(QFontDatabase.weight(fam, s)), "italic": QFontDatabase.italic(fam, s)}
                      for s in QFontDatabase.styles(fam)]
            return Reponse(json.dumps({"family": fam, "styles": styles}, ensure_ascii=False)
                           + " Use weight (and italic) in add_text / edit_text to get one of these styles.")
        filtre = str(a.get("filter") or "").lower()
        familles = sorted({f for f in QFontDatabase.families() if not f.startswith("@") and filtre in f.lower()},
                          key=str.lower)
        plus = "" if len(familles) <= 600 else f" (first 600 of {len(familles)}: give a filter)"
        return Reponse(json.dumps({"count": len(familles), "fonts": familles[:600]}, ensure_ascii=False) + plus)

    # ------------------------------------------------------------------ importer, copier
    def _trace_lettering(self, a: dict) -> Reponse:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QColor, QImage, QPainter
        from . import lettrage
        from .fenetre import CommandeEtat
        from .lettrage_fenetre import etat_pose, zone_de
        from .svg import rendeur
        doc = self._doc()
        rect = None
        if any(a.get(k) is not None for k in ("x", "y", "width", "height")):
            q = self._rect(a)
            rect = (q.x(), q.y(), q.width(), q.height())
        elif doc.selection_vide():
            raise Echec("Give x, y, width and height, or select the title first.")
        z = zone_de(doc, rect)
        if z is None:
            raise Echec("This area is outside the image.")
        rgb, dedans, x, y = z

        def couleur(cle):
            if not a.get(cle):
                return None
            c = QColor(str(a[cle]))
            if not c.isValid():
                raise Echec(f"{cle} must be a colour such as #FF8800.")
            return c

        def nombre(cle, defaut, mini, maxi):
            v = a.get(cle)
            return defaut if v is None else max(mini, min(maxi, float(v)))
        encre = couleur("ink")
        res = lettrage.relever(rgb, dedans, None if encre is None else (encre.red(), encre.green(), encre.blue()),
                               nombre("tolerance", 50, 0, 100), nombre("smooth", 30, 0, 100),
                               nombre("thickness", 0, -5, 5), nombre("remove_specks", 20, 0, 100))
        if res is None:
            raise Echec("No letter found here: give the ink colour, or a rectangle closer to the title.")
        trouvee, neuve = res["encre"], couleur("color")
        if neuve is not None:
            res["svg"] = res["svg"].replace(f'fill="{trouvee}"', f'fill="{neuve.name()}"', 1)
        self.f.historique.push(CommandeEtat(doc, doc.etat(), etat_pose(
            doc, res, x, y, str(a.get("name") or tr("Lettrage")), bool(a.get("name"))),
            tr("Récupérer un lettrage")))
        h, w = rgb.shape[:2]
        k = min(3.0, 1200 / w, 800 / h)
        vue = QImage(max(1, round(w * k)), max(1, round(h * k)), QImage.Format_ARGB32_Premultiplied)
        clair = QColor(neuve or trouvee).lightness() > 130
        vue.fill(QColor("#2b2f38" if clair else "#f4f4f4"))
        p = QPainter(vue)
        p.setRenderHint(QPainter.Antialiasing)
        rendeur(res["svg"].encode("utf-8")).render(p, QRectF(vue.rect()))
        p.end()
        from .assistant_outils import _png
        ys, xs = (res["masque"] > 0.5).nonzero()
        return Reponse(f"Vector layer {doc.actif} « {doc.calque_actif.nom} » made from the area {x},{y} {w} x {h}: "
                       f"{res['formes']} shape(s), ink {trouvee}, letters from {x + int(xs.min())},{y + int(ys.min())} to "
                       f"{x + int(xs.max()) + 1},{y + int(ys.max()) + 1}. Shown here alone on a plain background.",
                       png=_png(vue))

    def _find_fonts(self, a: dict) -> Reponse:
        import numpy as np
        from . import polices_google, polices_semblables
        from .document import masque
        doc = self._doc()
        texte = "\n".join(l.strip() for l in str(a.get("text") or "").split("\n") if l.strip())
        if not texte:
            raise Echec("Give text: the letters as they are written in the image.")
        if all(a.get(k) is not None for k in ("x", "y", "width", "height")):
            m, _dit = self._forme_exacte("text", dict(a, grow=0))
        else:
            if doc.selection_vide():
                raise Echec("Select the letters first (select, kind text, color or mask), or give their rectangle.")
            m = masque(doc.selection)
        ys, xs = np.nonzero(m > 127)
        if len(ys) < 30:
            raise Echec("The selection is too small.")
        zone = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        if (zone > 127).mean() > 0.85:
            raise Echec("The selection is a full block: select the letters themselves (select, kind text, color or mask).")
        infos = {}

        def progres(_fait, _total):
            QApplication.processEvents(QEventLoop.ExcludeUserInputEvents)
            return True
        try:
            trouvees = polices_semblables.chercher(zone, texte, max(1, min(20, int(a.get("count") or 8))), progres, infos=infos)
        finally:
            polices_google.liberer()
        if not trouvees:
            raise Echec("No font could be compared: check text and the selection.")
        liste = [{"font": r.famille, "bold": r.gras, "italic": r.italique, "score": r.score,
                  **({"installed": False} if r.google else {})} for r in trouvees]
        dit = "" if infos.get("lettre_par_lettre") else (" The letters could not be separated (they touch, or text is not what is "
                                                         "selected): less reliable, compared as a block.")
        return Reponse(json.dumps({"compared_text": infos.get("texte", texte), "fonts": liste}, ensure_ascii=False)
                       + " score: 100 = same shapes. Check by writing the word with add_text next to the original." + dit)

    def _add_sharp_version(self, a: dict) -> Reponse:
        import numpy as np
        from . import fusion_versions
        from .document import FORMAT_CALQUE, FORMAT_IMAGE, Document, a_plat, tableau
        doc = self._doc()
        if a.get("index") is not None:
            self._choose_layer({"index": a["index"]})
        chemin = Path(str(a["file"]))
        if not chemin.is_file():
            raise Echec(f"File not found: {chemin}")
        try:
            nette = a_plat(tableau(Document.ouvrir(chemin).image.convertToFormat(FORMAT_IMAGE)))
        except Exception as e:  # noqa: BLE001 (format illisible : dit à l'assistant)
            raise Echec(f"Could not read {chemin.name}: {e}")
        large = a_plat(tableau(doc.base_ia().convertToFormat(FORMAT_IMAGE)))
        fondu = float(a["feather"]) / 100 if a.get("feather") is not None else 0.06
        try:
            rgba, i = fusion_versions.fusionner(large, nette, max(0.0, min(0.4, fondu)))
        except fusion_versions.PasLaMeme:
            raise Echec(f"{chemin.name} could not be placed on the open image: it does not look like the same photo.")
        h, w = rgba.shape[:2]
        rgba = np.ascontiguousarray(rgba)
        img = QImage(rgba.data, w, h, w * 4, QImage.Format_RGBA8888).copy().convertToFormat(FORMAT_CALQUE)
        apres = doc.etat_coller(img, QPoint(0, 0), str(a.get("name") or chemin.stem))
        self._pousser(apres, tr("Version nette ajoutée"))
        x, y, l, ht = i["place"]
        conseil = (" It is NOT sharper than the open image there: undo unless you want it anyway." if i["detail"] < 1.05 else "")
        return Reponse(f"{chemin.name} placed at {x},{y} {l} x {ht} px (scale {i['echelle']:.3f}, similarity "
                       f"{100 * i['ressemblance']:.0f} %, average colour change {i['couleur']:.1f} / 255, detail x "
                       f"{i['detail']:.1f}).{conseil} Check with view_image, seams true. " + self._place(doc.actif))

    def _copy_material(self, a: dict) -> Reponse:
        from . import matiere_logo, matiere_logo_menu as menu
        doc = self._doc()
        action = str(a["action"]).lower()
        if action not in ("copy", "paste"):
            raise Echec("action: copy or paste.")
        if action == "copy":
            try:
                m = menu.prendre(doc)
            except menu.Refus:
                raise Echec("No logo found: select its letters or shape first (select, kind text, color or mask), or choose a "
                            "cut-out layer with nothing selected.")
            self.f._matiere_copiee = m
            menu.montrer(self.f)
            return Reponse(f"Material copied ({int((m.logo > 0.5).sum())} px). Now choose the letters layer, in this image or another "
                           "one, and call copy_material paste.")
        m = getattr(self.f, "_matiere_copiee", None)
        if m is None:
            raise Echec("Nothing copied yet: copy_material copy first.")
        if a.get("index") is not None:
            self._choose_layer({"index": a["index"]})
        index = doc.actif
        try:
            alpha = menu.lettres_de(doc, index)
        except menu.Refus:
            raise Echec("This layer has no transparent parts: choose a text, shape or cut-out layer.")
        try:
            rgb = matiere_logo.copier(m.rgb, m.logo, alpha, menu.Respire())
        except ValueError as e:
            raise Echec(str(e))
        self._pousser(menu.etat_pose(doc, index, rgb, alpha), tr("Coller la matière sur ce calque"))
        return Reponse("Material pasted on a new layer; the letters layer is hidden below. Check with view_image at 100 %. "
                       + self._place(doc.actif))

    def _import_layer(self, a: dict) -> Reponse:
        from .document import FORMAT_CALQUE, Document, Origine, attacher_origine
        from .transformation import redimensionner
        doc = self._doc()
        chemin = Path(str(a["file"]))
        if not chemin.is_file():
            raise Echec(f"File not found: {chemin}")
        from . import svg as module_svg
        if module_svg.est_svg(chemin) and a.get("vector", True):
            return self._import_svg(chemin, a)
        try:
            img = Document.ouvrir(chemin).image.convertToFormat(FORMAT_CALQUE)
        except Exception as e:  # noqa: BLE001 (format illisible : dit à l'assistant)
            raise Echec(f"Could not read {chemin.name}: {e}")
        if img.isNull():
            raise Echec(f"Could not read {chemin.name}.")
        W, H = doc.taille()
        cx = float(a["x"]) if a.get("x") is not None else W / 2
        cy = float(a["y"]) if a.get("y") is not None else H / 2
        fit = str(a.get("fit") or "").lower()
        original, k = img, 1.0
        if fit:
            k = self._taille_ajustee(fit, img.width(), img.height(), W, H)
            img = redimensionner(original, max(1, round(img.width() * k)),
                                 max(1, round(img.height() * k))).convertToFormat(FORMAT_CALQUE)
        place = QPoint(round(cx - img.width() / 2), round(cy - img.height() / 2))
        nom = str(a.get("name") or chemin.stem)
        libre = nom not in {c.nom for c in doc.calques}
        apres = doc.etat_coller(img, place, nom)
        calques = list(apres[0])
        if libre:                                         # nom gardé tel quel s'il est libre
            calques[apres[1]] = replace(calques[apres[1]], nom=nom)
        if fit and abs(k - 1) > 1e-6:                    # meilleure version gardée (réagrandir sans perte)
            calques[apres[1]] = attacher_origine(calques[apres[1]], Origine(original, k, k, 0.0, cx, cy))
        apres = (tuple(calques),) + tuple(apres[1:])
        self._pousser(apres, tr("Importer comme calque"))
        return Reponse(f"Imported {chemin.name} ({original.width()} x {original.height()} px). " + self._place(doc.actif))

    def _import_svg(self, chemin: Path, a: dict) -> Reponse:
        """SVG : calque vectoriel (le fichier est gardé ; net à toutes les tailles)."""
        from . import calque_forme
        from .svg import lire_donnees
        doc = self._doc()
        W, H = doc.taille()
        try:
            donnees = lire_donnees(chemin)
            essai = calque_forme.depuis_svg(donnees, 0, 0, 1, 1)
        except (OSError, ValueError):
            raise Echec(f"Could not read the SVG {chemin.name}.")
        vue = QImage(256, 256, QImage.Format_ARGB32_Premultiplied)
        vue.fill(0)
        p = QPainter(vue)
        calque_forme.dessiner_svg(p, calque_forme.depuis_svg(donnees, 0, 0, 256, 256))
        p.end()
        if not any(bytes(vue.constBits())):
            raise Echec(f"{chemin.name} was read but draws nothing (empty, invisible or unsupported content): no layer "
                        "was added.")
        l, h = essai.params["l"], essai.params["h"]
        fit = str(a.get("fit") or "").lower()
        k = self._taille_ajustee(fit, l, h, W, H) if fit else 1.0
        if a.get("width"):
            k = float(a["width"]) / l
        elif a.get("height"):
            k = float(a["height"]) / h
        cx = float(a["x"]) if a.get("x") is not None else W / 2
        cy = float(a["y"]) if a.get("y") is not None else H / 2
        forme = calque_forme.depuis_svg(donnees, cx - l * k / 2, cy - h * k / 2, l * k, h * k)
        nom = str(a.get("name") or chemin.stem)
        self._pousser(doc.etat_nouvelle_forme(forme, nom), tr("Importer comme calque"))
        return Reponse(f"Imported {chemin.name} as a vector SVG layer ({round(l * k)} x {round(h * k)} px; sharp at any "
                       "size: resize it with transform_layer). " + self._place(doc.actif))

    def _copy_layer_to(self, a: dict) -> Reponse:
        from .document import image_entiere
        doc = self._doc()
        i = self._indice(a)
        c = doc.calques[i]
        if c.special:
            raise Echec(f"Layer « {c.nom} » is a group or an adjustment layer: copy a pixel or text layer.")
        docs = self.f.documents
        v = str(a["image"]).strip()
        cible = (docs[int(v)] if v.isdigit() and int(v) < len(docs)
                 else next((d for d in docs if d.nom_affiche().lower() == v.lower()), None))
        if cible is None:
            raise Echec(f"No open image called {v}. Open images: {', '.join(d.nom_affiche() for d in docs)}.")
        if cible is doc:
            raise Echec("That is the shown image: use layer duplicate instead.")
        W, H = cible.taille()
        meme = doc.taille() == (W, H)
        self.f._installer_document(cible)                  # l'autre image devient celle qui est montrée
        QApplication.processEvents()
        pile = self.f.historique
        self._avant_force = (pile, pile.index())
        if meme and a.get("x") is None and a.get("y") is None:
            from .document import nouvel_ident
            copie = replace(c, nom=cible.nom_libre(c.nom), verrou=False, dans=None,
                            ident=nouvel_ident() if c.ident else None)
            apres = cible.inserer(copie)
        else:
            img, _ox, _oy = image_entiere(c)
            cx = float(a["x"]) if a.get("x") is not None else W / 2
            cy = float(a["y"]) if a.get("y") is not None else H / 2
            apres = cible.etat_coller(img, QPoint(round(cx - img.width() / 2), round(cy - img.height() / 2)), c.nom)
        self._pousser(apres, tr("Copier le calque"))
        return Reponse(f"Copied into {cible.nom_affiche()} (now the shown image). " + self._place(cible.actif))

    # ------------------------------------------------------------------ formes
    def _draw_shape(self, a: dict) -> Reponse:
        from . import calque_forme
        doc = self._doc()
        genre = {"line": "ligne", "arrow": "fleche", "rectangle": "rectangle", "rounded_rectangle": "arrondi",
                 "roundrect": "arrondi", "rounded": "arrondi", "ellipse": "ellipse", "circle": "ellipse",
                 "star": "etoile", "polygon": "polygone"}.get(str(a["type"]).lower().replace("-", "_").replace(" ", "_"))
        if genre is None:
            raise Echec("type must be line, arrow, rectangle, rounded_rectangle, ellipse, star or polygon.")
        x, y = float(a["x"]), float(a["y"])
        ouvert = genre in calque_forme.OUVERTS
        if ouvert:
            if a.get("x2") is None or a.get("y2") is None:
                raise Echec("A line or an arrow needs x, y (start) and x2, y2 (end).")
            b = QPointF(float(a["x2"]), float(a["y2"]))
        else:
            if not a.get("width") or not a.get("height"):
                raise Echec("A shape needs x, y, width and height.")
            b = QPointF(x + float(a["width"]), y + float(a["height"]))
        epaisseur = max(0.5, min(1000.0, float(a.get("thickness") or 4)))

        def teinte(cle):
            v = a.get(cle)
            if v is None or str(v).strip().lower() in ("none", "transparent", ""):
                return ""
            return self._couleur(v).name(QColor.HexArgb)
        if "fill_color" in a or "outline_color" in a:
            remplissage, trait = teinte("fill_color"), teinte("outline_color")
            if ouvert:
                remplissage, trait = "", trait or remplissage or "#ff000000"
            elif not remplissage and not trait:
                raise Echec("fill_color and outline_color are both none: nothing would be seen.")
        else:
            c = self._couleur(a.get("color") or "#000000").name(QColor.HexArgb)
            remplir = bool(a.get("fill")) and not ouvert
            remplissage, trait = (c, "") if remplir else ("", c)
        cotes = max(3, min(100, int(a.get("sides") or 5)))
        arrondi = calque_forme.ARRONDI
        if genre == "arrondi" and a.get("radius") is not None:
            court = max(1.0, min(abs(b.x() - x), abs(b.y() - y)))
            arrondi = max(0.0, min(50.0, float(a["radius"]) * 100 / court))
        pa = QPointF(x, y)
        forme = calque_forme.Forme(
            calque_forme.traces_depuis_chemin(calque_forme.chemin_genre(genre, pa, b, cotes, arrondi)),
            remplissage, trait, epaisseur, genre == "fleche", genre,
            params=calque_forme.params_genre(genre, pa, b, cotes, arrondi))
        nom = str(a.get("name") or calque_forme.noms_genres().get(genre, tr("Forme")))
        apres = doc.etat_nouvelle_forme(forme, nom)
        if a.get("opacity") is not None:
            calques = list(apres[0])
            calques[apres[1]] = replace(calques[apres[1]], opacite=max(0.0, min(1.0, float(a["opacity"]) / 100)))
            apres = (tuple(calques),) + tuple(apres[1:])
        self._pousser(apres, nom)
        return Reponse("Shape drawn. " + self._place(doc.actif))

    # ------------------------------------------------------------------ IA : Agrandir, Remplir
    def _ai_outpaint(self, a: dict) -> Reponse:
        doc = self._doc()
        self._sans_cadenas(tous=True)
        if not a.get("without_ai"):
            self._moteur_pret()
        if a.get("index") is not None:
            self._choose_layer({"index": a["index"]})
        w, h = doc.taille()
        ajout = [int(a.get(k) or 0) for k in ("top", "bottom", "left", "right")]
        mots = self._mots(a.get("anchor") or "center")
        if a.get("width"):
            dw = int(a["width"]) - w
            ajout[2], ajout[3] = (0, dw) if "left" in mots else (dw, 0) if "right" in mots else (dw // 2, dw - dw // 2)
        if a.get("height"):
            dh = int(a["height"]) - h
            ajout[0], ajout[1] = (0, dh) if "top" in mots else (dh, 0) if "bottom" in mots else (dh // 2, dh - dh // 2)
        vide = doc.contenu()          # calque qui ne couvre pas l'image (pochette carrée dans du 16:9) : vide rempli
        if a.get("fill_canvas") and min(ajout) <= 0 and vide is None:
            raise Echec("fill_canvas: the chosen layer already covers the whole image (choose the layer with index; "
                        "a layer under it does not count).")
        if min(ajout) < 0 or (not any(ajout) and vide is None):
            raise Echec("Give a new width / height larger than the image, or pixels to add (top, bottom, left, right). "
                        f"The image is {w} x {h} px; to make it smaller use crop or canvas_size. To fill the empty "
                        "part around a layer without changing the image size, give its index and fill_canvas true.")
        if max(w + ajout[2] + ajout[3], h + ajout[0] + ajout[1]) > 30000:
            raise Echec("The new size must be at most 30000 pixels.")
        f = self.f
        f.ia_agrandir()
        QApplication.processEvents()
        barre = f.barre_agrandir
        if not barre.isVisible() or f.canevas.cadre is None:
            raise Echec("Outpainting could not start (another tool is in progress in Pixane Photo?).")
        abime = barre.valeurs_px()[1] if a.get("repair_edges", True) is not False else (0, 0, 0, 0)
        if barre.vide is not None:        # vide autour du calque : le cadre part du calque, jusqu'aux bords et au-delà
            (x0, y0, x1, y1), (W0, H0) = barre.vide
            ajout = [y0 + ajout[0], H0 - y1 + ajout[1], x0 + ajout[2], W0 - x1 + ajout[3]]
        barre.definir_px(tuple(ajout), tuple(abime))
        f.canevas.definir_cadre(ajout, abime)
        barre.texte.setText(str(a.get("prompt") or ""))
        barre.teinte.setChecked(bool(a.get("keep_edge_tone")))
        if not barre.b_lancer.isEnabled():
            f._fin_agrandir()
            raise Echec("Nothing to add.")
        if a.get("without_ai"):
            if not f._lancer_agrandir(sans_ia=True, muet=True):
                raise Echec("Not done: a subject touches an edge to continue, it would be stretched into a streak. Use the AI, or "
                            "add pixels only on the other sides.")
            W, H = doc.taille()
            return Reponse(f"Background continued without AI: {w} x {h} -> {W} x {H} px. Check the joins with view_image, seams true.")
        f._nb_agrandir = max(1, min(3, int(a["proposals"]))) if a.get("proposals") else None
        return self._propositions(f._lancer_agrandir, "Outpainting", a)

    def _ai_fill(self, a: dict) -> Reponse:
        self._doc()
        # texture : sans consigne (sinon « papier aquarelle » devenait un rectangle de papier posé, avec son ombre)
        self.f.texte_remplir.setText("" if a.get("texture") else str(a.get("prompt") or ""))
        return self._fenetre_ia(self.f.ia_remplir, tr("Remplir"), a)

    # ------------------------------------------------------------------ IA : autres outils du menu IA
    def _fenetre(self, lancer, titre: str, a: dict | None = None, cadenas: bool = True) -> Reponse:
        """Outil IA qui fait des propositions (voir _propositions)."""
        self._doc()
        if cadenas:
            self._sans_cadenas()
        self._moteur_pret()
        return self._propositions(lancer, titre, a or {})

    # ------------------------------------------------------------------ propositions choisies par l'assistant
    def _choix_ouvert(self):
        c = self.f.choix_ouvert             # (encore cachée pendant le calcul des propositions)
        return c if c is not None and not getattr(c, "_ferme", True) else None

    def _montrer_choix(self, c):
        """Toutes les propositions sont prêtes : la fenêtre est montrée (l'utilisateur voit ce que l'assistant choisit)."""
        if c is not None and not c.isVisible():
            c.open()

    def _calcul_en_cours(self):
        """La fenêtre « calcul en cours » d'un outil lancé par l'assistant (jamais celle d'un calcul de l'utilisateur)."""
        from .dialogues import Attente
        if self.serveur is None or self.serveur._en_cours is None:
            return None
        return next((w for w in QApplication.topLevelWidgets() if isinstance(w, Attente) and w.isVisible()), None)

    def avancement(self) -> str:
        """Pour la réponse « occupé » : où en sont les propositions."""
        c = self._choix_ouvert()
        if c is None:
            attente = self._calcul_en_cours()
            return "" if attente is None else " ".join(
                x for x in (" " + attente.etape.text().strip(), attente.temps.text().strip()) if x.strip())
        n = len(c.images)
        etat = c.etat.text().strip()
        return f"{n} proposal(s) ready so far" + (f", {etat}" if etat else "")

    def _propositions(self, lancer, titre: str, a: dict, ensuite=None) -> Reponse:
        """Lance un outil IA à propositions. choose = "user" : l'utilisateur choisit (on attend) ; sinon la fenêtre
        reste ouverte sans bloquer et l'assistant reçoit l'image des propositions (ou applique tout de suite la n°).
        ensuite() -> texte : travail de plus après le choix (Upscale d'un calque : le remettre à la taille de l'image)."""
        f = self.f
        if self._choix_ouvert() is not None:
            raise Echec("A proposals window is already open: pick_proposal, more_proposals or cancel_proposals first.")
        choix = a.get("choose", "assistant")
        choix = str(choix).strip().lower() if not isinstance(choix, (int, float)) or isinstance(choix, bool) else int(choix)
        if isinstance(choix, str) and choix.isdigit():
            choix = int(choix)
        pile = f.historique
        avant = pile.index()
        self._ensuite_choix = ensuite
        if choix == "user":
            lancer()
            self._attendre()
            if pile is not f.historique or pile.index() == avant:
                return Reponse(f"{titre}: the user cancelled, or nothing was changed.")
            return Reponse(f"{titre}: done, the user picked a result. " + self._suite_choix())
        f._choix_pilote = True
        f.choix_ouvert = None
        try:
            lancer()
            self._attendre(fini=self._propositions_pretes)
        finally:
            f._choix_pilote = False
        c = self._choix_ouvert()
        if c is None:
            if pile is f.historique and pile.index() != avant:     # appliqué sans fenêtre de propositions
                return Reponse(f"{titre}: done. " + self._suite_choix())
            self._ensuite_choix = None
            return Reponse(f"{titre}: no proposal (cancelled by the user, failed, or nothing to do). See read_state.")
        self._montrer_choix(c)
        if isinstance(choix, int):
            return self._pick_proposal({"n": choix})
        return self._planche(c, f"{titre}: {len(c.images)} proposal(s) ready, the window stays open in Pixane Photo. "
                                "Look at them (view_proposal to check a region at 100 %), then pick_proposal with the "
                                "best one, more_proposals if none is clean, or cancel_proposals.")

    def _propositions_pretes(self) -> bool:
        c = self._choix_ouvert()
        return c is not None and bool(c.images) and not getattr(c, "_occupe", False)

    def _suite_choix(self) -> str:
        """Après le choix : le travail de plus (ensuite), sinon la taille de l'image."""
        ensuite, self._ensuite_choix = getattr(self, "_ensuite_choix", None), None
        return ensuite() if ensuite is not None else self._taille_texte()

    def _taille_texte(self) -> str:
        if not self.f.doc:
            return ""
        w, h = self.f.doc.taille()
        return f"The image is {w} x {h} px."

    def _vue_proposition(self, c, n: int) -> QImage:
        if n == 0:
            return c.original
        if not 1 <= n <= len(c.images):
            raise Echec(f"There are {len(c.images)} proposal(s): give n from 1 to {len(c.images)} (0 = before).")
        img = c.images[n - 1]
        return c.vue(img) if c.vue is not None else img

    def _planche(self, c, texte: str) -> Reponse:
        """Une image de toutes les propositions, numérotées (0 = avant), pour que l'assistant les compare."""
        from .assistant_outils import _png
        imgs = [self._vue_proposition(c, n) for n in range(len(c.images) + 1)]
        cols = 3 if len(imgs) > 4 else 2
        lignes = (len(imgs) + cols - 1) // cols
        ref = imgs[0]
        lc = 520
        hc = max(1, round(lc * ref.height() / max(1, ref.width())))
        if hc > 520:
            hc = 520
            lc = max(1, round(hc * ref.width() / max(1, ref.height())))
        marge = 6
        planche = QImage(cols * (lc + marge) + marge, lignes * (hc + marge) + marge, QImage.Format_RGB32)
        planche.fill(QColor(40, 40, 40))
        p = QPainter(planche)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        police = QFont()
        police.setPixelSize(22)
        police.setBold(True)
        p.setFont(police)
        for n, img in enumerate(imgs):
            x = marge + (n % cols) * (lc + marge)
            y = marge + (n // cols) * (hc + marge)
            r = img.scaled(lc, hc, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            p.drawImage(x + (lc - r.width()) // 2, y + (hc - r.height()) // 2, r)
            etiquette = "0 before" if n == 0 else str(n)
            rect = QRect(x + 4, y + 4, 22 + 14 * len(etiquette), 30)
            p.fillRect(rect, QColor(0, 0, 0, 190))
            p.setPen(QColor(255, 255, 255))
            p.drawText(rect, Qt.AlignCenter, etiquette)
        p.end()
        noms = "; ".join(f"{i + 1} = {c.vignettes.item(i).text()}" for i in range(c.vignettes.count()))
        return Reponse(f"{texte} Proposals: {noms}. In the picture, 0 is the image before.",
                       png=_png(planche))

    def _view_proposal(self, a: dict) -> Reponse:
        from .assistant_outils import _png
        c = self._choix_ouvert()
        if c is None:
            raise Echec("No proposals window is open.")
        img = self._vue_proposition(c, int(a["n"]))
        if a.get("width") and a.get("height"):
            r = QRect(int(a.get("x") or 0), int(a.get("y") or 0), int(a["width"]), int(a["height"])).intersected(img.rect())
            if r.isEmpty():
                raise Echec(f"The region is outside the image ({img.width()} x {img.height()} px).")
            img = img.copy(r)
            if max(img.width(), img.height()) > 1600:
                img = img.scaled(1600, 1600, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        elif max(img.width(), img.height()) > 1600:
            img = img.scaled(1600, 1600, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        return Reponse(f"Proposal {a['n']} ({img.width()} x {img.height()} px shown).", png=_png(img))

    def _pick_proposal(self, a: dict) -> Reponse:
        f = self.f
        c = self._choix_ouvert()
        if c is None:
            raise Echec("No proposals window is open.")
        n = int(a["n"])
        if not 1 <= n <= len(c.images):
            raise Echec(f"There are {len(c.images)} proposal(s): give n from 1 to {len(c.images)}.")
        pile = f.historique
        avant = pile.index()
        c.vignettes.setCurrentRow(n - 1)
        c.accept()
        f.choix_ouvert = None
        self._attendre()                 # travail de plus sur la proposition choisie (pleine définition)
        if pile is not f.historique or pile.index() == avant:
            self._ensuite_choix = None
            return Reponse(f"Proposal {n} was picked but nothing changed (see read_state).", True)
        return Reponse(f"Proposal {n} applied. " + self._suite_choix() + " Check it with view_image.")

    def _more_proposals(self, a: dict) -> Reponse:
        c = self._choix_ouvert()
        if c is None:
            raise Echec("No proposals window is open.")
        if getattr(c, "_occupe", False):
            raise Echec("Proposals are still being computed: wait, then call more_proposals again.")
        avant = len(c.images)
        if a.get("from") is not None:
            n = int(a["from"])
            if not c.zone_variante.isVisibleTo(c):
                raise Echec("This tool cannot make variants: call more_proposals without from.")
            if not 1 <= n <= len(c.images):
                raise Echec(f"There are {len(c.images)} proposal(s): give from 1 to {len(c.images)}.")
            c.vignettes.setCurrentRow(n - 1)
            c.proche_libre.setValue(max(0, min(100, int(a.get("closeness", 50)))))
            c._variante()
        else:
            c._autres()
        c.hide()                         # cachée pendant le calcul, montrée de nouveau quand c'est prêt
        self._attendre(fini=lambda: self._choix_ouvert() is None or not getattr(c, "_occupe", False))
        if self._choix_ouvert() is None:
            return Reponse("The proposals window was closed (by the user?).", True)
        self._montrer_choix(c)
        if len(c.images) == avant:
            return Reponse("No new proposal: " + (c.etat.text() or "cancelled or failed."), True)
        return self._planche(c, f"{len(c.images) - avant} new proposal(s) (numbers {avant + 1} to {len(c.images)}).")

    def _mix_proposals(self, a: dict) -> Reponse:
        from . import melange
        c = self._choix_ouvert()
        if c is None:
            raise Echec("No proposals window is open.")
        n = len(c.images)

        def numero(v) -> int:
            if not 1 <= int(v) <= n:
                raise Echec(f"There are {n} proposal(s): give numbers from 1 to {n}.")
            return int(v) - 1
        cotes = [(k, numero(a[k])) for k in melange.COTES if a.get(k) is not None]
        zones = a.get("areas") or []
        if a.get("base") is None and not cotes:
            raise Echec("Give base with areas, or left / right / top / bottom.")
        i = numero(a["base"]) if a.get("base") is not None else cotes[0][1]
        w, h = c.images[i].width(), c.images[i].height()
        vu = self._vue_proposition(c, i + 1)
        kx, ky = w / vu.width(), h / vu.height()
        if abs(kx / ky - 1) > 0.02:
            raise Echec("The proposals of this tool cannot be mixed.")
        fondu = max(1, min(500, int(a.get("blend") or melange.FONDU)))
        parties = [(j, melange.masque_cote(w, h, k, fondu * kx)) for k, j in cotes]
        for z in zones:
            m = melange.masque_zone(w, h, float(z["x"]) * kx, float(z["y"]) * ky, float(z["width"]) * kx,
                                    float(z["height"]) * ky, fondu * kx)
            if not m.any():
                raise Echec(f"The area {z} is outside the image ({vu.width()} x {vu.height()} px).")
            parties.append((numero(z["from"]), m))
        parties = [(j, m) for j, m in parties if j != i]
        if not parties:
            raise Echec("Nothing to take from another proposal.")
        if any(c.images[j].size() != c.images[i].size() for j, _m in parties):
            raise Echec("These proposals have different sizes: they cannot be mixed.")
        c.ajouter_melange(i, parties)
        return self._planche(c, f"Mix ready: proposal {len(c.images)} (started from {i + 1}). Check it with "
                                "view_proposal, then pick_proposal.")

    def _cancel_proposals(self, a: dict) -> Reponse:
        c = self._choix_ouvert()
        if c is None:
            attente = self._calcul_en_cours()
            if attente is None:
                return Reponse("No proposals window is open, and no computation of yours is running.")
            if a.get("keep_ready"):
                if attente.b_passer.isHidden():
                    raise Echec("Nothing is ready yet: the AI is still drawing the first proposals.")
                attente.b_passer.click()
                return Reponse("Checks stopped: the proposals that are ready are coming (see them with view_proposal). Those "
                               "marked as not checked may contain an invented person or word.")
            attente._annuler()
            return Reponse("Computation stopped (it may take a few seconds), nothing changed.")
        c.reject()
        self.f.choix_ouvert = None
        self._ensuite_choix = None
        return Reponse("Proposals window closed, nothing changed.")

    @staticmethod
    def _kontext_la():
        from . import recettes
        if not recettes.restauration_disponible():
            raise Echec("This needs the Flux Kontext model (11.9 GB), which is not installed: the user can add it "
                        "(AI > Install or complete the AI engine).")

    @staticmethod
    def _sam_la():
        from . import recettes
        if not recettes.sam_disponible():
            raise Echec("This needs the SAM model, which is not installed: the user can add it (AI > Install or "
                        "complete the AI engine).")

    def _ai_edit(self, a: dict) -> Reponse:
        from . import modifier_ia, recettes
        from .document import FORMAT_IMAGE, masque, tableau
        doc = self._doc()
        self._sans_cadenas()
        self._moteur_pret()
        self._kontext_la()
        consigne = str(a.get("instruction") or "").strip()
        if not consigne:
            raise Echec("Give the instruction.")
        nb = max(1, min(4, int(a.get("proposals") or recettes.NB_RESTAURER)))
        f = self.f
        titre = tr("Modifier avec une consigne")

        def lancer():                                     # comme IA > Modifier avec une consigne, sans sa fenêtre
            f._lueur_entiere()
            zone = None if doc.selection_vide() else masque(doc.selection).copy()
            prep = modifier_ia.preparer(doc, zone, f.a_ia_nouveau_calque.isChecked())
            visible = tableau(doc.image.convertToFormat(FORMAT_IMAGE))
            f._lancer(titre, False, lambda nom: recettes.restaurer(nom, prep.taille, nb=nb, texte=consigne),
                      png=prep.png, apres=lambda img: modifier_ia.image_complete(prep, img),
                      placer=lambda image: modifier_ia.etat(doc, prep, image, tr("Modifié")),
                      vue=lambda img: modifier_ia.vue(prep, img, visible), nom_calque=tr("Modifié"),
                      suffixe=tr("_modifie"), duree="kontext")
        return self._fenetre(lancer, titre, a)

    def _ai_colorize(self, a: dict) -> Reponse:
        self._kontext_la()
        return self._fenetre(self.f.ia_coloriser, tr("Coloriser"), a)

    def _ai_sharpen(self, a: dict) -> Reponse:
        return self._fenetre(self.f.ia_nettete, tr("Netteté (IA)"), a)

    def _ai_remove_people(self, a: dict) -> Reponse:
        self._sam_la()
        return self._fenetre(self.f.ia_supprimer_personnes, tr("Supprimer les personnes"), a)

    def _ai_select_sky(self, a: dict) -> Reponse:
        doc = self._doc()
        self._moteur_pret()
        self._sam_la()
        avant = doc.selection.copy()
        self.f.ia_selection_ciel()
        self._attendre()
        if doc.selection_vide() or doc.selection == avant:
            return Reponse("No sky found (or the user cancelled): the selection did not change.")
        r = doc.rect_selection()
        return Reponse(f"Sky selected: box {r.x()},{r.y()} {r.width()} x {r.height()}.")
