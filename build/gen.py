"""Builds the Vantage static site. Usage: python3 gen.py OUTPUT_DIR"""
import os, sys, json, re
from urllib.parse import quote

OUT = sys.argv[1]
SITE = "Vantage Private Intelligence"

# ---- Contact details: edit here and rebuild ----
EMAIL = "info@usevantage.com"
PHONE = "+16503365348"          # calls and text messages
PHONE_SHOW = "+1 (650) 336-5348"
WHATSAPP = "14809398975"        # digits only, used for wa.me links
WHATSAPP_SHOW = "+1 (480) 939-8975"
WA_TEXT = "Hello%20Vantage%2C%20I%20would%20like%20to%20request%20a%20confidential%20consultation."
WA_URL = f"https://wa.me/{WHATSAPP}?text={WA_TEXT}"

ARR = '<svg class="arrow" viewBox="0 0 18 10" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M0 5h17M12.5 .5 17 5l-4.5 4.5"/></svg>'
LOCK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="4" y="10.5" width="16" height="10.5" rx="1"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5"/></svg>'

LOGO_W, LOGO_H = 926, 146

def cur(page, href):
    return ' aria-current="page"' if page == href else ""

def header(page):
    links = [("services.html", "Services"), ("personal-investigations.html", "Personal"),
             ("corporate-investigations.html", "Corporate"), ("approach.html", "Approach"),
             ("about.html", "About"), ("faq.html", "FAQs"), ("contact.html", "Contact")]
    nav = "\n      ".join(f'<a href="{h}"{cur(page,h)}>{t}</a>' for h, t in links)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="index.html" aria-label="Vantage Private Intelligence and Investigations, home"><img src="assets/brand/logo-navy.png" alt="Vantage Private Intelligence and Investigations" width="{LOGO_W}" height="{LOGO_H}"></a>
    <button class="burger" type="button" aria-controls="site-nav" aria-expanded="false" aria-label="Menu"><span></span><span></span></button>
    <nav class="nav" id="site-nav" aria-label="Main">
      {nav}
      <a class="btn" href="contact.html">Request a consultation</a>
    </nav>
  </div>
</header>'''

FOOTER = f'''<footer class="site-footer">
  <div class="wrap">
    <div class="grid top">
      <div class="f-brand">
        <a href="index.html" aria-label="Vantage, home"><img src="assets/brand/logo-white.png" alt="Vantage Private Intelligence and Investigations" width="{LOGO_W}" height="{LOGO_H}" loading="lazy"></a>
        <p class="tag">The truth is worth finding.</p>
      </div>
      <div class="f-col">
        <h4>Services</h4>
        <ul>
          <li><a href="personal-investigations.html">Personal investigations</a></li>
          <li><a href="corporate-investigations.html">Corporate investigations</a></li>
          <li><a href="services.html#background-verification">Background verification</a></li>
          <li><a href="services.html#surveillance">Surveillance and observation</a></li>
          <li><a href="services.html#due-diligence">Due diligence</a></li>
          <li><a href="services.html#missing-persons">Missing persons enquiries</a></li>
        </ul>
      </div>
      <div class="f-col">
        <h4>Vantage</h4>
        <ul>
          <li><a href="about.html">About us</a></li>
          <li><a href="approach.html">Our approach</a></li>
          <li><a href="faq.html">FAQs</a></li>
          <li><a href="privacy.html">Privacy policy</a></li>
        </ul>
      </div>
      <div class="f-col">
        <h4>Contact</h4>
        <ul>
          <li><a class="ci" href="mailto:{EMAIL}"><i class="fa-regular fa-envelope fa-fw" aria-hidden="true"></i>{EMAIL}</a></li>
          <li><a class="ci" href="tel:{PHONE}"><i class="fa-solid fa-phone fa-fw" aria-hidden="true"></i>{PHONE_SHOW}</a></li>
          <li><a class="ci" href="sms:{PHONE}"><i class="fa-regular fa-comment fa-fw" aria-hidden="true"></i>Send a text</a></li>
          <li><a class="ci" href="{WA_URL}" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp fa-fw" aria-hidden="true"></i>{WHATSAPP_SHOW}</a></li>
          <li><a href="contact.html">Confidential enquiry</a></li>
        </ul>
      </div>
    </div>
    <div class="bottom">
      <span>&copy; <span id="year">2026</span> Vantage Private Intelligence and Investigations</span>
      <span>Confidentiality is our standard.</span>
    </div>
  </div>
</footer>
<a class="wa" href="{WA_URL}" target="_blank" rel="noopener" aria-label="Message Vantage on WhatsApp"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i></a>
<script src="assets/vendor/bootstrap/js/bootstrap.bundle.min.js" defer></script>
<script src="assets/js/site.js" defer></script>'''

SITE_URL = os.environ.get("SITE_URL", "https://usevantage.com/")
ORG_ID = SITE_URL + "#organization"
SEO = {
  "index.html": ("Vantage Private Intelligence | Private Investigators in Nigeria", "Home"),
  "about.html": ("About Vantage | Private Intelligence & Investigation Consultancy", "About Us"),
  "services.html": ("Private Investigation Services in Nigeria | Vantage", "Our Services"),
  "personal-investigations.html": ("Personal Investigations & Background Checks | Vantage", "Personal Investigations"),
  "corporate-investigations.html": ("Corporate Investigations, Fraud & Due Diligence | Vantage", "Corporate Investigations"),
  "approach.html": ("How a Private Investigation Works | Vantage Approach", "Our Approach"),
  "faq.html": ("Private Investigator FAQs: Cost, Confidentiality, Timelines | Vantage", "FAQs"),
  "contact.html": ("Contact a Private Investigator Confidentially | Vantage", "Contact Us"),
  "privacy.html": ("Privacy Policy | Vantage Private Intelligence", "Privacy Policy"),
  "404.html": ("Page Not Found | Vantage Private Intelligence", "Page not found"),
}
PAGE_TYPE = {"about.html": "AboutPage", "contact.html": "ContactPage", "faq.html": "FAQPage"}
SERVICE_LIST = [
  ("Personal Investigations", "personal-investigations.html", "Discreet, lawful investigative assistance for individuals dealing with sensitive personal circumstances and unresolved questions."),
  ("Corporate Investigations", "corporate-investigations.html", "Investigative support for organisations facing suspected misconduct, internal fraud, workplace incidents and third-party risk."),
  ("Background Verification", "services.html#background-verification", "Verification of identities, employment history, educational credentials, professional references and lawfully accessible public records."),
  ("Surveillance and Observation", "services.html#surveillance", "Structured, legally authorised observation assignments to establish facts and document relevant activity."),
  ("Due Diligence and Intelligence", "services.html#due-diligence", "Business background research, relationship mapping and pre-transaction verification before partnerships and deals."),
  ("Missing Persons Enquiries", "services.html#missing-persons", "Responsible assistance with locating individuals through lawful records research and review of available leads."),
]

def org_ld():
    return {
      "@type": ["ProfessionalService", "Organization"], "@id": ORG_ID,
      "name": "Vantage Private Intelligence", "legalName": "Vantage Private Intelligence and Investigations",
      "alternateName": ["Vantage", "Vantage Private Intelligence and Investigations", "Vantage PI"],
      "slogan": "The truth is worth finding.",
      "description": "Private investigation and intelligence consultancy providing discreet, lawful investigative services to individuals, families, legal professionals and organisations.",
      "url": SITE_URL, "logo": SITE_URL + "assets/brand/favicon-512.png", "image": SITE_URL + "assets/img/01-hero-architecture.jpg",
      "email": EMAIL, "telephone": PHONE, "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": PHONE, "email": EMAIL}, {"@type": "ContactPoint", "contactType": "WhatsApp", "telephone": "+" + WHATSAPP, "url": "https://wa.me/" + WHATSAPP}], "areaServed": {"@type": "Country", "name": "Nigeria"},
      "knowsAbout": ["Private investigation", "Background verification", "Corporate investigations", "Fraud enquiries", "Due diligence", "Surveillance and observation", "Missing persons enquiries", "Corporate intelligence"],
      "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Investigative services", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "url": SITE_URL + u, "description": d}} for n, u, d in SERVICE_LIST]},
    }

def ld_for(page, title, desc, faqs):
    url = SITE_URL + ("" if page == "index.html" else page)
    graph = [org_ld()]
    if True:
        graph.append({"@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL, "name": "Vantage Private Intelligence", "publisher": {"@id": ORG_ID}, "inLanguage": "en-GB"})
    wp = {"@type": PAGE_TYPE.get(page, "WebPage"), "@id": url + "#webpage", "url": url, "name": title, "description": desc,
          "isPartOf": {"@id": SITE_URL + "#website"}, "about": {"@id": ORG_ID}, "inLanguage": "en-GB",
          "primaryImageOfPage": SITE_URL + "assets/img/01-hero-architecture.jpg"}
    if page != "index.html":
        wp["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL},
            {"@type": "ListItem", "position": 2, "name": SEO[page][1], "item": url}]}
    if faqs:
        wp["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faqs]
        if wp["@type"] != "FAQPage":
            wp["@type"] = [wp["@type"], "FAQPage"]
    graph.append(wp)
    if page in ("personal-investigations.html", "corporate-investigations.html"):
        n, u, d = [s for s in SERVICE_LIST if s[1] == page][0]
        graph.append({"@type": "Service", "name": n, "serviceType": n, "description": d, "url": url, "provider": {"@id": ORG_ID}, "areaServed": {"@type": "Country", "name": "Nigeria"}})
    if page == "services.html":
        graph.append({"@type": "ItemList", "name": "Vantage investigative services", "itemListElement": [
            {"@type": "ListItem", "position": i, "item": {"@type": "Service", "name": n, "url": SITE_URL + u, "description": d, "provider": {"@id": ORG_ID}}} for i, (n, u, d) in enumerate(SERVICE_LIST, 1)]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")

DESC = {
  "index.html": "Vantage Private Intelligence: discreet, lawful private investigations in Nigeria for individuals, families and businesses. Request a confidential consultation.",
  "about.html": "Vantage is a private intelligence and investigation consultancy built on confidentiality, integrity and evidence-led, lawful methods. Learn how we work.",
  "services.html": "Personal and corporate investigations, background verification, surveillance, due diligence and missing persons enquiries in Nigeria. Lawful and discreet.",
  "personal-investigations.html": "Discreet personal investigations: background checks, identity and information verification and sensitive personal enquiries. Lawful and confidential.",
  "corporate-investigations.html": "Corporate investigations for employee misconduct, internal fraud, workplace incidents and vendor or partner due diligence. Objective, lawful reporting.",
  "approach.html": "How a Vantage private investigation works: five stages from understanding your situation to objective reporting, with scope and cost agreed first.",
  "faq.html": "Answers on private investigator cost, confidentiality, timelines, anonymous enquiries and working outside Nigeria, from Vantage Private Intelligence.",
  "contact.html": "Contact Vantage Private Intelligence for a confidential consultation with a private investigator. Share a short outline; no obligation to proceed.",
  "privacy.html": "How Vantage Private Intelligence collects, uses, protects and retains personal information under the Nigeria Data Protection Act 2023.",
}

def layout(page, title, desc, body, search=None, faqs=None):
    full = SEO[page][0]
    desc = DESC.get(page, desc)
    url = SITE_URL + ("" if page == "index.html" else page)
    s = f'\n<meta name="claude:search" content="{search}">' if search else ""
    robots = "noindex, follow" if page == "404.html" else "index, follow, max-image-preview:large, max-snippet:-1"
    canon = "" if page == "404.html" else f'\n<link rel="canonical" href="{url}">'
    preload = '\n<link rel="preload" as="image" href="assets/img/01-hero-architecture.jpg" fetchpriority="high">' if page == "index.html" else ""
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>{s}
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">{canon}
<meta name="theme-color" content="#101A29">
<meta name="author" content="Vantage Private Intelligence">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Vantage Private Intelligence">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{full}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE_URL}assets/img/og-card.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Vantage Private Intelligence. The truth is worth finding.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{full}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{SITE_URL}assets/img/og-card.jpg">
<link rel="icon" href="assets/brand/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="assets/brand/favicon-32.png">
<link rel="apple-touch-icon" href="assets/brand/favicon-180.png">
<link rel="manifest" href="site.webmanifest">
<link rel="sitemap" type="application/xml" href="sitemap.xml">
<link rel="alternate" type="text/plain" title="LLM summary" href="llms.txt">{preload}
<link rel="stylesheet" href="assets/vendor/bootstrap/css/bootstrap.min.css">
<link rel="stylesheet" href="assets/vendor/fontawesome/css/all.min.css">
<link rel="stylesheet" href="assets/css/fonts.css">
<link rel="stylesheet" href="assets/css/site.css">
<script type="application/ld+json">{ld_for(page, full, desc, faqs)}</script>
</head>
<body>
{header(page)}
<main id="main">
{body}
</main>
{FOOTER}
</body>
</html>
'''

def qa_section(faqs, title="Quick answers"):
    rows = "".join(f'<li><h3>{q}</h3><p>{a}</p></li>' for q, a in faqs)
    return f'''<section class="sec qa-sec">
  <div class="wrap">
    {head(title, "Questions people ask us.")}
    <div class="grid"><ul class="qa">{rows}</ul></div>
  </div>
</section>'''

def crumbs(name):
    return f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span></nav>'

def page_head(label, h1, lead, extra=""):
    return f'''<section class="page-head">
  <div class="wrap grid">
    <p class="label">{label}</p>
    <h1>{h1}</h1>
    <div class="lead">{lead}</div>
    {extra}
  </div>
</section>'''

def plate(img, alt, cls=""):
    return f'<figure class="plate {cls}"><img src="assets/img/{img}" alt="{alt}" width="1920" height="1080"></figure>'

def head(label, h2, intro=""):
    i = f'<p class="intro">{intro}</p>' if intro else ""
    return f'<div class="grid head"><p class="label">{label}</p><h2>{h2}</h2>{i}</div>'

def close(h2, lead, btn="Request a confidential consultation", href="contact.html", cls="black"):
    steps = [("Share a short outline", "Use the enquiry form or email. Share only what you are comfortable with."),
             ("We assess it in confidence", "We confirm whether the matter is appropriate and lawful for us to take on."),
             ("Agree the way forward", "Scope, timelines and costs are set out before any work begins.")]
    st = "".join(f'<li><span class="k">Step {i}</span><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(steps, 1))
    return f'''<section class="close">
  <img class="close-img" src="assets/img/09-private-corridor.jpg" alt="" loading="lazy" width="1920" height="1080">
  <div class="wrap grid">
    <div class="close-main">
      <p class="label">Confidential consultation</p>
      <h2>{h2}</h2>
      <p class="lead">{lead}</p>
      <div class="actions"><a class="btn" href="{href}">{btn} {ARR}</a><a class="btn btn-line" href="mailto:{EMAIL}">Email us</a></div>
      <p class="close-note">{LOCK} Discretion. Intelligence. Evidence.</p>
    </div>
    <div class="close-panel">
      <p class="label">What happens next</p>
      <ol>{st}</ol>
    </div>
  </div>
  <div class="close-mark" aria-hidden="true"><span>VANTAGE</span><span>VANTAGE</span></div>
</section>'''

def lst(items):
    return '<ul class="list">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

TYPES = {
    "personal": "Personal investigation", "corporate": "Corporate investigation",
    "background-verification": "Background verification", "surveillance": "Surveillance and observation",
    "due-diligence": "Due diligence and intelligence", "missing-persons": "Missing persons enquiry",
}

SERVICES = [
    ("Personal Investigations", "Discreet investigative assistance for individuals dealing with sensitive personal circumstances and unresolved questions.", "personal-investigations.html"),
    ("Corporate Investigations", "Helping businesses understand potential misconduct, internal concerns, fraud indicators and other organisational risks.", "corporate-investigations.html"),
    ("Background Verification", "Responsible verification of relevant identities, professional histories, credentials and available records.", "services.html#background-verification"),
    ("Surveillance and Observation", "Lawful, authorised observation assignments designed to establish facts and document relevant activities.", "services.html#surveillance"),
    ("Due Diligence", "Research and verification support before important business relationships, partnerships and transactions.", "services.html#due-diligence"),
    ("Missing Persons Enquiries", "Assistance with locating individuals through lawful, ethical investigative methods and appropriate information channels.", "services.html#missing-persons"),
]


PAGE_FAQS = {
  "index.html": [
    ("What does Vantage Private Intelligence do?", "Vantage is a private investigation and intelligence consultancy. We provide discreet, lawful investigative services, including personal and corporate investigations, background verification, surveillance and observation, due diligence and missing persons enquiries."),
    ("Who does Vantage work with?", "Individuals, families, legal professionals and organisations who need to establish facts, address uncertainty or verify information before making an important decision."),
    ("How do I start a confidential enquiry?", 'Send a short outline through the <a href="contact.html">contact page</a> or by email. We assess the matter in confidence and confirm whether it is appropriate and lawful for us to take on before any work begins.'),
  ],
  "about.html": [
    ("What is Vantage Private Intelligence?", "A professional investigation and intelligence consultancy that helps individuals and organisations navigate uncertainty through structured, discreet and responsible investigative services."),
    ("What principles guide Vantage?", "Confidentiality, integrity, precision, professionalism, accountability and discretion. Every investigation has a clear objective, respects privacy and applicable law, and ends in objective reporting."),
  ],
  "services.html": [
    ("What services does a private investigator at Vantage offer?", "Personal investigations, corporate investigations, background verification, surveillance and observation, due diligence and intelligence, and missing persons enquiries. Every request is subject to case assessment, legal restrictions and authorisation."),
    ("What will Vantage not do?", "We do not undertake work involving unlawful access, harassment, stalking or privacy violations, and we do not guarantee a particular outcome."),
    ("How do I know which service I need?", 'You do not need to know in advance. Describe your situation through the <a href="contact.html">contact page</a> and we will recommend an appropriate, lawful course of action.'),
  ],
  "personal-investigations.html": [
    ("What is a personal investigation?", "A discreet, lawful enquiry carried out for an individual or family to establish facts about a sensitive personal matter, such as verifying someone&rsquo;s background, identity or information they have provided."),
    ("Is a personal investigation legal?", "It must be. We assess every request first and only proceed with work that is appropriate and lawful. Identity and authorisation checks may be required before certain services are accepted."),
    ("What should I share in my first message?", "A short outline of your concern is enough. Please do not send evidence or identity documents with an initial enquiry; if documents are needed, we arrange a secure process."),
  ],
  "corporate-investigations.html": [
    ("What is a corporate investigation?", "A structured fact-finding exercise for an organisation, used to understand suspected employee misconduct, internal fraud, workplace incidents or risks connected with vendors and business partners."),
    ("When should a business commission a corporate investigation?", "When inconsistencies, suspected misconduct or unusual activity arise, or before entering an important partnership or transaction, so that decisions rest on reliable information."),
    ("What does the organisation receive at the end?", "Relevant findings, communicated in a clear, objective and professional report or another deliverable agreed at the start."),
  ],
  "approach.html": [
    ("How does a private investigation with Vantage work?", "In five stages: understanding the situation, defining the objective, planning the investigation, conducting it with lawful methods once authorised, and reporting relevant findings."),
    ("Are scope and cost agreed before work starts?", "Yes. The proposed approach, scope, timelines and costs are outlined during planning, and the investigation proceeds only once it is authorised and agreed."),
  ],
}

pages = {}

# ================= HOME =================
index_list = "".join(f'<li><a href="{h}"><h3>{t}</h3><p>{d}</p><span class="go">{ARR}</span></a></li>' for t, d, h in SERVICES)
why = [
    ("Discretion at every stage", "Sensitive enquiries are treated with care and confidentiality."),
    ("Evidence-led thinking", "We prioritise verifiable information over speculation."),
    ("Structured investigations", "Every engagement follows a defined investigative approach."),
    ("Client-focused communication", "You receive appropriate updates and clear communication."),
    ("Responsible methods", "Our work respects applicable laws, privacy and individual rights."),
]
why_rows = "".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in why)
steps = [
    ("Initial consultation", "Tell us about your concerns through a confidential initial enquiry."),
    ("Case assessment", "We assess your requirements, objectives, available information and the appropriate investigative options."),
    ("Investigation", "Where accepted and legally permissible, we undertake the agreed investigative work."),
    ("Findings and reporting", "We communicate relevant findings through an appropriate report or agreed deliverable."),
]
steps_html = "".join(f'<li><span class="k">Step {i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(steps, 1))

pages["index.html"] = ("Home", "Discreet private investigation and intelligence services for individuals, families and organisations seeking clarity, reliable information and factual answers.", f'''
<section class="hero">
  <img class="hero-img" src="assets/img/01-hero-architecture.jpg" alt="" width="1920" height="1080" fetchpriority="high">
  <div class="wrap grid">
    <p class="label">Private intelligence. Professional investigations.</p>
    <h1>When the truth matters, leave nothing to assumption.</h1>
    <div class="lead"><p>Vantage Private Intelligence provides discreet investigative and intelligence services to individuals, families and organisations seeking clarity, reliable information and factual answers.</p></div>
    <div class="actions"><a class="btn" href="contact.html">Request a confidential consultation {ARR}</a><a class="btn btn-line" href="services.html">Explore our services</a></div>
    <div class="hero-foot">
      <span>Discretion</span><span>Intelligence</span><span>Evidence</span><span class="trust">{LOCK} Your enquiry is handled with discretion. Your privacy matters.</span>
    </div>
  </div>
</section>
<div class="ticker" aria-hidden="true"><div class="track">{"".join(f"<span>{w}</span>" for w in ["Confidentiality","Integrity","Precision","Professionalism","Accountability","Discretion"]*4)}</div></div>

<section class="sec">
  <div class="wrap">
    {head("Introduction", "Clarity begins with the right information.")}
    <div class="grid">
      <div class="cols">
        <p>Not every situation is as straightforward as it appears. Unanswered questions, conflicting information and uncertain circumstances can make important decisions difficult.</p>
        <p>At Vantage, we approach sensitive situations through structured investigation, careful information gathering and objective analysis. Whether you&rsquo;re navigating a personal concern, a complex business situation or an important decision, we help you understand the facts.</p>
      </div>
      <p class="pull">We don&rsquo;t deal in assumptions. We focus on facts.</p>
      <p class="after"><a class="link" href="about.html">Discover Vantage</a></p>
    </div>
  </div>
</section>

<section class="sec tint">
  <div class="wrap">
    {head("Services", "Investigative services built around the questions that matter.")}
    <ul class="index">{index_list}</ul>
    <p style="margin-top:40px"><a class="link" href="services.html">View all services</a></p>
  </div>
</section>

<section class="sec dark">
  <div class="wrap">
    {head("Why Vantage", "A more considered approach to investigation.")}
    <div class="grid"><ul class="rows">{why_rows.replace("<li><h3>", '<li><span class="k"></span><h3>')}</ul></div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Our process", "From uncertainty to informed decisions.")}
    <div class="grid"><ol class="steps">{steps_html}</ol></div>
    <p style="margin-top:56px"><a class="link" href="approach.html">Read about our approach</a></p>
  </div>
</section>

<section class="sec tint">
  <div class="wrap">
    <div class="split">
      <figure class="ph"><img src="assets/img/05-confidential-records.jpg" alt="A leather folio and papers on a dark desk" loading="lazy" width="1920" height="1440"></figure>
      <div class="tx">
        <p class="label">Confidentiality</p>
        <h2>Your privacy is not an afterthought.</h2>
        <p class="muted">We understand that approaching a private investigation agency can involve deeply personal or commercially sensitive circumstances.</p>
        <p class="muted">That&rsquo;s why confidentiality informs how we receive enquiries, assess cases, communicate with clients and handle information. Every engagement is approached with discretion and respect.</p>
      </div>
    </div>
  </div>
</section>

{close("You don&rsquo;t have to navigate uncertainty alone.", "If something requires closer attention, a professional conversation may be the right place to start. Speak with our team about your concerns and the investigative support you require.")}
''', "A multi-page website for a private investigation and intelligence consultancy. Navy, black and white editorial design with large serif headings, full-width photography, a services index, an FAQ and a confidential enquiry form. Similar to a law firm or private bank website.")

# ================= ABOUT =================
values = [("Confidentiality", "Protecting client information."), ("Integrity", "Working with honesty and objectivity."),
          ("Precision", "Paying attention to relevant details."), ("Professionalism", "Maintaining high standards."),
          ("Accountability", "Responsible investigative practices."), ("Discretion", "Handling sensitive matters carefully.")]
values_html = "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in values)
pages["about.html"] = ("About Us", "Vantage Private Intelligence is a professional investigation and intelligence consultancy helping individuals and organisations navigate uncertainty through structured, discreet and responsible investigation.",
page_head("About Vantage", "Intelligence with purpose. Investigations with integrity.", "<p>Vantage Private Intelligence is a professional investigation and intelligence consultancy established to help individuals and organisations navigate uncertainty through structured, discreet and responsible investigative services.</p>")
+ plate("02-consultation-office.jpg", "A quiet consultation room with leather chairs") + f'''
<section class="sec">
  <div class="wrap">
    {head("Who we are", "Helping clients approach difficult situations with greater clarity.")}
    <div class="grid">
      <div class="cols">
        <p>We recognise that the need for answers often arises during complicated circumstances. A business may need to establish the facts surrounding a suspected internal incident. An individual may need clarity concerning a sensitive personal matter. An organisation may need to verify information before making an important decision.</p>
        <p>We help individuals, families, legal professionals and organisations establish facts, address uncertainty and make informed decisions. Every assignment is approached with discretion, objectivity and a commitment to responsible intelligence gathering.</p>
      </div>
      <p class="pull">Important decisions deserve reliable information.</p>
    </div>
  </div>
</section>

<section class="sec dark">
  <div class="wrap grid">
    <div class="pair">
      <div><span class="k">Our mission</span><p>To provide professional investigative and intelligence services that help clients uncover facts, understand complex situations and move forward with confidence.</p></div>
      <div><span class="k">Our vision</span><p>To become a trusted private investigation and intelligence agency recognised for integrity, professionalism, discretion and investigative excellence.</p></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    {head("Our philosophy", "Good investigations begin with good questions.")}
    <div class="grid">
      <div class="cols">
        <div>
          <p>Every case deserves careful consideration, objective thinking and a clear understanding of its purpose.</p>
          <p>We do not encourage unnecessary intrusion, speculation or irresponsible information gathering. We believe in investigating responsibly, documenting relevant findings and helping clients make informed decisions.</p>
        </div>
        <div>
          <p class="small muted" style="margin-bottom:12px">What sets our approach apart</p>
          {lst(["Clear investigative objectives", "Respect for privacy and applicable law", "Structured information gathering", "Objective reporting", "Professional client communication"])}
        </div>
      </div>
    </div>
  </div>
</section>

<section class="sec tint">
  <div class="wrap">
    {head("Core values", "The standards behind every engagement.")}
    <div class="grid"><ul class="values">{values_html}</ul></div>
  </div>
</section>
''' + close("Start with a confidential conversation.", "Tell us what you need to understand. We will tell you honestly whether, and how, we can help."))

# ================= SERVICES =================
svc = [
    ("personal", "Personal Investigations", "For individuals seeking answers to sensitive personal concerns.",
     ["Personal background verification", "Identity and information verification", "Investigation of reported misconduct", "Document and information verification", "Other lawful personal enquiries"], "personal-investigations.html"),
    ("corporate", "Corporate Investigations", "For businesses seeking to understand internal concerns and protect organisational interests.",
     ["Suspected employee misconduct", "Internal fraud enquiries", "Corporate intelligence", "Business relationship verification", "Workplace incident investigations", "Vendor and partner due diligence"], "corporate-investigations.html"),
    ("background-verification", "Background Verification", "Information verification for individuals and organisations.",
     ["Identity verification", "Employment history verification", "Educational credential verification", "Professional reference checks", "Public-record research where lawfully accessible"], None),
    ("surveillance", "Surveillance and Observation", "Structured observation assignments where legally authorised.",
     ["Relevant activity documentation", "Incident observation", "Location-based observation where lawful", "Evidence documentation"], None),
    ("due-diligence", "Due Diligence and Intelligence", "Helping clients understand who they are doing business with.",
     ["Business background research", "Corporate relationship mapping", "Publicly available business information", "Risk indicators", "Pre-transaction verification"], None),
    ("missing-persons", "Missing Persons Enquiries", "Responsible assistance with locating individuals.",
     ["Information assessment", "Lawful records research", "Review of available leads", "Appropriate referrals and coordination"], None),
]
svc_html = ""
for sid, t, f, items, link in svc:
    a = f'<a class="link" href="{link}">Read more</a>' if link else f'<a class="link" href="contact.html?type={quote(TYPES[sid])}">Enquire about this service</a>'
    svc_html += f'''<article class="svc" id="{sid}">
      <div class="svc-main"><h2>{t}</h2><p>{f}</p>{a}</div>
      <div class="svc-list"><p class="small muted" style="margin-bottom:12px">Areas of support</p>{lst(items)}</div>
    </article>'''
pages["services.html"] = ("Our Services", "Personal and corporate investigations, background verification, surveillance and observation, due diligence and missing persons enquiries.",
page_head("What we do", "Professional investigative support for complex situations.", "<p>Whether your concern is personal, corporate or informational, our services are designed to help establish facts and provide clarity.</p>")
+ plate("03-analytical-workspace.jpg", "An analyst reviewing printed documents beside a laptop", "short") + f'''
<section class="sec">
  <div class="wrap">
    {svc_html}
    <div class="grid"><p class="fine">All services are subject to case assessment, legal restrictions, authorisation and operational capability. We do not undertake work involving unlawful access, harassment, stalking or privacy violations.</p></div>
  </div>
</section>
''' + close("Not sure which service fits?", "Describe your situation in confidence. We will assess it and recommend an appropriate, lawful course of action."))

# ================= PERSONAL =================
pages["personal-investigations.html"] = ("Personal Investigations", "Discreet investigative assistance for individuals seeking clarity on sensitive personal matters that require professional attention.",
page_head("Personal investigations", "Some questions deserve more than assumptions.", "<p>Personal situations can be complicated, sensitive and emotionally demanding.</p>")
+ plate("09-private-corridor.jpg", "A quiet navy corridor leading to a lit doorway") + f'''
<section class="sec">
  <div class="wrap">
    {head("For individuals and families", "A structured approach when it matters most.")}
    <div class="grid">
      <div class="cols">
        <p>When information is unclear or circumstances require independent verification, having a structured investigative approach can make a difference.</p>
        <p>Vantage provides discreet investigative assistance for individuals seeking clarity on matters that require professional attention. Every request is assessed individually, and we explain what is appropriate and lawful before any work begins.</p>
      </div>
    </div>
  </div>
</section>
<section class="sec tint">
  <div class="wrap">
    <div class="split">
      <figure class="ph"><img src="assets/img/08-evidence-notes.jpg" alt="A person writing notes beside a stack of documents" loading="lazy" width="1920" height="1440"></figure>
      <div class="tx">
        <p class="label">Areas of support</p>
        <h2>How we can help.</h2>
        {lst(["Personal background checks", "Identity verification", "Verification of relevant information", "Sensitive personal enquiries", "Missing persons enquiries", "Other lawful investigative assignments"])}
      </div>
    </div>
  </div>
</section>
''' + close("Speak with someone who will listen first.", "Your initial enquiry is confidential, and there is no obligation to proceed.", btn="Speak with our team confidentially", href="contact.html?type=" + quote(TYPES["personal"])))

# ================= CORPORATE =================
pages["corporate-investigations.html"] = ("Corporate Investigations", "Investigative and verification support for businesses facing suspected misconduct, fraud indicators, internal concerns and third-party risk.",
page_head("Corporate investigations", "Protecting business interests begins with understanding the facts.", "<p>Business decisions carry significant consequences. When inconsistencies, suspected misconduct or unusual activities arise, organisations need reliable information before taking action.</p>")
+ plate("06-corporate-meeting.jpg", "Three professionals in discussion at a boardroom table") + f'''
<section class="sec">
  <div class="wrap">
    {head("For organisations", "Reliable information before you act.")}
    <div class="grid">
      <div class="cols">
        <p>Vantage provides investigative and verification support to businesses seeking to understand sensitive organisational concerns.</p>
        <p>We work with leadership, legal and HR teams to define a clear objective, keep each enquiry proportionate and deliver findings that are objective and well documented.</p>
      </div>
    </div>
  </div>
</section>
<section class="sec tint">
  <div class="wrap">
    <div class="split rev">
      <figure class="ph"><img src="assets/img/07-due-diligence-city.jpg" alt="Modern office buildings reflected in glass" loading="lazy" width="1920" height="1280"></figure>
      <div class="tx">
        <p class="label">Our corporate services</p>
        <h2>Support across the organisation.</h2>
        {lst(["Internal investigations", "Fraud-related enquiries", "Employee background verification", "Business partner due diligence", "Corporate intelligence research", "Vendor verification", "Workplace incident enquiries"])}
      </div>
    </div>
  </div>
</section>
''' + close("Discuss a sensitive business matter in confidence.", "Tell us what has happened and what you need to establish. We will outline an appropriate, lawful approach.", btn="Discuss a corporate investigation", href="contact.html?type=" + quote(TYPES["corporate"]), cls="dark"))

# ================= APPROACH =================
stages = [("Understanding the situation", "We listen to your concerns and establish the nature of the enquiry."),
          ("Defining the objective", "We identify what needs to be established and determine whether the requested work is appropriate."),
          ("Planning the investigation", "We outline the proposed approach, scope, timelines and costs."),
          ("Conducting the investigation", "Once authorised and agreed, the investigation proceeds using lawful and appropriate methods."),
          ("Reporting", "Relevant findings are communicated in a clear, objective and professional format.")]
stage_rows = "".join(f'<li><span class="k">Stage {i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(stages, 1))
pages["approach.html"] = ("Our Approach", "Every Vantage investigation begins with a clear objective and is purposeful, proportionate and professionally managed.",
page_head("Our approach", "Every investigation begins with a clear objective.", "<p>We believe investigative work should be purposeful, proportionate and professionally managed. Our process is designed to ensure that every engagement has a defined scope and appropriate expectations.</p>")
+ plate("08-evidence-notes.jpg", "Handwritten notes and printed documents on a navy desk", "short") + f'''
<section class="sec">
  <div class="wrap">
    {head("How we work", "Five stages, each with a purpose.")}
    <div class="grid"><ul class="rows">{stage_rows}</ul></div>
  </div>
</section>
<section class="sec dark">
  <div class="wrap">
    {head("Our commitments", "What you can expect from us.", "No responsible agency should guarantee a particular outcome. We commit to professional processes and honest reporting.")}
    <div class="grid"><div class="cols"><div>{lst(["Honest advice on whether a matter is suitable for investigation", "Lawful, proportionate and appropriate methods", "Clear scope, timelines and costs agreed in advance"])}</div><div>{lst(["Appropriate updates throughout the engagement", "Objective reporting of relevant findings", "No speculation presented as fact"])}</div></div></div>
  </div>
</section>
''' + close("Begin with stage one.", "Tell us about your situation. Understanding it properly is where every Vantage engagement starts."))

# ================= FAQ =================
faqs = [
    ("Is my enquiry confidential?", "We treat enquiries as sensitive and apply appropriate confidentiality and information-handling practices. Specific confidentiality arrangements are explained before engagement."),
    ("How do I hire a private investigator?", 'Begin by submitting an enquiry through our <a href="contact.html">contact page</a>. Our team can review your requirements and determine whether the matter falls within our services.'),
    ("How much does a private investigation cost?", "Costs depend on the nature, complexity, location, duration and resources required for an investigation. A quotation is provided following an initial assessment."),
    ("How long does an investigation take?", "There is no universal timeline. Duration depends on the assignment, available information and investigative requirements."),
    ("Can I request an investigation anonymously?", "You may make an initial enquiry without disclosing unnecessary personal information. However, identity and authorisation checks may be required before certain services can be accepted."),
    ("Do you guarantee results?", "No responsible investigation agency should guarantee a particular outcome. We commit to professional processes, appropriate investigative methods and honest reporting."),
    ("Do you operate outside Nigeria?", "Service availability should be confirmed during consultation. Any work outside our operational jurisdiction may require appropriate local partners and legal authorisation."),
]
faq_html = "".join(f'<details><summary>{q}<span class="pm" aria-hidden="true"></span></summary><div class="a"><p>{a}</p></div></details>' for q, a in faqs)
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faqs]})
pages["faq.html"] = ("FAQs", "Answers to common questions about confidentiality, cost, timelines and how to hire a private investigator with Vantage.",
page_head("Frequently asked questions", "Questions, answered plainly.", "<p>If your question is not covered here, contact us in confidence and we will respond directly.</p>") + f'''
<section class="sec sec-top">
  <div class="wrap grid">
    <p class="label" style="border-top:1px solid var(--rule-strong);padding-top:20px;margin:0">{len(faqs)} questions</p>
    <div class="faq">{faq_html}</div>
  </div>
</section>
''' + close("Still have a question?", "Speak with our team. Initial enquiries are handled with discretion.", btn="Contact us"))

# ================= CONTACT =================
opts = "".join(f'<option>{v}</option>' for v in TYPES.values()) + "<option>Other or not sure</option>"
def fld(id_, label, inp, cls="", hint="", err="Please complete this field."):
    h = f'<p class="hint">{hint}</p>' if hint else ""
    return f'<div class="field {cls}"><label for="{id_}">{label}</label>{inp}<p class="err">{err}</p>{h}</div>'
fields = "".join([
    fld("f-name", "Full name", '<input id="f-name" name="name" autocomplete="name" required>'),
    fld("f-email", "Email address", '<input id="f-email" name="email" type="email" autocomplete="email" required>', err="Please enter a valid email address."),
    fld("f-phone", "Phone number <span class=\"muted\">(optional)</span>", '<input id="f-phone" name="phone" type="tel" autocomplete="tel">'),
    fld("f-type", "Type of investigation", f'<select id="f-type" name="type" required><option value="">Select</option>{opts}</select>', err="Please choose one."),
    fld("f-method", "Preferred contact method", '<select id="f-method" name="method" required><option value="">Select</option><option>Email</option><option>Telephone</option><option>WhatsApp</option></select>', err="Please choose one."),
    fld("f-time", "Preferred consultation time <span class=\"muted\">(optional)</span>", '<input id="f-time" name="time" placeholder="For example, weekday mornings">'),
    fld("f-msg", "Brief description of your enquiry", '<textarea id="f-msg" name="message" required></textarea>', cls="f-full", hint="A short outline is enough. Please leave out sensitive details you do not need to share yet."),
])
pages["contact.html"] = ("Contact Us", "Contact Vantage Private Intelligence for an initial confidential consultation.",
page_head("Contact", "Let&rsquo;s establish the facts.", "<p>Have a concern that requires professional investigative attention? Contact Vantage Private Intelligence for an initial confidential consultation.</p>") + f'''
<section class="sec sec-top">
  <div class="wrap grid">
    <div class="contact">
      <div class="details">
        <dl>
          <dt>Email</dt><dd><a class="ci" href="mailto:{EMAIL}"><i class="fa-regular fa-envelope fa-fw" aria-hidden="true"></i>{EMAIL}</a></dd>
          <dt>Call or text</dt><dd><a class="ci" href="tel:{PHONE}"><i class="fa-solid fa-phone fa-fw" aria-hidden="true"></i>{PHONE_SHOW}</a></dd>
          <dt>WhatsApp</dt><dd><a class="ci" href="{WA_URL}" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp fa-fw" aria-hidden="true"></i>{WHATSAPP_SHOW}</a></dd>
        </dl>
        <div class="quick">
          <a class="btn" href="tel:{PHONE}"><i class="fa-solid fa-phone" aria-hidden="true"></i>Call</a>
          <a class="btn btn-line" href="sms:{PHONE}"><i class="fa-regular fa-comment" aria-hidden="true"></i>Text</a>
          <a class="btn btn-line" href="{WA_URL}" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i>WhatsApp</a>
        </div>
        <p class="fineprint">Please do not send evidence or identity documents with an initial enquiry. If documents are needed, we will arrange a properly secured process.</p>
      </div>
      <form class="form" id="enquiry-form" novalidate>
        <div class="fields">{fields}</div>
        <label class="consent" for="f-consent"><input id="f-consent" name="consent" type="checkbox" required><span>I consent to Vantage using the information I provide to respond to my enquiry, as described in the <a href="privacy.html">privacy policy</a>.</span></label>
        <div class="actions"><button class="btn" type="submit">Submit confidential enquiry {ARR}</button></div>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>
    </div>
  </div>
</section>
''')

# ================= PRIVACY =================
pages["privacy.html"] = ("Privacy Policy", "How Vantage Private Intelligence collects, uses, protects and retains personal information.",
page_head("Privacy", "Privacy policy", "<p>Confidentiality is our standard. This notice explains how we handle personal information shared with us.</p>") + f'''
<section class="sec sec-top">
  <div class="wrap grid">
    <p class="label" style="border-top:1px solid var(--rule-strong);padding-top:20px;margin:0">Last updated December 2026</p>
    <div class="prose" style="border-top:1px solid var(--rule-strong);padding-top:20px">
    <h2>Who we are</h2>
    <p>Vantage Private Intelligence and Investigations (&ldquo;Vantage&rdquo;, &ldquo;we&rdquo;, &ldquo;us&rdquo;) provides private investigation and intelligence services. You can contact us about this notice at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
    <h2>Information we collect</h2>
    <p>When you contact us we collect the information you choose to provide, which may include your name, email address, phone number, preferred contact method and time, the type of service you are enquiring about and a brief description of your enquiry. This website does not store enquiry form submissions: the form prepares an email that you send to us from your own email app.</p>
    <p>If you become a client, we may collect further information needed to assess, authorise and carry out an engagement, including identity and authorisation checks. We will explain what is required before collecting it.</p>
    <h2>How we use information</h2>
    <ul>
      <li>To respond to your enquiry and arrange a consultation.</li>
      <li>To assess whether a matter is appropriate and lawful for us to undertake.</li>
      <li>To deliver agreed services and communicate with you about them.</li>
      <li>To meet our legal, regulatory and professional obligations.</li>
    </ul>
    <p>We do not sell personal information, and we do not use enquiry information for marketing without your consent.</p>
    <h2>Legal basis</h2>
    <p>We process personal information on the basis of your consent, to take steps at your request before entering into an engagement, to perform an engagement, and to comply with legal obligations, in line with applicable data protection law including the Nigeria Data Protection Act 2023.</p>
    <h2>Sharing</h2>
    <p>We share information only where necessary: with service providers who support our operations under confidentiality obligations, with professional advisers, with appropriately authorised partners where an engagement requires it and you have agreed, or where required by law.</p>
    <h2>Security</h2>
    <p>We apply appropriate technical and organisational measures to protect information against unauthorised access, loss or misuse. Please do not send sensitive evidence or identity documents through ordinary email or the website; where documents are needed we will arrange a secure process.</p>
    <h2>Retention</h2>
    <p>We keep enquiry information only as long as needed to respond and to decide whether to proceed. Engagement records are kept for as long as required for the engagement and for our legal, regulatory and professional obligations, after which they are securely deleted or anonymised.</p>
    <h2>Your rights</h2>
    <p>Subject to applicable law, you may ask to access, correct or delete your personal information, object to or restrict certain processing, withdraw consent and request a copy of your information. To make a request, contact <a href="mailto:{EMAIL}">{EMAIL}</a>. You may also complain to the Nigeria Data Protection Commission.</p>
    <h2>Cookies and third parties</h2>
    <p>This website does not use advertising or analytics cookies. It loads fonts from Google Fonts, which may receive your IP address as part of delivering them. Links to WhatsApp or other services are governed by those services&rsquo; own policies.</p>
    <h2>Changes</h2>
    <p>We may update this notice from time to time. The date above shows when it was last revised.</p>
    </div>
  </div>
</section>
''')

# ================= 404 =================
pages["404.html"] = ("Page not found", "The page you were looking for could not be found.",
page_head("404", "This page could not be found.", "<p>The page may have moved. Return to the homepage or contact us directly.</p>",
f'<div class="actions"><a class="btn" href="index.html">Return home {ARR}</a><a class="btn btn-line" href="contact.html">Contact us</a></div>'))

BASE = os.environ.get("BASE_PATH", "/")
for fn, v in pages.items():
    title, desc, body = v[0], v[1], v[2]
    search = v[3] if len(v) > 3 else None
    pf = PAGE_FAQS.get(fn)
    if fn == "faq.html":
        pf = faqs
    elif pf:
        i = body.rfind('<section class="close')
        body = (body[:i] + qa_section(pf) + "\n" + body[i:]) if i != -1 else body + qa_section(pf)
    if fn != "index.html" and fn != "404.html":
        body = body.replace('<p class="label">', crumbs(SEO[fn][1]) + '<p class="label">', 1)
    html = layout(fn, title, desc, body, search, pf)
    if fn == "404.html":
        html = html.replace("<head>\n", f'<head>\n<base href="{BASE}">\n', 1)
    with open(os.path.join(OUT, fn), "w") as f:
        f.write(html)

from datetime import date
today = date.today().isoformat()
prio = {"index.html": "1.0", "services.html": "0.9", "personal-investigations.html": "0.9", "corporate-investigations.html": "0.9", "contact.html": "0.8", "faq.html": "0.8", "about.html": "0.7", "approach.html": "0.7", "privacy.html": "0.3"}
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for fn, pr in prio.items():
    sm.append(f"  <url><loc>{SITE_URL}{'' if fn == 'index.html' else fn}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>")
sm.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n")

def plain(t): return re.sub("<[^>]+>", "", t).replace("&rsquo;", "'").replace("&ldquo;", '"').replace("&rdquo;", '"').replace("&amp;", "&")
L = ["# Vantage Private Intelligence", "",
     "> Vantage Private Intelligence and Investigations is a private investigation and intelligence consultancy serving individuals, families, legal professionals and organisations, with Nigeria as its primary market. Tagline: The truth is worth finding. It provides discreet, lawful investigative services and does not guarantee outcomes.", "",
     f"Contact: email {EMAIL}, call or text {PHONE_SHOW}, WhatsApp {WHATSAPP_SHOW}. Enquiries: " + SITE_URL + "contact.html", "",
     "## Services"]
for n, u, d in SERVICE_LIST:
    L.append(f"- [{n}]({SITE_URL}{u}): {d}")
L += ["", "## How an engagement works",
      "1. Understanding the situation: the client's concerns and the nature of the enquiry.",
      "2. Defining the objective: what needs to be established and whether the work is appropriate.",
      "3. Planning: approach, scope, timelines and costs are outlined.",
      "4. Conducting the investigation: only once authorised and agreed, using lawful methods.",
      "5. Reporting: findings in a clear, objective, professional format.", "",
      "## Boundaries",
      "- No unlawful access, harassment, stalking or privacy violations.",
      "- No guaranteed outcomes; costs depend on nature, complexity, location, duration and resources and are quoted after assessment.",
      "- Sensitive documents are not collected through ordinary email or web forms.", "",
      "## Frequently asked questions"]
for q, a in faqs:
    L.append(f"- Q: {plain(q)} A: {plain(a)}")
for fn, items in PAGE_FAQS.items():
    for q, a in items:
        L.append(f"- Q: {plain(q)} A: {plain(a)}")
L += ["", "## Pages"] + [f"- [{SEO[fn][1]}]({SITE_URL}{'' if fn == 'index.html' else fn})" for fn in prio]
open(os.path.join(OUT, "llms.txt"), "w").write("\n".join(L) + "\n")
print("wrote", len(pages), "pages + sitemap, robots, llms.txt")
