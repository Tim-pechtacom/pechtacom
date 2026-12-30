# Textes de la nouvelle version du site.
# Tout ce qui est écrit ici peut être modifié librement, puis on relance build.py.

CONTACT_EMAIL = "contact@pechtacom.fr"
RESEAUX = [
    ("Instagram", "https://www.instagram.com/pechtacom/"),
    ("LinkedIn", "https://www.linkedin.com/company/pech-tacom/"),
    ("Facebook", "https://www.facebook.com/profile.php?id=61560342137131"),
]

# Mentions légales. Une ligne vide ("") n'est pas affichée sur le site.
# La loi demande aussi : nom complet de l'entrepreneur, adresse, téléphone et SIRET.
LEGAL = dict(
    editeur="Pech'tacom, Strasbourg", statut="", siret="", adresse="", telephone="", responsable="",
    conservation="",   # exemple : "Nous supprimons les demandes sans suite au bout de 12 mois."
)

# Ordre d'affichage sur la page Projets (le plus récent d'abord).
ORDRE = [
    "octobre-rose-innenheim", "croec", "pompiers-innenheim", "association-innenheim",
    "virtual-room", "cirk-etoile", "restaurant-mandala", "le-village-secret",
    "bomb-squad", "ateliere-spa", "prestation-immobiliere",
]

# Projets montrés sur l'accueil.
ACCUEIL = ["bomb-squad", "restaurant-mandala", "ateliere-spa", "croec", "virtual-room", "octobre-rose-innenheim"]

# Filtres de la page Projets : (code, libellé). Les codes viennent des catégories de chaque projet.
FILTRES = [
    ("photographie", "Photo"),
    ("video", "Vidéo"),
    ("reseaux-sociaux", "Réseaux sociaux"),
    ("graphisme", "Graphisme"),
    ("drone", "Drone"),
]

PROJETS = {
    "octobre-rose-innenheim": dict(
        titre="Octobre Rose – Marche nocturne d'Innenheim", court="Octobre Rose à Innenheim",
        resume="Reportage photo de la marche nocturne d'Innenheim, dont nous étions partenaires.",
        client="Événement associatif", lieu="Innenheim", annee="2026", mois="Septembre 2026",
        services=["Photo"], cats=["photographie"],
        texte=[
            "Octobre Rose sensibilise au dépistage du cancer du sein. À Innenheim, l'événement prend la forme d'une marche de nuit à travers la commune, en gilets roses et lampes frontales. Pech'tacom était partenaire de cette édition.",
            "Nous avons photographié la soirée du début à la fin : le stand et ses goodies vendus pour la cause, les groupes de marcheurs, les bénévoles qui sécurisaient le parcours et les arbres éclairés en rose au bord de l'étang.",
        ]),
    "croec": dict(
        titre="CROEC – Success Golf Cup", court="CROEC – Success Golf Cup",
        resume="Photos et vidéo de la journée golf annuelle de l'Ordre des experts-comptables.",
        client="Ordre professionnel", lieu=None, annee="2026",
        services=["Photo", "Vidéo"], cats=["photographie", "video"],
        texte=[
            "Chaque année, le Conseil régional de l'Ordre des experts-comptables (CROEC) réunit la profession autour de la Success Golf Cup : une journée de compétition et de rencontres.",
            "Nous avons couvert toute la journée, du parcours à la remise des prix. Le CROEC dispose d'un reportage photo et d'une vidéo pour communiquer sur l'événement et préparer l'édition suivante.",
        ]),
    "pompiers-innenheim": dict(
        titre="Les jeunes sapeurs-pompiers d'Innenheim", court="Pompiers d'Innenheim",
        resume="Photos, vidéos et images de drone de l'inauguration de la section des jeunes sapeurs-pompiers.",
        client="Association", lieu="Innenheim", annee="2025",
        services=["Photo", "Vidéo", "Drone"], cats=["photographie", "video", "drone"],
        texte=[
            "Pour inaugurer leur section, les jeunes sapeurs-pompiers d'Innenheim ont réalisé un exercice d'extinction sur un feu contrôlé.",
            "Nous avons filmé et photographié l'exercice : la préparation, l'intervention et les félicitations à la fin. Les vidéos sont au format vertical, prêtes pour les réseaux sociaux.",
        ]),
    "association-innenheim": dict(
        titre="Association des entreprises d'Innenheim", court="Association d'Innenheim",
        resume="Affiches, visuels pour les réseaux sociaux et vidéo de présentation des entreprises du village.",
        client="Association", lieu="Innenheim", annee="2025",
        services=["Graphisme", "Vidéo", "Réseaux sociaux", "Drone"], cats=["graphisme", "video", "reseaux-sociaux", "drone"],
        texte=[
            "L'association d'Innenheim organise des événements tout au long de l'année et fait connaître les entreprises du village.",
            "Nous avons créé une série d'affiches et de visuels qui se ressemblent d'un événement à l'autre, pour qu'on les reconnaisse au premier coup d'œil. Ils sont prêts à imprimer et à publier. Nous avons aussi réalisé une vidéo de présentation des entreprises.",
        ]),
    "virtual-room": dict(
        titre="Virtual Room", court="Virtual Room",
        resume="Photos des salles de jeu en réalité virtuelle, pour le site et les réseaux sociaux.",
        client="Salle de jeux en réalité virtuelle", lieu="Strasbourg", annee="2025",
        services=["Photo", "Réseaux sociaux"], cats=["photographie", "reseaux-sociaux"],
        texte=[
            "Virtual Room propose des escape games en réalité virtuelle à Strasbourg.",
            "Nous avons photographié les joueurs et les salles en donnant envie de jouer, sans dévoiler les énigmes. Les images sont prêtes pour Instagram, les stories et les supports de l'établissement.",
        ]),
    "cirk-etoile": dict(
        titre="Cirk'&toile", court="Cirk'&toile",
        resume="Visuels et vidéos pour les réseaux sociaux d'une compagnie de cirque.",
        client="Compagnie de cirque", lieu="Strasbourg", annee="2026",
        services=["Réseaux sociaux", "Graphisme"], cats=["reseaux-sociaux", "graphisme"],
        texte=[
            "Cirk'&toile est une compagnie de cirque contemporain qui mêle acrobatie, théâtre et poésie.",
            "Nous avons créé leurs publications et leurs vidéos pour les réseaux sociaux, ainsi que des affiches et des flyers, dans un style fidèle à leur univers.",
        ]),
    "restaurant-mandala": dict(
        titre="Restaurant Mandala", court="Restaurant Mandala",
        resume="Pack photo des plats et de la salle, puis publications régulières sur les réseaux sociaux.",
        client="Restaurant", lieu="Strasbourg", annee="2025",
        services=["Photo", "Réseaux sociaux"], cats=["photographie", "reseaux-sociaux"],
        texte=[
            "Le Mandala est un restaurant aux assiettes très colorées. Il voulait être plus présent sur les réseaux sociaux.",
            "Nous avons photographié les plats, la salle et les détails de la décoration. Ces photos alimentent ensuite leurs publications, à un rythme régulier.",
        ]),
    "le-village-secret": dict(
        titre="Le Village Secret", court="Le Village Secret",
        resume="Reportage photo d'un lieu caché, pour le faire découvrir sans le dénaturer.",
        client="Lieu atypique", lieu="Strasbourg", annee="2025",
        services=["Photo"], cats=["photographie"],
        texte=[
            "Le Village Secret est un lieu atypique, un peu caché, que l'on découvre souvent par hasard.",
            "Nous l'avons photographié tel qu'il est : ses ruelles, ses matières et ses lumières. Le but était de donner envie de venir sans transformer l'endroit.",
        ]),
    "bomb-squad": dict(
        titre="Bomb Squad", court="Bomb Squad",
        resume="Photos et vidéos d'un escape game à Strasbourg, pour son site et ses réseaux.",
        client="Escape game", lieu="Strasbourg", annee="2026",
        services=["Photo", "Vidéo"], cats=["photographie", "video"],
        texte=[
            "Bomb Squad est un escape game du centre de Strasbourg, près de l'arrêt de tram Broglie. Les joueurs ont un temps limité pour réussir leur mission.",
            "Nous avons photographié et filmé les décors et les joueurs comme dans un film, sans révéler les énigmes. Bomb Squad utilise ces images sur son site, ses réseaux sociaux et ses supports imprimés.",
        ]),
    "ateliere-spa": dict(
        titre="L'Atelière SPA", court="L'Atelière SPA",
        resume="Reportage photo d'un spa et espace de coworking réservé aux femmes.",
        client="Spa et coworking", lieu="Lingolsheim", annee="2026",
        services=["Photo"], cats=["photographie"],
        texte=[
            "L'Atelière SPA, à Lingolsheim, réunit un espace bien-être et un coworking réservés aux femmes.",
            "Nous avons photographié les espaces, les matières et les lumières douces du lieu, pour que l'on puisse s'y projeter avant de réserver.",
        ]),
    "prestation-immobiliere": dict(
        titre="Photos et vidéos immobilières", court="Prestation immobilière",
        resume="Photos d'intérieur, vues de drone et visite vidéo pour mettre en valeur un bien à vendre.",
        client="Annonces immobilières", lieu="Strasbourg et alentours", annee="2025",
        services=["Photo", "Drone", "Vidéo"], cats=["photographie", "drone", "video"],
        texte=[
            "Pour une annonce immobilière, les photos décident souvent si l'on clique ou non.",
            "Nous proposons des photos d'intérieur, des vues aériennes au drone et une visite vidéo du bien, du studio en ville à la maison avec jardin.",
        ]),
}

# Équipe (textes tirés de la page « À propos » actuelle, raccourcis).
EQUIPE = [
    dict(nom="Tim", role="Photographe et vidéaste", photo="/assets/equipe/tim.webp",
         bio="Autodidacte, formé au montage vidéo. Il fait les prises de vues, les tournages et le montage. Il aime raconter une histoire en images."),
    dict(nom="Chloé", role="Directrice artistique", photo="/assets/equipe/chloe.webp",
         bio="Diplômée d'e-artsup. Elle crée les logos, les affiches et les visuels pour les réseaux sociaux. Elle a travaillé dans une agence de communication et sur des projets avec les pompiers d'Innenheim et un cirque."),
]

FAQ = [
    ("Où êtes-vous basés ?", "À Strasbourg. Nous nous déplaçons dans l'Eurométropole et dans tout le Bas-Rhin."),
    ("Travaillez-vous avec des particuliers ?", "Oui : mariage, événement sportif, portrait seul ou en groupe. Nous travaillons aussi avec des associations, des commerces et des PME."),
    ("Quels sont vos délais ?", "Entre 2 et 6 semaines selon le projet. Le planning est indiqué dans le devis."),
    ("Combien ça coûte ?", "Nos prestations démarrent à 485 €. Le devis est gratuit et sans engagement. Un acompte de 30 % est demandé seulement après validation."),
    ("À qui appartiennent les fichiers ?", "À vous. Vous recevez des fichiers prêts à publier et vous en êtes propriétaire."),
]
