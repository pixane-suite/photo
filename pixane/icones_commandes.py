"""Icônes des commandes des menus (barre d'accès rapide personnalisable) : une par commande, d'après son identifiant
(clé « a_… » ou « Menu/Texte » donné par barre_perso.nommer). « =nom » renvoie à une icône de icones.DESSINS ou de ce
tableau. Grille 24 × 24, trait 1,8 ; stroke="A" / fill="A" = accent, fill="C" = couleur du trait.
Mêmes dessins que dans Pixane Video et Pixane Motion pour les commandes communes."""
from __future__ import annotations

DOC = ('<path d="M13 3.5H6.5A1.5 1.5 0 0 0 5 5v14a1.5 1.5 0 0 0 1.5 1.5h11A1.5 1.5 0 0 0 19 19V9.5z"/>'
       '<path d="M13 3.5v6h6"/>')
IMAGE = '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path d="M3.5 17l5-5 4 4 2.5-2.5 5.5 5.5"/>'
CADRE = '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/>'
SEL = '<rect x="4" y="4" width="16" height="16" rx="1.5" stroke-dasharray="3 2.4"/>'
PRESSE = ('<path d="M8.5 5h-2A1.5 1.5 0 0 0 5 6.5v13A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5v-13A1.5 1.5 0 0 0 '
          '17.5 5h-2"/><rect x="8.5" y="3" width="7" height="4" rx="1"/>')
MASQUE = '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/>'
PUCE = ('<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9.5 3v3M14.5 3v3M9.5 18v3M14.5 18v3M3 9.5h3M3 14.5h3'
        'M18 9.5h3M18 14.5h3"/>')
VISAGE = ('<path d="M12 3.5c-4 0-6.5 3-6.5 7.5 0 4.5 3 9.5 6.5 9.5s6.5-5 6.5-9.5c0-4.5-2.5-7.5-6.5-7.5z"/>'
          '<path d="M9.5 11h.01M14.5 11h.01"/>')
PERSONNE = '<circle cx="12" cy="8" r="3.5"/><path d="M5.5 20.5a6.5 6.5 0 0 1 13 0"/>'
FLECHES_TOUR = ('<path d="M20 12a8 8 0 0 1-14 5.3M4 12a8 8 0 0 1 14-5.3"/>'
                '<path stroke="A" d="M18 3v3.7h-3.7M6 21v-3.7h3.7"/>')
ETINCELLE = '<path stroke="A" d="M18.5 2.5l.8 1.9 1.9.8-1.9.8-.8 1.9-.8-1.9-1.9-.8 1.9-.8z"/>'


def texte(t: str, taille: float = 8.5, y: float = 15.6) -> str:
    return (f'<text x="12" y="{y}" font-family="Segoe UI, Arial" font-weight="bold" font-size="{taille}" '
            f'text-anchor="middle" stroke="none" fill="A">{t}</text>')


def taille_ui(t: str) -> str:
    return '<rect x="2.5" y="5" width="19" height="14" rx="2"/>' + texte(t)


def point(x, y, r=1.1) -> str:
    return f'<circle stroke="none" fill="A" cx="{x}" cy="{y}" r="{r}"/>'


def fleche_d(y=12):  # flèche vers la droite, en accent, dans le coin droit
    return f'<path stroke="A" d="M15 {y}h6M18.5 {y - 2.5} 21 {y}l-2.5 2.5"/>'


NIVEAUX = '<path d="M3.5 18.5h17"/><path d="M4 18l3-7 3 4 3-9 3 7 4-3v8"/>'
COURBES = '<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/><path stroke="A" d="M6 18c6 0 5-12 12-12"/>'
BALANCE = ('<path d="M12 3.5v17M5 7h14"/><path d="M5 7l-2.5 6a2.5 2.5 0 0 0 5 0zM19 7l-2.5 6a2.5 2.5 0 0 0 5 0z"/>'
           '<path stroke="A" d="M8.5 20.5h7"/>')
NOIR_BLANC = '<circle cx="12" cy="12" r="8.5"/><path stroke="none" fill="C" d="M12 3.5a8.5 8.5 0 0 1 0 17z"/>'
VIBRANCE = '<path d="M12 3.5 5 14a7 7 0 0 0 14 0z"/><path stroke="A" d="M9 15a3 3 0 0 0 3 3"/>'
FILTRE_PHOTO = '<circle cx="12" cy="12" r="8.5"/><circle stroke="A" cx="12" cy="12" r="4.5"/>'
MELANGEUR = '<circle cx="9" cy="9" r="5"/><circle cx="15" cy="9" r="5"/><circle stroke="A" cx="12" cy="14.5" r="5"/>'
MAPPE = ('<rect x="3.5" y="6" width="17" height="12" rx="1.5"/><rect stroke="none" fill="A" x="11" y="6" width="3" '
         'height="12" opacity=".4"/><rect stroke="none" fill="A" x="14" y="6" width="6.5" height="12" opacity=".85"/>')
NEGATIF = '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path stroke="none" fill="C" d="M12 4.5h7a1.5 1.5 0 0 1 1.5 1.5v12a1.5 1.5 0 0 1-1.5 1.5h-7z"/><circle stroke="A" cx="12" cy="12" r="3.5"/>'
SEUIL = '<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path stroke="none" fill="C" d="M3.5 13 9 10l4 3 4-5 3.5 3v7a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 18z"/>'
POSTER = '<path d="M3.5 20.5h17"/><path stroke="A" d="M4.5 20V15h4v-4h4V7.5h4V4h3.5"/>'
REGLAGE_IMAGE = '<path d="M4 6.5h9M17 6.5h3M4 12h3M11 12h9M4 17.5h11M19 17.5h1"/><path stroke="A" d="M15 4.5v4M9 10v4M17 15.5v4"/>'
PIXELS = ('<path d="M4 4h4v4H4zM12 4h4v4h-4zM8 8h4v4H8zM16 8h4v4h-4zM4 12h4v4H4zM12 12h4v4h-4z"/>')
BADGE_DYN = '<rect x="3.5" y="3.5" width="17" height="17" rx="2"/><path stroke="A" d="M14 16.5h3.5V20M17.5 16.5 13.5 20.5"/>'

COMMANDES: dict[str, str] = {
    # Fichier
    "a_nouvelle": DOC + '<path stroke="A" d="M12 12.5v5M9.5 15h5"/>',
    "a_nouvelle_pp": PRESSE + '<path stroke="A" d="M12 11v6M9 14h6"/>',
    "a_enregistrer_sous": ('<path d="M12.5 20.5h-7A1.5 1.5 0 0 1 4 19V5a1.5 1.5 0 0 1 1.5-1.5h10l4 4v4"/>'
                           '<path d="M7.5 3.5V8h6.5V3.5M7 20.5v-6h4"/>'
                           '<path stroke="A" d="M14 20.5l.6-2.6 4.6-4.6 2 2-4.6 4.6z"/>'),
    "a_exporter_sous": ('<path d="M20.5 14v4.5A1.5 1.5 0 0 1 19 20H5a1.5 1.5 0 0 1-1.5-1.5V14"/>'
                        '<path stroke="A" d="M12 15.5V4.5M8 8.5l4-4 4 4"/>'),
    "a_exporter_web": ('<circle cx="11" cy="12" r="8"/><path d="M3 12h16M11 4c-2.3 2.3-3.2 5-3.2 8s.9 5.7 3.2 8'
                       'c2.3-2.3 3.2-5 3.2-8S13.3 6.3 11 4"/><path stroke="A" d="M20.5 9V3M18 5.5 20.5 3 23 5.5"/>'),
    "a_filigrane": IMAGE + '<path stroke="A" d="M7 15 17 8" stroke-dasharray="2.2 2"/>',
    "a_exporter_cmjn": ('<circle cx="9" cy="9" r="5"/><circle cx="15" cy="9" r="5"/><circle cx="9" cy="15" r="5"/>'
                        '<circle stroke="A" cx="15" cy="15" r="5"/>'),
    "a_imprimer": ('<path d="M7 8V3.5h10V8"/><rect x="3" y="8" width="18" height="8" rx="1.5"/>'
                   '<path d="M7 13h10v7.5H7z"/><path stroke="A" d="M17.5 10.5h.01M9.5 16h5M9.5 18.5h3"/>'),
    "a_fermer": IMAGE + '<path stroke="A" d="M15.5 2.5l6 6M21.5 2.5l-6 6"/>',
    "Fichier/Photo suivante": CADRE + '<path stroke="A" d="M10.5 8.5 14 12l-3.5 3.5"/>',
    "Fichier/Photo précédente": CADRE + '<path stroke="A" d="M13.5 8.5 10 12l3.5 3.5"/>',
    "Fichier/Quitter": ('<path d="M13.5 4.5H6A1.5 1.5 0 0 0 4.5 6v12A1.5 1.5 0 0 0 6 19.5h7.5"/>'
                        '<path stroke="A" d="M10 12h10.5M17 8.5l3.5 3.5-3.5 3.5"/>'),
    "a_photo_suivante": ('<path d="M3.5 18.5V6a1.5 1.5 0 0 1 1.5-1.5h4l2 2.5h8A1.5 1.5 0 0 1 20.5 8.5v10A1.5 1.5 0 0 1 '
                         '19 20H5a1.5 1.5 0 0 1-1.5-1.5z"/><path stroke="A" d="M8 13.5h8M13.5 11l2.5 2.5-2.5 2.5"/>'),
    "a_photo_precedente": ('<path d="M3.5 18.5V6a1.5 1.5 0 0 1 1.5-1.5h4l2 2.5h8A1.5 1.5 0 0 1 20.5 8.5v10A1.5 1.5 0 0 '
                           '1 19 20H5a1.5 1.5 0 0 1-1.5-1.5z"/><path stroke="A" d="M16 13.5H8M10.5 11 8 13.5l2.5 2.5"/>'),
    "Fichier/Nouveau collage de photos…": ('<rect x="3" y="3" width="8" height="11" rx="1.2"/><rect x="13" y="3" '
                                           'width="8" height="6" rx="1.2"/><rect stroke="A" x="13" y="11" width="8" '
                                           'height="10" rx="1.2"/><rect x="3" y="16" width="8" height="5" rx="1.2"/>'),
    "Fichier/Assembler un panorama…": ('<rect x="2" y="7" width="20" height="10" rx="1.5"/><path d="M2 15l5-4 4 3 4-5 7 6"/>'
                                       '<path stroke="A" d="M9 7v10M15 7v10" stroke-dasharray="1.5 2"/>'),
    "Fichier/Exporter un GIF animé…": '<rect x="2.5" y="5" width="19" height="14" rx="2"/>' + texte("GIF", 7.5),
    "a_plans": ('<rect x="3" y="4" width="8" height="10" rx="1.2"/><rect stroke="A" x="13" y="4" width="8" height="10" '
                'rx="1.2"/><path d="M3 18h8M13 18h8"/>'),
    # Édition
    "a_couper": ('<circle cx="6.5" cy="17.5" r="3"/><circle cx="17.5" cy="17.5" r="3"/>'
                 '<path d="M8.6 15.4 17 4M15.4 15.4 7 4"/><path stroke="A" d="M12 9.5v.01"/>'),
    "a_copier": ('<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="1.5"/><path d="M15.5 8.5V5.5A1.5 1.5 0 0 0 14 4H5.5'
                 'A1.5 1.5 0 0 0 4 5.5V14a1.5 1.5 0 0 0 1.5 1.5h3"/>'),
    "a_coller": PRESSE + '<path stroke="A" d="M9 12h6M9 16h4"/>',
    "a_supprimer_selection": SEL + '<path stroke="A" d="M9 9l6 6M15 9l-6 6"/>',
    "a_remplir_motif": ('<path d="M4 4h4v4H4zM12 4h4v4h-4zM8 8h4v4H8zM4 12h4v4H4z"/>'
                        '<path stroke="A" d="M13 15l4-4 4.5 4.5-3.2 3.2a1 1 0 0 1-1.4 0z"/>'),
    "a_rechercher_textes": ('<path d="M3.5 6V4h10v2M8.5 4v12"/><circle stroke="A" cx="16" cy="15" r="3.5"/>'
                            '<path stroke="A" d="M18.5 17.5 21 20"/>'),
    "a_transfo_perspective": '<path d="M7 5h10l3.5 14h-17z"/><path stroke="A" d="M7 5h.01M17 5h.01"/>',
    "a_transfo_distordre": '<path d="M5 6l13-2 2 15-15-2z"/><path stroke="A" d="M18 4h.01M20 19h.01"/>',
    "a_transfo_deformation": ('<path d="M4 6c5-2 11 2 16 0v12c-5 2-11-2-16 0z"/>'
                              '<path stroke="A" d="M9.3 5.3v13.4M14.7 6.7v13.4" /><path d="M4 12c5-2 11 2 16 0"/>'),
    "a_preferences": "=reglages",
    "Édition/Coller en perspective…": ('<path d="M7 4h10l3.5 16h-17z"/><path stroke="A" d="M9.5 9h5l1 6h-7z"/>'),
    "Édition/Déformation de la marionnette…": ('<circle cx="12" cy="5" r="2"/><path d="M12 7v7M12 14l-3 6M12 14l3 6'
                                               'M6 10l6-1 6 1"/>' + point(6, 10) + point(18, 10) + point(9, 20)
                                               + point(15, 20)),
    # Sélection
    "a_tout": SEL + '<path stroke="A" d="M8 8h8v8H8z"/>',
    "a_rien": SEL + '<path stroke="A" d="M4 20 20 4"/>',
    "a_inverser": ('<rect x="4" y="4" width="16" height="16" rx="1.5"/>'
                   '<circle stroke="A" cx="12" cy="12" r="4.5" stroke-dasharray="2.5 2"/>'
                   '<path d="M4 4l3.5 3.5M20 20l-3.5-3.5"/>'),
    "a_masque_rapide": '<rect x="4" y="4" width="16" height="16" rx="1.5"/><circle stroke="A" cx="12" cy="12" r="4.5"/><path stroke="none" fill="A" opacity=".35" d="M4 4h16v16H4z"/>',
    "a_sel_agrandir": ('<rect x="8" y="8" width="8" height="8" rx="1" stroke-dasharray="2.5 2"/>'
                       '<path stroke="A" d="M3.5 3.5 7 7M20.5 3.5 17 7M3.5 20.5 7 17M20.5 20.5 17 17M3.5 3.5h3M3.5 3.5v3'
                       'M20.5 3.5h-3M20.5 3.5v3M3.5 20.5h3M3.5 20.5v-3M20.5 20.5h-3M20.5 20.5v-3"/>'),
    "a_sel_reduire": ('<rect x="8" y="8" width="8" height="8" rx="1" stroke-dasharray="2.5 2"/>'
                      '<path stroke="A" d="M3.5 3.5 7 7M20.5 3.5 17 7M3.5 20.5 7 17M20.5 20.5 17 17M7 7H4.5M7 7V4.5'
                      'M17 7h2.5M17 7V4.5M7 17H4.5M7 17v2.5M17 17h2.5M17 17v2.5"/>'),
    "a_sel_adoucir": ('<rect x="5" y="5" width="14" height="14" rx="4" stroke-dasharray="2.5 2"/>'
                      '<rect stroke="A" x="2.5" y="2.5" width="19" height="19" rx="6" stroke-dasharray="1 2.5" '
                      'opacity=".7"/>'),
    "a_contour": ('<circle cx="12" cy="13" r="7" stroke-dasharray="2.5 2"/>'
                  '<path stroke="A" d="M8 6c0-2 1-3 2-3.5M12 5.5c0-1.5.5-2.5 1.5-3M15.5 6.5c.5-1.5 1.5-2.5 3-3"/>'),
    "a_plage_couleurs": ('<rect x="3" y="3" width="13" height="13" rx="1.5" stroke-dasharray="2.5 2"/>'
                         '<path stroke="A" d="M20.5 13.5l-1-1a1.4 1.4 0 0 0-2 0l-1 1-1.5-1.5-1 1 1.5 1.5-4 4V21h2.5l4-4 '
                         '1.5 1.5 1-1-1.5-1.5 1-1a1.4 1.4 0 0 0 0-2z"/>'),
    "a_sujet": PERSONNE + '<rect stroke="A" x="2.5" y="2.5" width="19" height="19" rx="2" stroke-dasharray="2.5 2.5"/>',
    "a_sel_ciel": ('<path d="M7 17a4 4 0 0 1 .5-8 5 5 0 0 1 9.5 1.5A3.3 3.3 0 0 1 17 17z"/>'
                   '<rect stroke="A" x="2.5" y="3" width="19" height="17" rx="2" stroke-dasharray="2.5 2.5"/>'),
    "a_police_semblable": ('<path d="M3 17 7 6l4 11M4.5 13.5h5"/><path d="M15.5 11a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z'
                           'M18 11v6"/><circle stroke="A" cx="17" cy="6" r="2.5"/><path stroke="A" d="M19 8l2 2"/>'),
    # Image > Mode
    "Image/Mode/Couleurs RVB": MELANGEUR,
    "Image/Mode/Niveaux de gris": NOIR_BLANC,
    "Image/Mode/8 bits par couche": taille_ui("8"),
    "Image/Mode/16 bits par couche": taille_ui("16"),
    "Image/Mode/32 bits par couche (HDR)": taille_ui("32"),
    "Image/Mode/Tramage vers 8 bits": (CADRE + point(7, 8.5, 1) + point(11, 8.5, 1) + point(15, 8.5, 1)
                                       + point(9, 12, 1) + point(13, 12, 1) + point(17, 12, 1) + point(7, 15.5, 1)
                                       + point(11, 15.5, 1) + point(15, 15.5, 1)),
    # Image
    "a_taille": IMAGE + '<path stroke="A" d="M14 2.5h7.5V10M21.5 2.5l-6 6"/>',
    "a_echelle_contenu": ('<rect x="3.5" y="5" width="17" height="14" rx="1.5"/><circle cx="12" cy="10" r="1.8"/>'
                          '<path d="M9.5 16.5a2.5 2.5 0 0 1 5 0"/><path stroke="A" d="M1 12h3M2.5 10.5 4 12l-1.5 1.5'
                          'M23 12h-3M21.5 10.5 20 12l1.5 1.5"/>'),
    "a_zone_travail": ('<rect x="7" y="7" width="10" height="10" rx="1"/>'
                       '<rect stroke="A" x="3" y="3" width="18" height="18" rx="1.5" stroke-dasharray="2.5 2"/>'),
    "a_tout_apparaitre": ('<rect x="5" y="5" width="14" height="14" rx="1.5"/>'
                          '<path stroke="A" d="M2.5 9V2.5H9M15 2.5h6.5V9M21.5 15v6.5H15M9 21.5H2.5V15"/>'),
    "a_pivoter_180": ('<rect x="7" y="8" width="10" height="8" rx="1"/>'
                      '<path stroke="A" d="M4 12a8 8 0 0 1 16 0M17.5 9.5 20 12l2.5-2.5"/>'),
    "a_pivoter_angle": ('<path d="M4 19.5h16M4 19.5 15 6"/><path stroke="A" d="M11 19.5a7 7 0 0 0-2-5"/>'),
    "a_redresser": ('<rect x="5" y="6" width="14" height="12" rx="1" transform="rotate(-8 12 12)"/>'
                    '<path stroke="A" d="M2.5 12h19" stroke-dasharray="2 2"/>'),
    "a_recadrage_persp": ('<path d="M7 3v14h14"/><path d="M3 7h14v14"/><path stroke="A" d="M9 10h6l1.5 5h-9z"/>'),
    "Image/Photo d'identité…": ('<rect x="5" y="3" width="14" height="18" rx="1.5"/><circle cx="12" cy="10" r="3"/>'
                                '<path d="M7.5 18a4.5 4.5 0 0 1 9 0"/><path stroke="A" d="M3 6V3h3M21 6V3h-3"/>'),
    "Image/Vectoriser…": ('<path d="M4 18C6 8 12 6 20 6"/><path stroke="A" d="M2.5 16.5h3v3h-3zM18.5 4.5h3v3h-3z'
                          'M11 13l1-4"/>' + point(11, 13) + point(12, 9)),
    "Image/Recadrage conseillé (IA)…": ('<path d="M7 3v14h14"/><path d="M3 7h14v14"/><path stroke="A" d="M11.7 7v10'
                                        'M14.3 7v10M7 10.3h10M7 13.7h10" opacity=".8"/>'),
    "Image/Nettoyer un document photographié…": DOC + '<path stroke="A" d="M8.5 15l2.5 2.5 4.5-4.5"/>',
    # Calque : style
    "a_copier_style": ('<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="1.5"/><path d="M15.5 8.5V5.5A1.5 1.5 0 0 0 '
                       '14 4H5.5A1.5 1.5 0 0 0 4 5.5V14a1.5 1.5 0 0 0 1.5 1.5h3"/>'
                       + texte("fx", 7, 17.2).replace('x="12"', 'x="14.25"')),
    "a_coller_style": PRESSE + texte("fx", 7.5, 16.5),
    "a_enlever_style": ('<rect x="2.5" y="5" width="15" height="14" rx="2"/>' + texte("fx", 8, 15.2).replace(
        'x="12"', 'x="10"') + '<path d="M17.5 14l4.5 4.5M22 14l-4.5 4.5"/>'),
    "a_figer_style": ('<path d="M3 15l9 4.5 9-4.5"/><path d="M3 15l9-4.5 9 4.5"/>' + texte("fx", 7.5, 8.5)),
    # Calque
    "a_nouveau_calque": "=calque_nouveau",
    "a_dupliquer_calque": "=dupliquer",
    "a_fusionner_calques": "=fusionner",
    "a_aplatir": "=aplatir",
    "a_harmoniser": ('<rect x="3" y="8" width="18" height="12.5" rx="1.5"/><rect stroke="A" x="9" y="11" width="6" '
                     'height="6.5" rx="1"/><path d="M12 2.5v2.5M7 4.5l1.2 1.8M17 4.5l-1.2 1.8"/>'),
    "a_convertir_dynamique": BADGE_DYN,
    "a_filtres_dynamiques": ('<rect x="3.5" y="3.5" width="17" height="17" rx="2"/>'
                             '<path stroke="A" d="M7 8h10l-4 4.5V17l-2-1v-3.5z"/>'),
    "a_dynamique_en_image": (IMAGE + '<path stroke="A" d="M15 2.5h6.5V9"/>'),
    "a_nouveau_groupe": "=groupe",
    "a_ecretage": ('<rect x="7" y="3" width="13" height="8" rx="1.2"/><rect x="7" y="14" width="13" height="7" rx="1.2"/>'
                   '<path stroke="A" d="M4 7v10.5h3M5.5 16l1.5 1.5L5.5 19"/>'),
    "a_pixelliser_texte": PIXELS + '<path stroke="A" d="M13 18h8M17 18v4.5" /><path stroke="A" d="M13 18v1M21 18v1"/>',
    "a_pixelliser_forme": PIXELS + '<circle stroke="A" cx="18" cy="18" r="3.5"/>',
    "a_pixelliser_style": PIXELS + texte("fx", 7, 21.5).replace('x="12"', 'x="18"'),
    "a_pixelliser_dynamique": PIXELS + '<rect stroke="A" x="14.5" y="14.5" width="7" height="7" rx="1"/>',
    "a_pixelliser_tout": PIXELS + '<path stroke="A" d="M14 18.5l4 2 4-2M14 15.5l4 2 4-2"/>',
    "Calque/Double exposition…": ('<path d="M9 21c-3-1-5-3.5-5-7 0-4 2.5-8 6.5-8 3.5 0 5.5 3 5.5 6"/>'
                                  '<path stroke="A" d="M8 17l3-4 2.5 2.5L16 12l4.5 5"/>'),
    # Masques
    "a_masque_blanc": MASQUE + '<circle cx="12" cy="12" r="4"/><path stroke="A" d="M19 1.5v5M16.5 4h5"/>',
    "a_masque_sel": MASQUE + '<circle stroke="A" cx="12" cy="12" r="4.5" stroke-dasharray="2.2 1.8"/>',
    "a_masque_cacher": MASQUE + '<circle stroke="none" fill="A" cx="12" cy="12" r="4.5"/>',
    "a_masque_cible": MASQUE + '<path stroke="A" d="M8 17l.6-2.5 6-6 2 2-6 6z"/>',
    "a_masque_actif": MASQUE + '<circle cx="12" cy="12" r="4"/><path stroke="A" d="M4 21 20 3"/>',
    "a_masque_inverser": (MASQUE + '<circle cx="12" cy="12" r="4.5"/><path stroke="none" fill="A" '
                          'd="M12 7.5a4.5 4.5 0 0 1 0 9z"/>'),
    "a_masque_selection": ('<rect x="3" y="7" width="10" height="10" rx="1"/><circle cx="8" cy="12" r="2.5"/>'
                           '<rect stroke="A" x="14" y="7" width="7.5" height="10" rx="1" stroke-dasharray="2 2"/>'),
    "a_masque_appliquer": (MASQUE + '<circle cx="12" cy="10" r="3.5"/><path stroke="A" d="M12 15v5.5M9.5 18 12 20.5 '
                           '14.5 18"/>'),
    "a_masque_supprimer": (MASQUE + '<circle cx="10" cy="12" r="3.5"/><path stroke="A" d="M15.5 9.5l5 5M20.5 9.5l-5 5"/>'),
    # Réglages
    "a_regl_niveaux": NIVEAUX + '<path stroke="A" d="M4 21.5l1.5-2 1.5 2zM11 21.5l1.5-2 1.5 2zM17.5 21.5l1.5-2 1.5 2z"/>',
    "a_regl_courbes": COURBES,
    "a_regl_balance": BALANCE,
    "a_regl_noir_blanc": NOIR_BLANC,
    "a_regl_vibrance": VIBRANCE,
    "a_remplacer_couleur": ('<circle cx="6.5" cy="12" r="3.5"/><circle stroke="none" fill="A" cx="17.5" cy="12" r="3.5"/>'
                            '<path d="M10.5 12h3M12.5 10.5 14 12l-1.5 1.5"/>'),
    "a_couleurs_autre_image": ('<rect x="2.5" y="4" width="9" height="8" rx="1"/><rect stroke="A" x="12.5" y="12" '
                               'width="9" height="8" rx="1"/><path d="M7 14v3.5h3.5M9 15.5l1.5 2-1.5 1.5"/>'),
    "a_regl_filtre_photo": FILTRE_PHOTO,
    "a_regl_melangeur": MELANGEUR,
    "a_regl_mappe": MAPPE,
    "a_regl_negatif": NEGATIF,
    "a_regl_seuil": SEUIL,
    "a_regl_posterisation": POSTER,
    # Calque de réglage (mêmes dessins, la commande crée un calque)
    "a_cr_base": REGLAGE_IMAGE,
    "a_cr_niveaux": "=a_regl_niveaux",
    "a_cr_courbes": "=a_regl_courbes",
    "a_cr_balance": "=a_regl_balance",
    "a_cr_noir_blanc": "=a_regl_noir_blanc",
    "a_cr_vibrance": "=a_regl_vibrance",
    "a_cr_filtre_photo": "=a_regl_filtre_photo",
    "a_cr_melangeur": "=a_regl_melangeur",
    "a_cr_mappe": "=a_regl_mappe",
    "a_cr_seuil": "=a_regl_seuil",
    "a_cr_posterisation": "=a_regl_posterisation",
    "a_cr_negatif": "=a_regl_negatif",
    "a_remplissage_couleur": ('<rect x="4" y="4" width="16" height="16" rx="2"/>'
                              '<rect stroke="none" fill="A" x="7" y="7" width="10" height="10" rx="1"/>'),
    "a_remplissage_degrade": MAPPE,
    "a_remplissage_motif": ('<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/>'
                            '<path stroke="A" d="M3.5 9.2h17M3.5 14.8h17M9.2 3.5v17M14.8 3.5v17"/>'),
    "a_modifier_reglage": REGLAGE_IMAGE.replace('M4 17.5h11M19 17.5h1', 'M4 17.5h6') + (
        '<path d="M12 21l.6-2.5 5.5-5.5 2 2-5.5 5.5z"/>'),
    # Filtres
    "a_fluidite": '<path d="M12 12c0-2 2-3 3.5-2s1 4.5-2 5-6-1.5-5.5-5S13 3.5 17 4.5s5 6.5 2 11-11 6-14 1"/>',
    "a_filtre_flou": ('<circle cx="12" cy="12" r="4"/><circle stroke="A" cx="12" cy="12" r="6.5" stroke-dasharray="1.6 2"/>'
                      '<circle cx="12" cy="12" r="9" stroke-dasharray="1 2.6" opacity=".6"/>'),
    "a_filtre_mouvement": '<circle stroke="A" cx="15" cy="12" r="5"/><path d="M2.5 9h5M3.5 12h5M2.5 15h5"/>',
    "a_filtre_radial": ('<circle stroke="A" cx="12" cy="12" r="3"/><path d="M12 3a9 9 0 0 1 9 9M21 12a9 9 0 0 1-9 9'
                        'M12 21a9 9 0 0 1-9-9M3 12a9 9 0 0 1 9-9" stroke-dasharray="3 3"/>'),
    "a_filtre_objectif": ('<circle cx="12" cy="12" r="8.5"/><path stroke="A" d="M12 3.5 15 12M20.5 12l-8.5 3M12 20.5 9 12'
                          'M3.5 12 12 9"/>'),
    "a_filtre_surface": '<path d="M3 8c3-2 6 2 9 0s6 2 9 0M3 13c3-2 6 2 9 0s6 2 9 0"/><path stroke="A" d="M3 18h18"/>',
    "a_filtre_bruit": (CADRE + point(7, 8, 0.9) + point(12, 9.5, 0.9) + point(16.5, 7.5, 0.9) + point(9, 13, 0.9)
                       + point(15, 14, 0.9) + point(7, 16.5, 0.9) + point(12, 16.5, 0.9) + point(17, 17, 0.9)),
    # photo (montagne) et grains dans le ciel
    "a_filtre_grain": (CADRE + '<path d="M3.5 16.5 9 11l4 4 2.5-2.5 5 4.5"/>' + point(7, 7.5, 0.9) + point(11, 8, 0.9)
                       + point(14.5, 7, 0.9) + point(17.5, 9.5, 0.9) + point(13.5, 10.8, 0.9)),
    # calque au bord net d'un côté, fondu de l'autre
    "a_filtre_bords": ('<path d="M12 5H5.5A1.5 1.5 0 0 0 4 6.5v11A1.5 1.5 0 0 0 5.5 19H12"/>'
                       '<path stroke="A" d="M15 5v14" stroke-dasharray="3 2"/>'
                       '<path stroke="A" d="M18 5v14" stroke-dasharray="1.6 2.6"/>'
                       '<path stroke="A" d="M21 5v14" stroke-dasharray=".4 3.2"/>'),
    "a_filtre_nettete": '<path d="M12 3 21 20H3z"/><path stroke="A" d="M12 9v6"/>',
    "a_filtre_vignette": CADRE + '<ellipse stroke="A" cx="12" cy="12" rx="6" ry="4.5"/>',
    "a_filtre_correction": ('<path d="M4 5c5 2 11 2 16 0 1.5 5 1.5 9 0 14-5-2-11-2-16 0-1.5-5-1.5-9 0-14z"/>'
                            '<path stroke="A" d="M12 4.5v15M3 12h18"/>'),
    "a_filtre_demi_teinte": (point(5, 5, 0.8) + point(10, 5, 1.2) + point(15, 5, 1.6) + point(20, 5, 2)
                             + point(5, 11, 1.2) + point(10, 11, 1.6) + point(15, 11, 2) + point(20, 11, 1.6)
                             + point(5, 17, 1.6) + point(10, 17, 2) + point(15, 17, 1.6) + point(20, 17, 1.2)),
    "a_filtre_vhs": ('<rect x="2.5" y="5.5" width="19" height="13" rx="1.5"/><circle cx="8" cy="11" r="2"/>'
                     '<circle cx="16" cy="11" r="2"/><path stroke="A" d="M10 11h4M7 18.5l1.5-3h7l1.5 3"/>'),
    "a_filtre_pellicule": ('<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path d="M7.5 4.5v15M16.5 4.5v15'
                           'M3.5 9h4M3.5 15h4M16.5 9h4M16.5 15h4"/><path stroke="A" d="M10 7.5l1 3M13 13l1 3.5"/>'),
    "a_filtre_pixel_art": ('<path d="M8 4h8v4h4v8h-4v4H8v-4H4V8h4z"/>'
                           '<path stroke="A" d="M8 8h4v4H8z"/>'),
    "a_filtre_aquarelle": ('<path d="M4 20l6-6"/><path d="M10 14l2.5 2.5 7-7c1-1 1-3 0-4s-3-1-4 0l-7 7z"/>'
                           '<path stroke="A" d="M5 13.5c-1 1.5-2 2.5-2 3.5a1.5 1.5 0 0 0 3 0c0-1-1-2-1-3.5z"/>'),
    "a_filtre_huile": ('<path d="M12 3.5a8.5 8.5 0 0 0 0 17c1.2 0 1.8-.8 1.5-1.8-.4-1.3.4-2.7 1.9-2.7H18a2.5 2.5 0 0 0 '
                       '2.5-2.5A8.5 8.5 0 0 0 12 3.5z"/><path stroke="A" d="M7.5 11h.01M10 7.5h.01M14.5 7.5h.01"/>'),
    "a_filtre_croquis": ('<path d="M16 3.5l4.5 4.5L9 19.5l-5.5 1 1-5.5z"/>'
                         '<path stroke="A" d="M13 21h8" stroke-dasharray="2 1.5"/>'),
    "a_filtre_bd": ('<path d="M4 4.5h16a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1h-9l-5 4v-4H4a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1z"/>'
                    '<path stroke="A" d="M12 7.5v3.5M12 13.3v.01"/>'),
    "a_filtre_reflet": ('<circle stroke="A" cx="6" cy="6" r="2.5"/><circle cx="12" cy="12" r="1.5"/>'
                        '<circle cx="16" cy="16" r="2.5"/><circle cx="19.5" cy="19.5" r="1"/>'),
    "a_filtre_rayons": ('<circle stroke="A" cx="5" cy="5" r="2.5"/><path d="M8.5 8.5l11 11M9 6l12 7M6 9l7 12'
                        'M10 4l11 4M4 10l4 11"/>'),
    "a_filtre_fuites": (CADRE + '<path stroke="A" d="M3.5 10a7 7 0 0 0 7-5.5M3.5 14a11 11 0 0 0 11-9.5"/>'
                        '<path d="M20.5 16a5 5 0 0 0-5 3.5"/>'),
    "a_filtre_miniature": ('<rect x="3.5" y="4.5" width="17" height="15" rx="1.5"/><path stroke="A" d="M3.5 10.5h17'
                           'M3.5 13.5h17"/><path d="M5 7h14M5 17h14" stroke-dasharray="1 2.5"/>'),
    "a_filtre_bordure": '<rect x="2.5" y="2.5" width="19" height="19" rx="1.5"/><rect stroke="A" x="6" y="6" width="12" height="12" rx="1"/>',
    # Affichage
    "Affichage/Taille réelle (100 %)": taille_ui("1:1"),
    "a_vue_gauche": ('<rect x="7" y="7" width="10" height="10" rx="1" transform="rotate(-15 12 12)"/>'
                     '<path stroke="A" d="M4 10a8.5 8.5 0 0 1 14-5M4 4.5V10h5.5"/>'),
    "a_vue_droite_15": ('<rect x="7" y="7" width="10" height="10" rx="1" transform="rotate(15 12 12)"/>'
                        '<path stroke="A" d="M20 10a8.5 8.5 0 0 0-14-5M20 4.5V10h-5.5"/>'),
    "a_vue_droite": '<rect x="6" y="6" width="12" height="12" rx="1"/><path stroke="A" d="M2.5 21.5h19M2.5 2.5v19"/>',
    "a_comparer": (CADRE + '<path stroke="A" d="M12 2.5v19"/><path stroke="none" fill="C" opacity=".35" '
                   'd="M3.5 6a1.5 1.5 0 0 1 1.5-1.5h7v15H5A1.5 1.5 0 0 1 3.5 18z"/>'),
    "a_epreuve": ('<circle cx="9" cy="9" r="5"/><circle cx="15" cy="9" r="5"/><circle cx="12" cy="14" r="5"/>'
                  '<path stroke="A" d="M13 20s2-3 5-3 5 3 5 3-2 3-5 3-5-3-5-3z" transform="translate(-2 -2.5)"/>'),
    "a_exposition": ('<circle cx="12" cy="12" r="8.5"/><path d="M5.5 18.5 18.5 5.5"/>'
                     '<path stroke="A" d="M7 9h4M9 7v4M13 15.5h4"/>'),
    "a_barre_rapide": ('<rect x="3" y="4" width="18" height="6" rx="1.5"/><path d="M6.5 7h.01M10 7h.01M13.5 7h.01"/>'
                       '<path stroke="A" d="M3 14h18M3 18h12"/>'),
    "a_perso_barre": ('<rect x="3" y="4" width="18" height="6" rx="1.5"/><path d="M6.5 7h.01M10 7h.01M13.5 7h.01"/>'
                      '<path stroke="A" d="M8 20.5l.8-3.3 7-7 2.5 2.5-7 7z"/>'),
    "a_barre_ctx": ('<rect x="3" y="4" width="18" height="5" rx="1.5"/><path d="M6 6.5h6"/>'
                    '<path stroke="A" d="M10 12v8.5l2.3-2.3 1.7 3.3 1.6-.8-1.6-3.2h3.3z"/>'),
    "a_option_polices": ('<path d="M3 18 7.5 6l4.5 12M4.8 14h5.4"/><path d="M16.5 11a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z'
                         'M19 11v7"/>' + ETINCELLE),
    "a_option_google": ('<path d="M3 18 7.5 6l4.5 12M4.8 14h5.4"/><path stroke="A" d="M18 9v8M15 14l3 3 3-3"/>'),
    "a_option_orthographe": ('<path d="M3 13 6 5l3 8M4 10.5h4M11 5v8h2.5a2 2 0 0 0 0-4H11"/>'
                             '<path stroke="A" d="M8 17l3 3 6-6"/>'),
    "a_langues_orthographe": ('<circle cx="10" cy="10" r="7"/><path d="M3 10h14M10 3c-2 2-3 4.5-3 7s1 5 3 7'
                              'c2-2 3-4.5 3-7s-1-5-3-7"/><path stroke="A" d="M14 19l2 2 5-5"/>'),
    "a_regles": "=regles",
    "a_grille": ('<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/>'
                 '<path stroke="A" d="M3.5 9.2h17M3.5 14.8h17M9.2 3.5v17M14.8 3.5v17"/>'),
    "a_reperes": ('<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/>'
                  '<path stroke="A" d="M9 3.5v17M3.5 15h17" stroke-dasharray="2.5 2"/>'),
    "a_magnetisme": ('<path d="M5.5 4.5v8a6.5 6.5 0 0 0 13 0v-8"/><path stroke="A" d="M5.5 4.5h3.5v3H5.5zM15 4.5h3.5v3H15z"/>'
                     '<path d="M9 7.5v5a3 3 0 0 0 6 0v-5"/>'),
    "a_taille_grille": ('<rect x="3.5" y="3.5" width="13" height="13" rx="1.5"/><path d="M3.5 10h13M10 3.5v13"/>'
                        '<path stroke="A" d="M14 21h7v-7M21 21l-5-5"/>'),
    "a_nouveau_repere": ('<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/>'
                         '<path stroke="A" d="M10 3.5v17" stroke-dasharray="2.5 2"/><path d="M14.5 12h4M16.5 10v4"/>'),
    "a_effacer_reperes": ('<rect x="3.5" y="3.5" width="17" height="17" rx="1.5"/>'
                          '<path d="M10 3.5v17" stroke-dasharray="2.5 2"/><path stroke="A" d="M14 10l4 4M18 10l-4 4"/>'),
    "Affichage/Thème/Comme Windows": '<circle cx="12" cy="12" r="8"/><path stroke="none" fill="A" d="M12 4a8 8 0 0 1 0 16z"/>',
    "Affichage/Thème/Clair": "=soleil",
    "Affichage/Thème/Sombre": "=lune",
    "Affichage/Langue/Comme Windows": ('<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c-2.5 2.5-3.5 5.5-3.5 '
                                       '8.5s1 6 3.5 8.5c2.5-2.5 3.5-5.5 3.5-8.5s-1-6-3.5-8.5"/>'),
    "Affichage/Langue/Français": taille_ui("FR"),
    "Affichage/Langue/English": taille_ui("EN"),
    "Affichage/Taille de l'interface/75 % (très compacte)": taille_ui("75"),
    "Affichage/Taille de l'interface/85 % (compacte, petits écrans)": taille_ui("85"),
    "Affichage/Taille de l'interface/100 % (normale)": taille_ui("100"),
    "Affichage/Taille de l'interface/115 %": taille_ui("115"),
    "Affichage/Taille de l'interface/125 %": taille_ui("125"),
    "Affichage/Taille de l'interface/150 %": taille_ui("150"),
    "Affichage/Taille de l'interface/200 %": taille_ui("200"),
    "Affichage/Taille des icônes des outils/Petites": '<rect stroke="A" x="9" y="9" width="6" height="6" rx="1"/>',
    "Affichage/Taille des icônes des outils/Normales": '<rect stroke="A" x="7.5" y="7.5" width="9" height="9" rx="1.5"/>',
    "Affichage/Taille des icônes des outils/Grandes": '<rect stroke="A" x="5.5" y="5.5" width="13" height="13" rx="2"/>',
    "Affichage/Taille des icônes des outils/Très grandes": '<rect stroke="A" x="3.5" y="3.5" width="17" height="17" rx="2.5"/>',
    # IA
    "a_ia_fond": ('<path d="M3 19l6-7 4 4 3-3 5 6"/><rect x="2.5" y="3.5" width="19" height="17" rx="1.5"/>'
                  '<circle stroke="A" cx="13" cy="8" r="2.2" stroke-dasharray="1.6 1.6"/>'),
    "a_ia_personnes": ('<circle cx="8" cy="8" r="3"/><path d="M3 19a5 5 0 0 1 10 0"/><circle cx="15.5" cy="8" r="3" '
                       'stroke-dasharray="1.6 1.6"/><path stroke="A" d="M15.5 15l5 5M20.5 15l-5 5"/>'),
    "a_ia_remplacer_texte": ('<path d="M3 5V3.5h7V5M6.5 3.5V11"/><path stroke="A" d="M14 13v-1.5h7V13M17.5 11.5V20"/>'
                             '<path d="M4 15a4 4 0 0 0 4 4h3M9.5 17.5 11 19l-1.5 1.5"/>'),
    "a_ia_creer": IMAGE + ETINCELLE,
    "a_ia_bruit": "=a_filtre_bruit",
    "a_ia_nettete": '<path d="M11 4 19.5 19.5h-17z"/><path stroke="A" d="M11 10v5"/>' + ETINCELLE,
    "a_ia_restaurer": IMAGE + '<path stroke="A" d="M7 4.5l2 3-2 2.5 2.5 3"/>',
    "a_ia_coloriser": ('<path d="M12 3.5a8.5 8.5 0 0 0 0 17c1.2 0 1.8-.8 1.5-1.8-.4-1.3.4-2.7 1.9-2.7H18a2.5 2.5 0 0 0 '
                       '2.5-2.5A8.5 8.5 0 0 0 12 3.5z"/>' + point(7.5, 11, 1.4) + point(10, 7.5, 1.4) + point(14.5, 7.5, 1.4)),
    "a_ia_lumiere": ('<path d="M9 18h6M10 21h4"/><path stroke="A" d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1'
                     'c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>'),
    "a_ia_portrait": VISAGE + '<path stroke="A" d="M10 15.5a3 3 0 0 0 4 0"/>',
    "a_ia_ciel": ('<path d="M7 17a4 4 0 0 1 .5-8 5 5 0 0 1 9.5 1.5A3.3 3.3 0 0 1 17 17z"/>'
                  '<path stroke="A" d="M2.5 21h19"/>'),
    "a_ia_nouveau_calque": '<path d="M3 12l9 4.5 9-4.5M3 16.5 12 21l9-4.5"/><path d="M12 3 3 7.5 12 12l9-4.5z"/>' + ETINCELLE,
    "a_ia_profondeur": ('<path d="M2.5 19l5.5-8 4 5 3-3.5 6.5 6.5z"/>'
                        '<circle stroke="A" cx="17" cy="6.5" r="3" stroke-dasharray="1.6 1.6"/>'),
    "a_occupation": ('<path d="M4 17.5a8.5 8.5 0 1 1 16 0"/><path d="M6.5 13h.01M8.5 9.5h.01M12 8h.01M17.5 13h.01"/>'
                     '<path stroke="A" d="M12 16l4-5.5"/>'),
    "a_claude_code": ('<rect x="3" y="4.5" width="18" height="15" rx="1.5"/><path d="M6.5 9l3 3-3 3"/>'
                      '<path stroke="A" d="M12 15h5.5"/>'),
    "a_rapport": DOC + '<path stroke="A" d="M8.5 13h7M8.5 16.5h4.5"/>',
    "a_installer_moteur": PUCE + '<path stroke="A" d="M12 9v6M9.5 12.5 12 15l2.5-2.5"/>',
    "IA/Retouche du visage (IA)…": VISAGE + ETINCELLE,
    "IA/Maquillage (IA)…": ('<rect x="8" y="12" width="8" height="9" rx="1"/><path d="M9.5 12V8h5v4"/>'
                            '<path stroke="A" d="M9.5 8 14.5 3v5"/>'),
    "IA/Restaurer les visages flous (IA)…": VISAGE + '<path stroke="A" d="M2.5 6V2.5H6M21.5 6V2.5H18M2.5 18v3.5H6M21.5 18v3.5H18"/>',
    "IA/Fluidité des visages (IA)…": VISAGE + '<path stroke="A" d="M10 16c1-1 3-1 4 0M20 4c1.5 1 1.5 3 0 4"/>',
    "IA/Changer les vêtements (IA)…": ('<path d="M8.5 3.5 3 7l2 4 2.5-1v10.5h9V10l2.5 1 2-4-5.5-3.5c-.5 1.5-2 2.5-3.5 '
                                       '2.5S9 5 8.5 3.5z"/><path stroke="A" d="M10 14h4"/>'),
    "IA/Nouveau fond (IA)…": ('<rect x="2.5" y="3.5" width="19" height="17" rx="1.5"/><path stroke="A" d="M2.5 15l5-5 4 4'
                              ' 3-3 7 7"/><circle cx="12" cy="11" r="2.5"/><path d="M8 20.5a4 4 0 0 1 8 0"/>'),
    # Aide
    "a_guide": ('<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5zM13 4h5.5A1.5 1.5 0 0 1 20 5.5v13'
                'a1.5 1.5 0 0 1-1.5 1.5H13z"/><path stroke="A" d="M15.5 8.5h2M15.5 12h2"/>'),
    "a_raccourcis": ('<rect x="2.5" y="6" width="19" height="12" rx="1.5"/><path d="M6 9.5h.01M9.5 9.5h.01M13 9.5h.01'
                     'M16.5 9.5h.01M6 13h.01M18 13h.01"/><path stroke="A" d="M8.5 14.5h7"/>'),
    "a_astuces": ('<path d="M12 2.5l2.6 5.6 6 .7-4.5 4.1 1.2 6-5.3-3-5.3 3 1.2-6L3.4 8.8l6-.7z"/>'
                  '<path stroke="A" d="M12 9v3M12 14.3v.01"/>'),
    "Aide/Rechercher une mise à jour…": FLECHES_TOUR,
    "a_maj_auto": FLECHES_TOUR + '<path d="M9 12l2 2 4-4"/>',
    "a_journaux": ('<path d="M3.5 18.5V6a1.5 1.5 0 0 1 1.5-1.5h4l2 2.5h8A1.5 1.5 0 0 1 20.5 8.5v10A1.5 1.5 0 0 1 19 20H5'
                   'a1.5 1.5 0 0 1-1.5-1.5z"/><path stroke="A" d="M8 12h8M8 15.5h5"/>'),
    "Aide/À propos de Pixane Photo": ('<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5"/>'
                                      '<path stroke="A" d="M12 7.6v.2"/>'),
    # Fenêtre
    "menu_fenetre > intelligence artificielle": ('<rect x="3" y="4" width="18" height="16" rx="1.5"/>'
                                                 '<path stroke="A" d="M12 7.5l1.3 3 3 1.3-3 1.3-1.3 3-1.3-3-3-1.3 3-1.3z"/>'),
    "menu_fenetre > historique": "=historique",
    "menu_fenetre > nuancier": ('<rect x="3" y="3" width="8" height="8" rx="1.2"/><rect stroke="A" x="13" y="3" '
                                'width="8" height="8" rx="1.2"/><rect x="3" y="13" width="8" height="8" rx="1.2"/>'
                                '<rect x="13" y="13" width="8" height="8" rx="1.2"/>'),
    "menu_fenetre > actions": ('<path d="M10 6.5h10M10 12h10M10 17.5h10"/>'
                               '<path stroke="A" d="M3.5 3.5v6l4.5-3zM3.5 14.5v6l4.5-3z"/>'),
    "menu_fenetre > navigateur": ('<rect x="3" y="4" width="18" height="16" rx="1.5"/>'
                                  '<rect stroke="A" x="10" y="8" width="7" height="6" rx="1"/>'),
    "menu_fenetre > info": ('<rect x="3" y="4" width="18" height="16" rx="1.5"/><path d="M12 11v5"/>'
                            '<path stroke="A" d="M12 7.8v.2"/>'),
    "menu_fenetre > deuxieme image": ('<rect x="2.5" y="5" width="12" height="10" rx="1.2"/>'
                                      '<rect stroke="A" x="9.5" y="9" width="12" height="10" rx="1.2"/>'),
    "menu_fenetre > calques": ('<path d="M12 3 3 7.5 12 12l9-4.5z"/><path d="M3 12l9 4.5 9-4.5"/>'
                               '<path stroke="A" d="M3 16.5 12 21l9-4.5"/>'),
    "menu_fenetre > apercu en petit": (CADRE + '<rect stroke="A" x="12" y="12" width="6" height="5" rx="1"/>'
                                       '<path d="M6.5 8h5M6.5 11h3"/>'),
    "a_verrou_panneaux": "=cadenas",
    "a_ajouter_police": '<path d="M3 18 7.5 6l4.5 12M4.8 14h5.4"/><path stroke="A" d="M17.5 9v7M14 12.5h7"/>',
    "a_copier_matiere": ('<rect x="3.5" y="3.5" width="12" height="12" rx="1.5"/><path d="M19 8.5h.5a1 1 0 0 1 1 1v10a1 1 '
                         '0 0 1-1 1h-10a1 1 0 0 1-1-1V19"/><path stroke="A" d="M6 12.5l6.5-6.5M9.5 13l3.5-3.5"/>'),
    "a_coller_matiere": PRESSE + '<path stroke="A" d="M8.5 16.5l6-6M12 17l3.5-3.5"/>',
    "a_filtre_bombe": ('<rect x="4" y="9" width="8" height="12" rx="1.5"/><path d="M6 9V6.5h4V9"/>'
                       '<path stroke="A" d="M13.5 6h.01M16.5 4h.01M16.5 7.5h.01M20 3h.01M20 6.5h.01M20 10h.01"/>'),
    "a_effacer_marques": ('<path d="M12 3a6 6 0 0 0-6 6c0 4.5 6 11 6 11s6-6.5 6-11a6 6 0 0 0-6-6z"/>'
                          '<path stroke="A" d="M9.8 6.8l4.4 4.4M14.2 6.8l-4.4 4.4"/>'),
    "Calque/Récupérer un lettrage…": (SEL + '<path stroke="A" d="M8 16.5 12 7l4 9.5M9.4 13.5h5.2"/>'),
    "a_plein_ecran": ('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>'
                      '<path stroke="A" d="M4 4l5 5M20 4l-5 5M4 20l5-5M20 20l-5-5"/>'),
    "a_chercher_commande": ('<path d="M3 6h9M3 11h6M3 16h5"/><circle stroke="A" cx="15.5" cy="13.5" r="4.5"/>'
                            '<path stroke="A" d="M19 17l2.5 2.5"/>'),
    "a_raccourcis_clavier": ('<rect x="2.5" y="4" width="19" height="11" rx="1.5"/><path d="M6 7.5h.01M9.5 7.5h.01'
                             'M13 7.5h.01M16.5 7.5h.01M8 11.5h8"/><path stroke="A" d="M12 21.5l.6-2.5 4-4 2 2-4 4z"/>'),
}


def corps(nom: str, dessins: dict[str, str], profondeur: int = 0) -> str | None:
    """Tracé d'une icône : d'abord les dessins de base, puis ce tableau (« =nom » : renvoi)."""
    c = dessins.get(nom) or COMMANDES.get(nom)
    if c and c.startswith("=") and profondeur < 3:
        return corps(c[1:], dessins, profondeur + 1)
    return c
