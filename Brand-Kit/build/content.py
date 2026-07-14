# -*- coding: utf-8 -*-
"""Source de vérité unique : couleurs, typographie, textes et structure de la
charte graphique + plan marketing Dunamis HolyDays 2026.
Alimente à la fois le rendu PDF (HTML/Chrome) et le rendu PPTX (python-pptx)."""

# ----------------------------------------------------------------- utilitaires
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_cmyk(r, g, b):
    if (r, g, b) == (0, 0, 0):
        return (0, 0, 0, 100)
    rp, gp, bp = r/255, g/255, b/255
    k = 1 - max(rp, gp, bp)
    c = (1 - rp - k) / (1 - k)
    m = (1 - gp - k) / (1 - k)
    y = (1 - bp - k) / (1 - k)
    return tuple(round(x*100) for x in (c, m, y, k))

def specs(h):
    r, g, b = hex_to_rgb(h)
    return {
        "hex": h.upper(),
        "rgb": f"{r}, {g}, {b}",
        "cmyk": "C{} M{} J{} N{}".format(*rgb_to_cmyk(r, g, b)),
    }

# ----------------------------------------------------------------- PALETTE MAÎTRE
# hex ancrés sur les pixels réels du logo.
PALETTE = [
    ("Bleu Dunamis",   "#0C2C7C", "Couleur socle, autorité & foi. Textes de titre, « Dunamis », fonds sobres."),
    ("Or Sacré",       "#F7B500", "Le divin, la lumière, la croix. Accents, filets, éléments premium."),
    ("Rose Vibrant",   "#ED1B76", "Joie, jeunesse, énergie. Accent pan-marque, appels à l'action."),
    ("Orange Feu",     "#EF5A28", "Chaleur, convivialité, feu. Signature du BBQ Géant."),
    ("Vert Louange",   "#53A832", "Vie, vitalité, mouvement. Signature de Fit & Faith."),
    ("Bleu Konnexion", "#1CA0E3", "Confiance, réseau, clarté. Signature de ResHo Konnexion."),
    ("Violet Gloire",  "#8E3B9A", "Nuit, prestige, émerveillement. Signature de Soirée de Wow."),
    ("Brun BBQ",       "#4A3728", "Neutre chaud, terre, braises. Neutre du BBQ, textes courants."),
]

NEUTRALS = [
    ("Crème",  "#FAF6EF", "Fond de page principal, respiration, luminosité."),
    ("Blanc",  "#FFFFFF", "Fond pur, réserve, contours de sticker du logo."),
    ("Encre",  "#1E1A2E", "Texte courant sur fond clair (préférer au noir pur)."),
]

# accents pan-marque partagés par TOUS les événements
SHARED_ACCENTS = ["Or Sacré", "Rose Vibrant", "Bleu Dunamis"]

# ----------------------------------------------------------------- ÉVÉNEMENTS
EVENTS = [
    {
        "key": "cine",
        "name": "Soirée de Wow",
        "kicker": "Soirée Ciné",
        "date": "Samedi 8 Août 2026",
        "sig_name": "Violet Gloire",
        "sig": "#8E3B9A",
        "accent": "#F7B500",
        "mood": "Nuit étoilée, tapis rouge, projecteur, magie du grand écran.",
        "promise": "Une projection événement, du pop-corn, de l'émotion et un message qui touche le cœur.",
        "cues": ["Ciel nocturne + faisceaux de projecteur", "Bobine / écran / pop-corn en pictos dorés",
                 "Confettis violets & or", "Dégradé violet profond → violet lumineux"],
    },
    {
        "key": "fit",
        "name": "Fit & Faith",
        "kicker": "Journée Sportive",
        "date": "Samedi 15 Août 2026",
        "sig_name": "Vert Louange",
        "sig": "#53A832",
        "accent": "#1CA0E3",
        "mood": "Énergie, sueur saine, dépassement de soi, corps & esprit alignés.",
        "promise": "Tournois, défis fitness, échauffement collectif — bouger son corps, fortifier sa foi.",
        "cues": ["Silhouettes en mouvement (course, saut)", "Chevrons / lignes de vitesse",
                 "Vert vif + accents bleu ciel", "Dossards, sifflet, médaille en pictos"],
    },
    {
        "key": "resho",
        "name": "ResHo Konnexion",
        "kicker": "Journée Business",
        "date": "Samedi 22 Août 2026",
        "sig_name": "Bleu Konnexion",
        "sig": "#1CA0E3",
        "accent": "#0C2C7C",
        "mood": "Réseau, ambition sanctifiée, échanges, opportunités, élégance sobre.",
        "promise": "Networking chrétien, panels, pitchs et connexions d'affaires bénies.",
        "cues": ["Réseau de points reliés (constellation)", "Dégradé bleu ciel → navy",
                 "Accents dorés premium", "Badges, poignée de main, cartes en pictos"],
    },
    {
        "key": "bbq",
        "name": "BBQ Géant",
        "kicker": "Gospel BBQ",
        "date": "Samedi 29 Août 2026",
        "sig_name": "Orange Feu",
        "sig": "#EF5A28",
        "accent": "#4A3728",
        "mood": "Feu, braises, fumée, partage, grande tablée sous les étoiles.",
        "promise": "Grillades, concert gospel, stands, ambiance festive — annoncer la bonne nouvelle en fête.",
        "cues": ["Flammes & braises", "Orange feu + brun terre + crème",
                 "Sans-serif ultra-bold (déjà établi)", "Grill, épis, guitare en pictos"],
        "extra": "Lieu : Centre Culturel Blaise Senghor · 14h–20h · Ticket 2 000 F · T-shirts 5 000 F",
    },
]

# ----------------------------------------------------------------- TYPOGRAPHIE
TYPO = {
    "display": ("Montserrat ExtraBold / Black",
                "Titres, wordmarks d'événement, chiffres clés. Majuscules serrées, impact maximal."),
    "heading": ("Montserrat Bold / SemiBold",
                "Sous-titres, intertitres, boutons. Lisible et énergique."),
    "body": ("Open Sans / Inter Regular",
             "Textes courants, légendes, corps de message. Neutre et très lisible en petit."),
    "script": ("Caveat / brush du logo",
               "Uniquement pour touches manuscrites (« présente », citations courtes). Jamais en bloc de texte."),
    "scale": [
        ("Display XL", "72 pt", "Couvertures, titres héros"),
        ("Titre H1", "40 pt", "Titres de section"),
        ("Titre H2", "28 pt", "Sous-sections"),
        ("Intertitre", "20 pt", "Accroches, labels"),
        ("Corps", "12–14 pt", "Paragraphes"),
        ("Légende", "9–10 pt", "Notes, crédits"),
    ],
}

# ----------------------------------------------------------------- CONCEPT / ADN
VISION = {
    "baseline": "Un été de puissance. Une famille en fête.",
    "essence": ("« Dunamis » (δύναμις) — la puissance de Dieu. HolyDays — des jours saints "
                "vécus comme de vraies vacances. Quatre rendez-vous en Août 2026 pour s'amuser "
                "ensemble, rassembler le corps de Christ au Sénégal et évangéliser dans la joie."),
    "piliers": [
        ("Joie", "La fête comme langage. Couleurs vives, énergie, sourire."),
        ("Communion", "Rassembler le corps de Christ, toutes tribus confondues."),
        ("Mission", "Chaque événement est une porte ouverte pour évangéliser."),
        ("Excellence", "Servir Dieu avec un soin visuel et une qualité irréprochables."),
    ],
    "organisateur": "Église Vases d'Honneur Dakar",
}

# ----------------------------------------------------------------- LOGO — règles
LOGO_RULES = {
    "anatomie": [
        ("Le soleil & la croix dorés", "La lumière et la présence de Dieu au sommet, qui couronne tout."),
        ("« Dunamis » en navy", "La puissance, socle stable et autoritaire de l'identité."),
        ("« HolyDays » arc-en-ciel", "La diversité du corps de Christ et la joie des vacances."),
        ("Confettis & silhouettes bras levés", "La fête, la louange, les vies célébrées."),
        ("« 2026 »", "L'ancrage temporel de l'édition."),
    ],
    "versions": [
        "Couleur sur fond clair (Crème/Blanc) — version principale.",
        "Version transparente pour poser sur fonds colorés ou photos sombres.",
        "Monochrome navy — usages 1 couleur (tampon, fax, gravure).",
        "Monochrome blanc — sur fonds foncés ou couleur d'événement saturée.",
    ],
    "protection": "Zone de protection = hauteur de la lettre « D » de Dunamis autour de tout le logo.",
    "min_size": "Taille minimale : 40 mm de large en impression / 240 px à l'écran.",
    "dos": [
        "Utiliser les fichiers officiels fournis.",
        "Préserver la zone de protection.",
        "Poser la version transparente/blanche sur les fonds foncés.",
        "Garder le logo centré et bien lisible.",
    ],
    "donts": [
        "Ne pas déformer, incliner ou étirer.",
        "Ne pas recolorer ni changer les couleurs des lettres.",
        "Ne pas ajouter d'ombre, contour ou effet non prévu.",
        "Ne pas poser sur un fond chargé sans réserve/halo.",
        "Ne pas recréer le lettrage avec une autre police.",
    ],
}

# ----------------------------------------------------------------- APPLICATIONS
APPLICATIONS = [
    ("Bannière web / TV", "Logo maître + couleur de l'événement de la semaine, date bien visible."),
    ("Flyer A5", "Recto couleur événement, verso programme + infos pratiques."),
    ("Ticket / bracelet", "Couleur de l'événement, logo transparent, QR de contrôle."),
    ("T-shirt", "Logo ou message d'évangélisation, sérigraphie 1–2 couleurs (cf. Gospel BBQ)."),
    ("Story / post RS", "Format 1080×1920 & 1080×1080, gabarit par couleur d'événement."),
    ("Kakémono / roll-up", "Logo en haut, visuel plein, infos pratiques en bas."),
]

# ----------------------------------------------------------------- TON & VOIX
VOICE = {
    "attributs": ["Joyeux", "Chaleureux", "Inclusif", "Inspirant", "Simple"],
    "on_dit": ["« Viens comme tu es. »", "« On t'attend ! »", "« Un été de puissance. »",
               "« Ramène tes amis. »"],
    "on_evite": ["Le jargon religieux fermé", "Le ton culpabilisant", "Les phrases trop longues",
                 "L'anglais non traduit sans raison"],
}

# ----------------------------------------------------------------- PLAN MARKETING
MKT_OBJECTIFS = [
    "Faire connaître Dunamis HolyDays 2026 à toute l'église et au-delà.",
    "Remplir chaque événement (objectif BBQ : 500 personnes).",
    "Mobiliser les 12 tribus comme relais de diffusion.",
    "Créer une dynamique d'invitation (chaque membre ramène un ami non-chrétien).",
    "Évangéliser : faire des événements des portes d'entrée vers l'Évangile.",
]

MKT_AUDIENCES = [
    ("Membres de l'église", "Cœur de cible, ambassadeurs. Canaux : culte, WhatsApp, tribus."),
    ("Les 12 tribus", "Relais de diffusion démultiplicateurs. Canal : WhatsApp tribus."),
    ("Jeunes & familles", "Public festif, forte viralité RS. Canaux : RS, WhatsApp."),
    ("Invités / non-chrétiens", "Cible d'évangélisation, atteinte par le bouche-à-oreille et les RS."),
]

MKT_CANAUX = [
    ("Annonces de culte (TV) — chaque dimanche",
     "Canal n°1. Teaser dès le dimanche 12 juillet, puis un temps d'annonce chaque dimanche avec le visuel de l'événement de la semaine à l'écran."),
    ("Groupe WhatsApp de l'église",
     "Diffusion officielle : visuels, dates, rappels J-7/J-3/J-1, liens billetterie."),
    ("Groupes WhatsApp des 12 tribus",
     "Relais de proximité : chaque responsable de tribu partage et anime (challenge d'invitation, décompte)."),
    ("Réseaux sociaux de l'église",
     "Portée externe & évangélisation : posts, stories, comptes à rebours, reels des temps forts."),
]

MKT_PHASES = [
    ("Phase 1 — Teaser (12 → 18 juil.)",
     "Mystère. « Quelque chose se prépare… » Logo partiel/silhouette, aucune date révélée. Éveiller la curiosité."),
    ("Phase 2 — Révélation (19 → 25 juil.)",
     "Dévoilement du logo complet + calendrier des 4 événements. Save-the-date massif sur tous les canaux."),
    ("Phase 3 — Compte à rebours par événement (26 juil. → 29 août)",
     "Chaque semaine met en avant l'événement à venir avec SA couleur signature : annonce → rappels J-7/J-3/J-1 → jour J → recap."),
]

# planning dominical daté
MKT_SUNDAYS = [
    ("Dim 12 Juil", "TEASER MYSTÈRE", "Premier teaser à l'écran + WhatsApp. « Un été de puissance arrive. »"),
    ("Dim 19 Juil", "RÉVÉLATION", "Logo complet + calendrier des 4 événements dévoilés. Save-the-date."),
    ("Dim 26 Juil", "LINEUP + FOCUS SOIRÉE DE WOW", "Rappel des 4 dates, zoom sur la Soirée de Wow (violet)."),
    ("Dim 2 Août", "COMPTE À REBOURS — WOW (J-6)", "Dernière ligne droite Soirée de Wow. → Sam 8 : Soirée de Wow."),
    ("Dim 9 Août", "RECAP WOW + FOCUS FIT & FAITH", "Retour en images + lancement Fit & Faith (vert). → Sam 15."),
    ("Dim 16 Août", "RECAP FIT + FOCUS RESHO", "Bilan Fit & Faith + lancement ResHo Konnexion (bleu). → Sam 22."),
    ("Dim 23 Août", "RECAP RESHO + FOCUS BBQ", "Bilan ResHo + lancement BBQ Géant (orange). → Sam 29."),
    ("Dim 30 Août", "BILAN HOLYDAYS", "Témoignages, chiffres, remerciements, images des 4 événements."),
]

MKT_CADENCE = [
    ("J-14", "Save-the-date (visuel + date) sur WhatsApp église & tribus."),
    ("J-7", "Annonce officielle au culte + programme détaillé + billetterie."),
    ("J-3", "Rappel + preuve sociale (« déjà X inscrits, ramène un ami »)."),
    ("J-1", "Dernier appel : heure, lieu, infos pratiques, météo/tenue."),
    ("Jour J", "Live stories/reels pendant l'événement, invitation de dernière minute."),
    ("J+1", "Recap : photos, témoignages, teaser de l'événement suivant."),
]

MKT_KPIS = [
    "Présence par événement (objectif BBQ : 500).",
    "Tickets vendus & recettes (BBQ : billet 2 000 F, T-shirt 5 000 F).",
    "Portée & engagement RS (vues, partages, stories).",
    "Nombre d'invités non-chrétiens venus (via comptage/enquête).",
    "Réponses à l'appel / suivis d'évangélisation (âmes gagnées).",
]

CLOSING = "Que Dieu nous bénisse !"
