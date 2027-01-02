"""Generates the wireframe site's HTML pages.

Run from this folder:  python3 build.py
Every page is written as <path>/index.html so the clean URLs work
(/prayer/rosary/ etc.) on GitHub Pages or any static server.
"""
import hashlib
import re
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
ABOUT_FRIARS = "https://capuchinswest.org/"
UPDATED = "January 1, 2027"

# The San Francisco and Oakland resource pages are set aside for now.
# Set this to True to build them again under /resources/. They also need a
# link from the home page.
PUBLISH_RESOURCES = False

ICON = {
    "back": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>',
    "chev": '<svg class="chev" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
    "out": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7"/><path d="M8 7h9v9"/></svg>',
    "clock": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "phone": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
    "globe": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18"/></svg>',
}


def versioned(match):
    """Add a short fingerprint of the file's contents to its address, such as /assets/site.css?v=1a2b3c4d.
    Browsers keep saved copies of files for a while. A changed file gets a new address, so they fetch it
    right away instead of showing the new page with an old stylesheet or picture."""
    file = ROOT / match.group(1).lstrip("/")
    return f'"{match.group(1)}?v={hashlib.sha256(file.read_bytes()).hexdigest()[:8]}"'


def page(path, title, body, crumbs=None):
    crumb_html = ""
    if crumbs:
        # The back button goes up one level; the hierarchy beside it links to every level.
        parent, parent_href = crumbs[-2]
        parts = [f'<a href="{href}">{escape(label)}</a><span aria-hidden="true">›</span>' for label, href in crumbs[:-1]]
        parts.append(f'<span class="here" aria-current="page">{escape(crumbs[-1][0])}</span>')
        crumb_html = f'''<nav class="page-nav" aria-label="Page hierarchy">
  <a class="back-button" href="{parent_href}" aria-label="Back to {escape(parent)}">{ICON["back"]}</a>
  <p class="trail">{"".join(parts)}</p>
</nav>
'''
    place_links = ""
    if PUBLISH_RESOURCES:
        place_links = """      <a class="desktop-only" href="/resources/sf/">San Francisco</a>
      <a class="desktop-only" href="/resources/oak/">Oakland</a>
"""
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Capuchin Family Kitchen</title>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/"><img src="/assets/img/logo.png" alt="Capuchin Family Kitchen" width="72" height="60"></a>
    <nav class="nav" aria-label="Main">
{place_links}      <a href="{ABOUT_FRIARS}">About the Friars ↗</a>
    </nav>
  </div>
</header>
<main>
  <div class="wrap">
{crumb_html}{body}
  </div>
</main>
<footer class="site-footer">
  <div class="wrap"><p>This website is built by volunteers. No part of it generates revenue. <span class="keep">It was last updated {UPDATED}.</span></p></div>
</footer>
</body>
</html>
"""
    html = re.sub(r'"(/assets/[^"?]+)"', versioned, html)
    out = ROOT / path.strip("/") / "index.html" if path != "/" else ROOT / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print("wrote", out.relative_to(ROOT))


def section(slug, body):
    """One part of a long page. The slug lets links jump to it, such as /#prayer."""
    return f"""<section class="section" id="{slug}">
{body}
</section>"""


def youtube(video_id, title):
    """An embedded video, from YouTube's no-cookie address for visitors' privacy."""
    return f'<iframe class="video" src="https://www.youtube-nocookie.com/embed/{video_id}" title="{escape(title)}" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>'


def tile(href, title, sub=None, img=None):
    """img: a small square picture for the left side. It repeats the title, so it has no alt text."""
    # An arrow pointing up and out means the link leaves this site.
    arrow = ICON["out"].replace("<svg", '<svg class="chev"', 1) if href.startswith("http") else ICON["chev"]
    sub_html = f'<span class="tile-sub">{escape(sub)}</span>' if sub else ""
    css_class = "tile pictured" if img else "tile"
    img_html = f'<img src="/assets/img/{img}" alt="" width="320" height="320">' if img else ""
    return f'<a class="{css_class}" href="{href}">{img_html}<span class="tile-text"><span class="tile-title">{escape(title)}</span>{sub_html}</span>{arrow}</a>'


def photo_button(href, img, alt, pos, title, sub, dark=False):
    """dark: darken the whole photo, for busy pictures that compete with the words."""
    css_class = "mass dark" if dark else "mass"
    return f"""<a class="{css_class}" href="{href}">
  <img src="/assets/img/{img}" alt="{escape(alt)}" style="object-position: {pos}">
  <span class="scrim" aria-hidden="true"></span>
  <span class="mass-text">
    <span class="tile-text"><span class="mass-title">{escape(title)}</span><span class="mass-sub">{escape(sub)}</span></span>
    <span class="badge">{ICON["out"]}</span>
  </span>
</a>"""


def saint_button(slug, href, img, alt, name, sub=None, keep=None, arrow=False):
    """A painting on the right that fades into its own background color, with words on the left.
    slug: the CSS class that holds this painting's colors and framing (see assets/site.css).
    keep: a phrase in the name that should stay on one line.
    arrow: show a small arrow just after the name."""
    name_html = escape(name)
    if keep:
        name_html = name_html.replace(escape(keep), f'<span class="keep">{escape(keep)}</span>')
    sub_html = f'<span class="saint-sub">{escape(sub)}</span>' if sub else ""
    return f"""<a class="saint {slug}" href="{href}">
  <img src="/assets/img/{img}" alt="{escape(alt)}">
  <span class="saint-text"><span class="saint-name">{name_html}{ICON["chev"] if arrow else ""}</span>{sub_html}</span>
</a>"""


def resource(n, kind):
    return f"""<li class="resource">
  <div class="who"><h2>[{kind} resource {n}]</h2><p class="blurb">[One line describing the resource]</p></div>
  <div class="meta hours">{ICON["clock"]}[Days · hours]</div>
  <div class="reach">
    <div class="meta phone">{ICON["phone"]}[Phone number]</div>
    <a class="desktop-web" href="#">{ICON["globe"]}Website ↗</a>
  </div>
  <div class="actions">
    <a class="btn btn-call" href="#">{ICON["phone"]}Call</a>
    <a class="btn btn-web" href="#">{ICON["globe"]}Website ↗</a>
  </div>
</li>"""


# Each saint's picture, used on the button and at the top of the saint's page: (file, description, width, height)
SAINT_PICTURES = {
    "st-michael": ("st_michael.jpg",
        "Icon of St. Michael with dark wings and a red staff, on a gold background", 456, 490),
    "st-maximilian-kolbe": ("st_maximilian_kolbe.jpg",
        "Illustration of St. Maximilian Kolbe in a brown habit and a striped prison uniform, with a halo behind his head", 560, 655),
    "st-maria-goretti": ("st_maria_goretti.jpg",
        "Painting of St. Maria Goretti as a girl with long auburn hair, in a white dress", 293, 436),
    "st-francis": ("st_francis_kunz.jpg",
        "Painting of St. Francis in a dark hood with a green halo, his wounded hands crossed on his chest", 554, 700),
}

# The line under a saint's picture on the saint's page, for the pictures that have one.
SAINT_CAPTIONS = {
    "st-michael": """
  <figcaption><a href="https://commons.wikimedia.org/wiki/File:Mikharkhangel.jpg"><span>Saint Catherine's Monastery,</span> <span>Mount Sinai (13th century)</span></a></figcaption>""",
    "st-francis": """
  <figcaption><span>Fritz Kunz,</span> <span>Saint Francis of Assisi (1908)</span></figcaption>""",
    "st-maximilian-kolbe": """
  <figcaption><a href="https://www.saintsalivepodcast.com/episodes/saint-maximilian-kolbe"><span>Saints Alive,</span> <span>Saint Maximilian Kolbe (2023)</span></a></figcaption>""",
    "st-maria-goretti": """
  <figcaption><a href="https://commons.wikimedia.org/wiki/File:Maria_Goretti.jpg"><span>Giuseppe Brovelli-Soffredini,</span> <span>Maria Goretti (1929)</span></a></figcaption>""",
}

# Every finished saint button, in order. Add each new one here, its picture above, and its colors and framing in assets/site.css.
SAINTS = [
    saint_button("michael", "/saints/st-michael/", *SAINT_PICTURES["st-michael"][:2],
                 "St. Michael the Archangel", "For those seeking protection", keep="the Archangel"),
    saint_button("kolbe", "/saints/st-maximilian-kolbe/", *SAINT_PICTURES["st-maximilian-kolbe"][:2],
                 "St. Maximilian Kolbe", "For those with chemical\u00a0addiction and those in prison"),
    saint_button("goretti", "/saints/st-maria-goretti/", *SAINT_PICTURES["st-maria-goretti"][:2],
                 "St. Maria Goretti", "For survivors of sexual assault"),
    saint_button("francis", "/saints/st-francis/", *SAINT_PICTURES["st-francis"][:2],
                 "St. Francis of Assisi", "For those in need", keep="of Assisi"),
]

saints_html = "\n".join(SAINTS)
saints_section = section("saints", f"""<div class="intro">
  <h2>Saints: Friends and advocates in Heaven</h2>
  <p>A saint is anyone who is in heaven. The Church formally recognizes some of them through a process called canonization, which gives them the title "St." But canonization doesn't make someone a saint; it recognizes that they already are one.</p>
  <p>As Catholics, we believe the saints remain connected to us on earth, care about us when we face struggles like the ones they knew, and pray for us. When we pray to a saint, we are asking them to pray to God for us.</p>
</div>
{saints_html}""")


def saint_page(slug, name, short_name, prayer, learn_more):
    """A saint's own page: name, picture, prayer with its own title, and a button to read more.
    prayer: plain text; line breaks are kept, and a blank line starts a new verse."""
    verses = "\n".join(
        "  <p>" + "".join(f"<span>{escape(line, quote=False)} </span>" for line in verse.splitlines()) + "</p>"
        for verse in prayer.strip().split("\n\n"))
    img, alt, width, height = SAINT_PICTURES[slug]
    page(f"/saints/{slug}/", name, f"""<div class="intro"><h1>{escape(name)}</h1></div>
<figure class="portrait">
  <img src="/assets/img/{img}" alt="{escape(alt)}" width="{width}" height="{height}">{SAINT_CAPTIONS.get(slug, "")}
</figure>
<div class="verses">
  <h2>Prayer to {escape(name)}</h2>
{verses}
</div>
<div class="tiles one centered learn-more">
  {tile(learn_more, f"Learn more about {short_name}")}
</div>""",
         crumbs=[("Saints", "/#saints"), (short_name, "")])


saint_page("st-michael", "St. Michael the Archangel", "St.\u00a0Michael", """
St. Michael the Archangel, defend us in battle.

Be our protection against the wickedness and snares of the devil.

May God rebuke him, we humbly pray,
and do thou, O Prince of the heavenly hosts,
by the power of God,
cast into hell Satan and all the evil spirits,
who prowl about the world seeking the ruin of souls.

Amen.
""", "https://www.catholic.com/tract/st-michael-the-archangel-catholic-answers-guide-to-the-powerful-prayer")

saint_page("st-francis", "St. Francis of Assisi", "St.\u00a0Francis", """
Saint Francis, you showed us how to surrender everything to God,
to sacrifice our attachments, fears, and worldly aspirations
so that—totally empty—we may be filled by Christ.

You joined Jesus in his poverty:
lacking food, clothing, and a place to lay your head.
You wished to give your very self to those in need,
and God filled you with peace, joy, and profound love.

Please pray that we too may unite the crosses in our hearts with the cross of Christ
and bear it forward—humble and endurant—one day at a time.

Amen.
""", "https://reallifecatholic.com/how-st-francis-assisi-changed-world/")

saint_page("st-maria-goretti", "St. Maria Goretti", "St.\u00a0Maria Goretti", """
St. Maria Goretti,
you were young when violence was done to you,
and God never left your side.

Pray for all who have survived sexual assault.

Where they carry shame that was never theirs,
ask the Lord to lift it.

Where they are afraid,
ask him to give them safety and rest.

Where they have been silenced or doubted,
may they be heard and believed.

Send them faithful friends and skilled helpers,
and let them heal in their own time.

May they know that their dignity was never lost,
and that they are precious in God's sight.

Through Christ our Lord. Amen.
""", "https://mgoretti.org/mgstory")

saint_page("st-maximilian-kolbe", "St. Maximilian Kolbe", "St.\u00a0Maximilian Kolbe", """
St. Maximilian Kolbe,
in a place built to destroy hope,
you gave your life so that another man might live.

Pray for all who are held captive today:
by addiction, by prison walls, by fear or despair.

Stay close to those who feel forgotten,
and remind them that no one is only a number to God.

Ask the Lord to give them strength for this day,
companions for the road,
and mercy each time they begin again.

Teach us to love as you loved, without counting the cost.

Entrust us all to Mary Immaculate,
who leads us to her Son.

Through Christ our Lord. Amen.
""", "https://www.stmaximiliankolbechurch.com/about-us/biography-of-saint-maximilian")

prayer_section = section("prayer", f"""<div class="intro">
  <h2>Prayer: Talking to God</h2>
  <p>There are many ways to talk to God. The Rosary and litanies are two patterns of prayer that have been practiced by Catholics for centuries.</p>
</div>
{saint_button("rosary", "/prayer/rosary/", "our_lady_of_rosary.jpg",
              "Painting of Our Lady of the Rosary in a red dress, holding up rosary beads against a golden sky with cherubs", "The Rosary", arrow=True)}
{saint_button("litanies", "/prayer/litanies/", "st_francis.jpg",
              "Painting of St. Francis praying in a hooded brown habit, looking up and holding a skull", "Litanies", arrow=True)}""")

# Bishop Robert Barron's videos, in the traditional order of the mysteries.
MYSTERIES = [
    ("joyful", "The Joyful Mysteries", "ckUJRg04jyg",
     "Five mysteries from the early life of Jesus"),
    ("luminous", "The Luminous Mysteries", "b2EjBt2PFpc",
     "Five mysteries from the ministry of Jesus"),
    ("sorrowful", "The Sorrowful Mysteries", "ry7FbjkN-p0",
     "Five mysteries from the crucifixion of Jesus"),
    ("glorious", "The Glorious Mysteries", "WoJ1hQTVdSo",
     "Five mysteries beginning with the resurrection of Jesus"),
]
mysteries_html = "\n".join(
    section(slug, f'<div class="intro"><h2>{title}</h2><p>{text}</p></div>\n{youtube(video_id, title)}') for slug, title, video_id, text in MYSTERIES)

# The US bishops' guide is at https://www.usccb.org/how-to-pray-the-rosary
page("/prayer/rosary/", "The Rosary", f"""<div class="intro">
  <h1>The Rosary</h1>
  <p>The Rosary uses a string of beads to organize a series of meditative prayers. Moving around the beads, we meditate on five mysteries from the lives of Jesus and Mary, focusing on one mystery for each set of ten beads (called a "decade").</p>
  <p>Starting at the Crucifix, we say the Apostles' Creed. We pray the Our Father on the first bead, a Hail Mary on each of the next three, and then a Glory Be. From there, the pattern repeats for each mystery: an Our Father on the stand-alone bead, a Hail Mary on each of the ten beads, and a Glory Be at the end. After the fifth mystery, we close with the Hail, Holy Queen.</p>
  <p>If you're just learning, the priest in the following videos guides you through the entire Rosary. He explains each mystery and shows your progress as you go.</p>
</div>
{mysteries_html}""",
     crumbs=[("Prayer", "/#prayer"), ("The Rosary", "")])

# Every finished litany, in order, with the small square picture for its button. Add each new one here.
LITANIES = [
    ("litany-of-trust", "Litany of Trust", "thumb_divine_mercy.jpg"),
    ("litany-of-humility", "Litany of Humility", "thumb_annunciation.jpg"),
    ("litany-of-chastity", "Litany of Chastity", "thumb_st_joseph.jpg"),
    ("litany-of-the-saints", "Litany of the Saints", "thumb_ascension.jpg"),
]

litany_tiles = "\n".join("  " + tile(f"/prayer/{slug}/", title, img=img) for slug, title, img in LITANIES)
page("/prayer/litanies/", "Litanies", f"""<div class="intro">
  <h1>Litanies</h1>
  <p>Litanies are prayers of repeated requests. They can be prayed alone or with a call-and-response pattern in a group.</p>
</div>
<div class="tiles one">
{litany_tiles}
</div>""",
     crumbs=[("Prayer", "/#prayer"), ("Litanies", "")])


def petition(call, response=None):
    """One line of a litany and its response, if it has one."""
    response_html = f'<span class="response">{escape(response, quote=False)}</span>' if response else ""
    return f'<p class="petition"><span class="call">{escape(call, quote=False)}</span>{response_html}</p>'


def litany(response, petitions):
    """Part of a litany where every petition has the same response."""
    return "\n".join(petition(p, response) for p in petitions)


# Text and images from the Sisters of Life's printable PDF. The blue block
# carries their credit and reprint permission, so keep it on the page.
TRUST_DELIVER = [
    "From the belief that I have to earn Your love",
    "From the fear that I am unlovable",
    "From the false security that I have what it takes",
    "From the fear that trusting You will leave me more destitute",
    "From all suspicion of Your words and promises",
    "From the rebellion against childlike dependency on You",
    "From refusals and reluctances in accepting Your will",
    "From anxiety about the future",
    "From resentment or excessive preoccupation with the past",
    "From restless self-seeking in the present moment",
    "From disbelief in Your love and presence",
    "From the fear of being asked to give more than I have",
    "From the belief that my life has no meaning or worth",
    "From the fear of what love demands",
    "From discouragement",
]
TRUST_TRUST = [
    "That You are continually holding me, sustaining me, loving me",
    "That Your love goes deeper than my sins and failings and transforms me",
    "That not knowing what tomorrow brings is an invitation to lean on You",
    "That You are with me in my suffering",
    "That my suffering, united to Your own, will bear fruit in this life and the next",
    "That You will not leave me orphan, that You are present in Your Church",
    "That Your plan is better than anything else",
    "That You always hear me and in Your goodness always respond to me",
    "That You give me the grace to accept forgiveness and to forgive others",
    "That You give me all the strength I need for what is asked",
    "That my life is a gift",
    "That You will teach me to trust You",
    "That You are my Lord and my God",
    "That I am Your beloved one",
]
SISTERS_ALT = (
    "Sisters of Life, sistersoflife.org. Written by the Sisters of Life. "
    "Permission granted to reprint for personal or parish use. Please do not resell copies or alternative reproductions. "
    "Nihil Obstat: Reverend Peter Heasley - Censor Librorum. "
    "Imprimatur: Reverend Monsignor Joseph P. LaMorte, Vicar General, Archdiocese of New York - May 1, 2023"
)

page("/prayer/litany-of-trust/", "Litany of Trust", f"""<div class="intro"><h1>Litany of Trust</h1></div>
<figure class="portrait">
  <img src="/assets/img/divine_mercy.jpg" alt="Painting of Jesus with one hand raised in blessing and red and white rays shining from His heart, captioned: Jesus, I trust in You." width="640" height="1218">
  <figcaption><a href="https://commons.wikimedia.org/wiki/File:Divine_Mercy.jpeg"><span>Hyła,</span> <span>Divine Mercy (1943)</span></a></figcaption>
</figure>
<div class="litany">
{litany("Deliver me, Jesus.", TRUST_DELIVER)}
</div>
<div class="litany">
{litany("Jesus, I trust in You.", TRUST_TRUST)}
<a class="credit" href="https://sistersoflife.org/"><img src="/assets/img/sisters_of_life.jpg" alt="{SISTERS_ALT}" width="980" height="1002" loading="lazy"></a>
</div>""",
     crumbs=[("Prayer", "/#prayer"), ("Litanies", "/prayer/litanies/"), ("Litany of Trust", "")])

HUMILITY_DELIVER = [
    "From the desire of being esteemed,",
    "From the desire of being loved,",
    "From the desire of being extolled,",
    "From the desire of being honored,",
    "From the desire of being praised,",
    "From the desire of being preferred to others,",
    "From the desire of being consulted,",
    "From the desire of being approved,",
    "From the fear of being humiliated,",
    "From the fear of being despised,",
    "From the fear of suffering rebukes,",
    "From the fear of being calumniated,",
    "From the fear of being forgotten,",
    "From the fear of being ridiculed,",
    "From the fear of being wronged,",
    "From the fear of being suspected,",
]
HUMILITY_GRACE = [
    "That others may be loved more than I,",
    "That others may be esteemed more than I,",
    "That, in the opinion of the world, others may increase and I may decrease,",
    "That others may be chosen and I set aside,",
    "That others may be praised and I unnoticed,",
    "That others may be preferred to me in everything,",
    "That others may become holier than I, provided that I may become as holy as I should,",
]

page("/prayer/litany-of-humility/", "Litany of Humility", f"""<div class="intro"><h1>Litany of Humility</h1></div>
<figure class="portrait square">
  <img src="/assets/img/annunciation.jpg" alt="Painting of the Annunciation: Mary kneels with her hands crossed on her chest as the angel Gabriel, holding lilies, points to a dove above" width="1156" height="1152">
  <figcaption><a href="https://commons.wikimedia.org/wiki/File:Bartolom%C3%A9_Esteban_Murillo_The_Annunciation.jpg"><span>Bartolomé Esteban Murillo,</span> <span>The Annunciation (1680)</span></a></figcaption>
</figure>
<div class="litany">
{petition("O Jesus! meek and humble of heart,", "Hear me.")}
{litany("Deliver me, Jesus.", HUMILITY_DELIVER)}
{litany("Jesus, grant me the grace to desire it.", HUMILITY_GRACE)}
</div>
{youtube("1GitBuGqgRE", "Pray with Us: The Litany of Humility")}""",
     crumbs=[("Prayer", "/#prayer"), ("Litanies", "/prayer/litanies/"), ("Litany of Humility", "")])

# From the Echo Community PDF. It writes each long response once, then "..."; here every one is written out.
CHASTITY_OPENING = [
    ("Lord have mercy on me,", "Christ have mercy on me."),
    ("Lord have mercy on me, Christ hear me,", "Christ graciously hear me."),
    ("God the Father of heaven,", "Have mercy on me."),
    ("God the Son, Redeemer of the World,", "Have mercy on me."),
    ("God the Holy Spirit,", "Have mercy on me."),
    ("Holy Trinity, One God,", "Have mercy on me."),
    ("Mary, Most Pure,", "Pray for me."),
    ("Joseph, Most Chaste,", "Pray for me."),
    ("Jesus, Burning Fire of Love,", "Heal and restore me."),
]
CHASTITY_DELIVER = [
    "From the lie that I am not good,",
    "From the lie that I am not wanted,",
    "From the lie that I am not chosen,",
    "From the lie that I alone am responsible for my healing and freedom,",
    "From the lie that I alone am responsible for my holiness,",
    "From the lie that I am alone in the battle for purity,",
    "From the lie that I have not been forgiven by You,",
    "From the temptation to grasp at others to fill my heart,",
    "From the temptations toward masturbation and pornography,",
    "From the temptation to run and hide from Your loving gaze,",
    "From the temptation to use and objectify others,",
    "From any resentment toward the Father’s plan for sexuality,",
    "From any resentment toward my own body,",
    "From any rejection of the gift of my masculinity/femininity,",
    "From all forms of violence against my own dignity and the dignity of others,",
    "From the sting of my past mistakes for which I’ve been forgiven,",
]
CHASTITY_HELP = [
    "That I may reject affections for all sexual sin and every temptation to impurity,",
    "That I may resist any shame that leads me to shut You out of my heart,",
    "That I may believe that my sexual desire is inherently good and a gift from You,",
    "That I may embrace the call to authentic love and all of its demands,",
    "That I may embrace and safeguard authentic love and life in every sincere gift of myself,",
    "That I may embrace the joys and crosses of my current state in life,",
    "That I may seek to be a sincere gift to everyone I encounter,",
    "That I may bring all of my struggles with chastity to the foot of the cross,",
    "That I may more fully receive and embrace the gift of my masculinity/femininity,",
    "That I may have the courage to defend the dignity of my brothers and sisters and speak truth over their lives,",
    "That I may have pure sight to see myself and others as You see them,",
    "That I may have the grace to wonder at the gift of Your creation,",
    "That I may trust in Your goodness and trust in Your plan for my life,",
    "That I may come to know and accept that You alone can fulfill the deepest desires of my heart,",
]
chastity_opening = "\n".join(petition(call, response) for call, response in CHASTITY_OPENING)

page("/prayer/litany-of-chastity/", "Litany of Chastity", f"""<div class="intro"><h1>Litany of Chastity</h1></div>
<figure class="portrait">
  <img src="/assets/img/st_joseph.jpg" alt="Old print of St. Joseph in a blue and gold robe, holding white lilies, with one angel bringing a flower crown and another holding a church" width="726" height="926">
  <figcaption><a href="https://loc.getarchive.net/media/the-patriarch-sanct-joseph-our-all-holy-patron-saint-of-the-roman-catholic-85c552"><span>Henry Jerome Schile,</span> <span>The Patriarch Saint Joseph (1870)</span></a></figcaption>
</figure>
<div class="litany">
{chastity_opening}
{litany("Deliver me, Jesus.", CHASTITY_DELIVER)}
{litany("Please help me, Jesus.", CHASTITY_HELP)}
</div>
<div class="closing">
  <h2>Closing Prayer</h2>
  <p>Lord, Jesus Christ, you promise me that your yoke is easy and your burden is light. Help me to embrace the call to love in your image and, in doing so, to experience the freedom of being a child of God. I ask all of this through the intercession of the Immaculate Heart of Mary and the Chaste Heart of Joseph.</p>
  <p>Amen.</p>
</div>
<p class="source">Echo Community<br>Written by Adam Fuselier<br>To request physical copies, visit <a href="https://www.echocommunity.us/litany.html">litanyofchastity.com</a></p>""",
     crumbs=[("Prayer", "/#prayer"), ("Litanies", "/prayer/litanies/"), ("Litany of Chastity", "")])

# Text from https://ascensionpress.com/pages/litany-of-the-saints, with a few scanning errors corrected.
SAINTS_PRAY = [
    "Holy Mary,",
    "Holy Mother of God,",
    "Holy Virgin of virgins,",
    "Saint Michael,",
    "Saint Gabriel,",
    "Saint Raphael,",
    "All ye holy angels and archangels,",
    "All ye holy orders of blessed spirits,",
    "Saint John the Baptist,",
    "Saint Joseph,",
    "All ye holy patriarchs and prophets,",
    "Saint Peter,",
    "Saint Paul,",
    "Saint Andrew,",
    "Saint James,",
    "Saint John,",
    "Saint Thomas,",
    "Saint James,",
    "Saint Philip,",
    "Saint Bartholomew,",
    "Saint Matthew,",
    "Saint Simon,",
    "Saint Thaddeus,",
    "Saint Matthias,",
    "Saint Barnabas,",
    "Saint Luke,",
    "Saint Mark,",
    "All ye holy apostles and evangelists,",
    "All ye holy disciples of our Lord,",
    "All ye holy Innocents,",
    "Saint Stephen,",
    "Saint Lawrence,",
    "Saint Vincent,",
    "Saints Fabian and Sebastian,",
    "Saints John and Paul,",
    "Saints Cosmas and Damian,",
    "Saints Gervase and Protase,",
    "All ye holy martyrs,",
    "Saint Sylvester,",
    "Saint Gregory,",
    "Saint Ambrose,",
    "Saint Augustine,",
    "Saint Jerome,",
    "Saint Martin,",
    "Saint Nicolas,",
    "All ye holy bishops and confessors,",
    "All ye holy doctors,",
    "Saint Anthony,",
    "Saint Benedict,",
    "Saint Bernard,",
    "Saint Dominic,",
    "Saint Francis,",
    "All ye holy priests and levites,",
    "All ye holy monks and hermits,",
    "Saint Mary Magdalen,",
    "Saint Agatha,",
    "Saint Lucy,",
    "Saint Agnes,",
    "Saint Cecily,",
    "Saint Catherine,",
    "Saint Anastasia,",
    "All ye holy virgins and widows,",
]
SAINTS_DELIVER = [
    "From all evil,",
    "From all sin,",
    "From Thy wrath,",
    "From a sudden and unprovided death,",
    "From the snares of the devil,",
    "From anger, and hatred, and all ill will,",
    "From the spirit of fornication,",
    "From lightning and tempest,",
    "From the scourge of earthquake,",
    "From pestilence, famine and war,",
    "From everlasting death,",
    "Through the mystery of Thy holy Incarnation,",
    "Through Thy coming,",
    "Through Thy nativity,",
    "Through Thy baptism and holy fasting,",
    "Through Thy Cross and Passion,",
    "Through Thy death and burial,",
    "Through Thy holy Resurrection,",
    "Through Thine admirable Ascension,",
    "Through the coming of the Holy Spirit the Paraclete,",
    "In the day of judgment,",
]
SAINTS_HEAR = [
    "We sinners,",
    "That Thou wouldst spare us,",
    "That Thou wouldst pardon us,",
    "That Thou wouldst bring us to true penance,",
    "That Thou wouldst govern and preserve Thy holy Church,",
    "That Thou wouldst preserve our Apostolic Prelate, and all ecclesiastical orders in holy religion,",
    "That Thou wouldst humble the enemies of Thy holy Church,",
    "That Thou wouldst give peace and true concord to Christian kings and princes,",
    "That Thou wouldst grant peace and unity to all Christian people,",
    "That Thou wouldst bring back to the unity of the Church all those who have strayed away, and lead to the light of the Gospel all unbelievers,",
    "That Thou wouldst confirm and preserve us in Thy holy service,",
    "That Thou wouldst lift up our minds to heavenly desires,",
    "That Thou wouldst render eternal blessings to all our benefactors,",
    "That Thou wouldst deliver our souls, and the souls of our brethren, relations and benefactors, from eternal damnation,",
    "That Thou wouldst give and preserve the fruit of the earth,",
    "That Thou wouldst give eternal rest to all the faithful departed,",
    "That Thou wouldst graciously hear us,",
    "Son of God,",
]

page("/prayer/litany-of-the-saints/", "Litany of the Saints", f"""<div class="intro"><h1>Litany of the Saints</h1></div>
<figure class="portrait">
  <img src="/assets/img/ascension.jpg" alt="Old print of the Ascension: Jesus rises into the clouds with his arms open, angels around him and the disciples looking up from below" width="802" height="1100">
  <figcaption><a href="https://loc.getarchive.net/media/ascension-of-christ-die-himmelfahrt-christi"><span>Friedrich Wilhelm Wehle,</span> <span>Ascension of Christ (1884)</span></a></figcaption>
</figure>
<div class="litany">
{petition("Lord, have mercy on us.", "Christ have mercy on us.")}
{petition("Lord, have mercy on us. Christ, hear us,", "Christ, graciously hear us.")}
{petition("God, the Father of heaven,", "Have mercy on us.")}
{petition("God the Son, Redeemer of the world,", "Have mercy on us.")}
{petition("God, the Holy Spirit,", "Have mercy on us.")}
{petition("Holy Trinity, One God,", "Have mercy on us.")}
</div>
<div class="litany">
{litany("Pray for us.", SAINTS_PRAY)}
</div>
<div class="litany">
{petition("All ye holy men and women, Saints of God,", "Make intercession for us.")}
{petition("Be merciful,", "Spare us, O Lord.")}
{petition("Be merciful,", "Graciously hear us, O Lord.")}
</div>
<div class="litany">
{litany("O Lord, deliver us.", SAINTS_DELIVER)}
</div>
<div class="litany">
{litany("We beseech Thee, hear us.", SAINTS_HEAR)}
</div>
<div class="litany">
{petition("Lamb of God, Who takest away the sins of the world,", "Spare us, O Lord.")}
{petition("Lamb of God, Who takest away the sins of the world,", "Graciously hear us, O Lord.")}
{petition("Lamb of God, Who takest away the sins of the world,", "Have mercy on us.")}
</div>
<div class="litany">
{petition("Christ hear us.", "Christ, graciously hear us.")}
{petition("Lord, have mercy on us.", "Christ, have mercy on us.")}
{petition("Lord, have mercy on us.")}
</div>
<div class="litany">
<p class="petition"><span class="call">Our Father… <span class="rubric">(silently)</span></span></p>
{petition("And lead us not into temptation,", "But deliver us from evil. Amen.")}
</div>
<p class="source">Source: <a href="https://ascensionpress.com/pages/litany-of-the-saints">Ascension, Litany of the Saints</a></p>""",
     crumbs=[("Prayer", "/#prayer"), ("Litanies", "/prayer/litanies/"), ("Litany of the Saints", "")])

scripture_section = section("scripture", f"""<div class="intro">
  <h2>Scripture: God talking to us</h2>
  <p>Each day the whole Church reads several passages from Scripture together. The readings change day by day. If you attend Mass daily, you'll hear them all over the course of three years. Outside of the Mass, the practice of <em>lectio divina</em> ("divine reading") provides a way to connect with God through His Word.</p>
</div>
{photo_button("https://bible.usccb.org/daily-bible-reading", "daily_readings.jpg", "A medieval Latin missal page with a large blue letter Q and red headings", "0% 50%", "Today's Readings", "Scripture passages read by the whole Church each day", dark=True)}
<div class="tiles one centered">
  {tile("/scripture/lectio-divina/", "Lectio Divina")}
</div>""")

LECTIO_STEPS = [
    ("Lectio", "Read", "Read the passage slowly (often aloud) and notice a word or phrase that stands out."),
    ("Meditatio", "Reflect", "Re-read and chew on that word or phrase, connecting it to your memories, emotions, or the scene itself."),
    ("Oratio", "Respond", "Talk honestly to God about what surfaced—gratitude, requests, confession, or frustration."),
    ("Contemplatio", "Rest", "Let go of words and sit quietly in God's presence."),
]
lectio_steps = "\n".join(f"  <li><h2><em>{escape(latin)}</em> – {escape(english)}</h2><p>{escape(text, quote=False)}</p></li>" for latin, english, text in LECTIO_STEPS)

page("/scripture/lectio-divina/", "Lectio Divina", f"""<div class="intro"><h1>Lectio Divina</h1></div>
<figure class="portrait">
  <img src="/assets/img/st_dominic.jpg" alt="Painting of St. Dominic seated in a white robe and dark cloak, reading an open book with his hand to his chin" width="694" height="960">
  <figcaption><a href="https://commons.wikimedia.org/wiki/File:Saint_Dominic_(Detail_from_The_Mocking_of_Christ).jpg"><span>Fra Angelico,</span> <span>St. Dominic (1441)</span></a></figcaption>
</figure>
<div class="intro">
  <p>Lectio divina is an ancient practice of reading Scripture slowly, meditatively, and personally to listen for and respond to God. Rather than analyzing a passage like an academic study, it treats Scripture as a living conversation.</p>
</div>
<ol class="steps">
{lectio_steps}
</ol>""",
     crumbs=[("Scripture", "/#scripture"), ("Lectio Divina", "")])

# \u00a0 is a space that never breaks across lines, so "St." stays with the name after it.
SHRINE_NAME = "National Shrine of\u00a0St.\u00a0Francis of\u00a0Assisi"
JARLATH_NAME = "St.\u00a0Jarlath Parish"
# On phones this breaks into two lines after "or".
BECOMING_TITLE = "Becoming\u00a0Catholic\u00a0or Returning to\u00a0the\u00a0Church"
mass_section = section("mass", f"""<div class="intro"><h2>Join Us for Mass</h2></div>
{saint_button("church shrine", "https://shrinesf.org/", "sf_shrine_inside.jpg",
              "Inside the National Shrine of St. Francis of Assisi: pews, tall columns and a vaulted ceiling leading to the altar",
              SHRINE_NAME, "San Francisco, CA")}
{saint_button("church jarlath", "https://saintjarlath.org/", "st_jarlath_nave.jpg",
              "Mass at St. Jarlath Church: a candlelit altar with a crucifix under a stone arch, with green and white banners along the walls",
              JARLATH_NAME, "Oakland, CA")}
<div class="tiles one centered">
  {tile("/becoming-catholic/", BECOMING_TITLE)}
</div>""")

page("/becoming-catholic/", "Becoming Catholic or Returning to the Church", """<div class="intro">
  <h1><span class="keep">Becoming Catholic or</span> <span class="keep">Returning to the Church</span></h1>
  <p>At Mass we partake of the Body and Blood of Jesus, truly present in the Eucharist. If you aren't Catholic, or have been away from the Church for a while, you are welcome to join us in worship and prayer anytime.</p>
  <p>Communion is ordinarily only for practicing Catholics, but you can remain in your seat and pray, or in many parishes come forward with your arms crossed for a blessing.</p>
  <p>If you would like to become Catholic, or return to the faith, reach out to any Catholic church or priest. You can find the nearest church to you with the online tool <a href="https://masstimes.org/">Mass Times</a>. For many returning Catholics the first step is simply going to Confession.</p>
  <p>If you don't hear back or have other questions, you can also contact your local diocese, such as <a href="https://sfarch.org/">The Archdiocese of San Francisco</a> or <a href="https://www.oakdiocese.org/">The Diocese of Oakland</a>.</p>
</div>""",
     crumbs=[("Mass", "/#mass"), (BECOMING_TITLE, "")])

other_section = section("other-resources", f"""<div class="intro"><h2>Other Resources</h2></div>
<div class="tiles one centered">
  {tile("https://masstimes.org/", "Mass Times", "Find Catholic churches, Mass and Confession times worldwide")}
  {tile("https://hallow.com/", "The Hallow App", "Tons of top-notch Catholic content if you want more")}
</div>""")

# The welcome page is one long scroll: the welcome, then each section in this order.
page("/", "Welcome", f"""<img class="photo" src="/assets/img/friars.jpg" alt="Three Capuchin friars walking down a San Francisco sidewalk" width="1072" height="852">
<div class="intro">
  <h1>Welcome</h1>
  <p>We are the Capuchin Family Kitchen, a ministry of the <a href="https://shrinesf.org/">National Shrine of St. Francis of Assisi</a>. This website is a collection of spiritual resources available for all.</p>
</div>
{prayer_section}
{scripture_section}
{saints_section}
{mass_section}
{other_section}""")


def resource_pages():
    """The set-aside San Francisco and Oakland pages."""
    page("/resources/", "Welcome", f"""<img class="photo" src="/assets/img/friars.jpg" alt="Three Capuchin friars walking down a San Francisco sidewalk" width="1072" height="852">
<div class="intro">
  <h1>Welcome</h1>
  <p>We are the Capuchin Family Kitchen, a ministry of the <a href="https://shrinesf.org/">National Shrine of St. Francis of Assisi</a>.</p>
  <p>This website contains information about resources to meet basic needs in the San Francisco Bay Area.</p>
</div>
<div class="tiles two">
  {tile("/resources/sf/", "San Francisco", "Spiritual Care · Recovery")}
  {tile("/resources/oak/", "Oakland", "Resources coming soon")}
</div>""")

    page("/resources/sf/", "Free Resources in San Francisco", f"""<div class="intro"><h1>Free Resources in San&nbsp;Francisco</h1></div>
<div class="tiles two">
  {tile("/resources/spiritual-care/", "Spiritual Care")}
  {tile("/resources/recovery/", "Recovery")}
</div>
{photo_button("https://shrinesf.org/", "sf_shrine.jpg", "The white Gothic towers of the National Shrine of St. Francis of Assisi in San Francisco", "50% 30%", "Join us for Mass", "National Shrine of St. Francis of Assisi · San Francisco, CA")}""",
         crumbs=[("Resources", "/resources/"), ("San Francisco", "")])

    page("/resources/oak/", "Free Resources in Oakland", f"""<div class="intro"><h1>Free Resources in Oakland</h1></div>
<div class="soon">
  <h2>Resources coming soon</h2>
  <p>Resources for Oakland will appear here.</p>
  <a href="/resources/sf/">See San Francisco resources →</a>
</div>
{photo_button("https://saintjarlath.org/", "st_jarlath.jpg", "The brick facade of St. Jarlath Church in Oakland", "35% 45%", "Join us for Mass", "St. Jarlath Parish · Oakland, CA")}""",
         crumbs=[("Resources", "/resources/"), ("Oakland", "")])

    # Placeholder until the Spiritual Care content is decided.
    page("/resources/spiritual-care/", "Spiritual Care in San Francisco", """<div class="intro">
  <h1>Spiritual Care</h1>
</div>
<div class="soon">
  <h2>Coming soon</h2>
  <p>Information about spiritual care in San Francisco will appear here.</p>
</div>
<a class="back" href="/resources/sf/">← Back to San Francisco</a>""",
         crumbs=[("Resources", "/resources/"), ("San Francisco", "/resources/sf/"), ("Spiritual Care", "")])

    # Resource listing pages: (slug, title, number of placeholder cards)
    LISTINGS = [("recovery", "Recovery", 5)]

    # Not published for now. To bring one back, move it into LISTINGS and add its
    # tile to the San Francisco page above.
    UNPUBLISHED_LISTINGS = [("housing", "Housing", 3), ("meals", "Meals", 7)]

    for slug, title, count in LISTINGS:
        items = "\n".join(resource(i, title) for i in range(1, count + 1))
        page(f"/resources/{slug}/", f"{title} in San Francisco", f"""<div class="intro">
  <h1>{title}</h1>
</div>
<ul class="listing">
{items}
</ul>
<a class="back" href="/resources/sf/">← Back to San Francisco</a>""",
             crumbs=[("Resources", "/resources/"), ("San Francisco", "/resources/sf/"), (title, "")])


def resources_redirect():
    """Send /resources/ (and the /r shortcut, which points there) to the home page."""
    out = ROOT / "resources" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Capuchin Family Kitchen</title>
<meta http-equiv="refresh" content="0; url=/">
<link rel="canonical" href="/">
<script>location.replace("/");</script>
</head>
<body><p><a href="/">Continue to the Capuchin Family Kitchen</a></p></body>
</html>
""")
    print("wrote resources/index.html (redirect)")


if PUBLISH_RESOURCES:
    resource_pages()
else:
    resources_redirect()
