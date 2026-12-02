from pathlib import Path
import re
from html import escape, unescape
from shutil import copytree

from publications import CASES, STUDY_GROUPS

dist = Path('dist')
origin = 'https://industrialautomationfieldsnotes.com'
publication_source = Path('articles')
copytree('assets', dist, dirs_exist_ok=True)
(dist / 'posts').mkdir(exist_ok=True)
fundamentals = [
 ('pharma-automation-basics','Pharma fundamentals','Industrial automation in pharmaceutical manufacturing','Follow a signal from the field device to the controller, operator screen and production record.'),
 ('plc-ladder-rung-basics','PLC fundamentals','How to read a PLC ladder rung','Try XIC, XIO and OTE in an interactive virtual lamp example.'),
 ('verifying-a-plc-rung','PLC verification','Verifying a PLC rung with a truth table','Turn a written requirement into an eight-case test for parallel requests and a shared inhibit.'),
]
article_files = {}
time_notes = []
for publication in sorted(publication_source.glob('[0-9][0-9]-*.html')):
    filename = re.fullmatch(r'(\d{2})-([a-z0-9-]+)\.html', publication.name)
    if not filename or int(filename[1]) != len(time_notes) + 1:
        raise ValueError(f'Unexpected article number or filename: {publication.name}')
    slug = filename[2]
    source = publication.read_text(encoding='utf-8-sig')
    title = re.search(r'<h1>([^<]+)</h1>', source)
    summary = re.search(r'<meta name="description" content="([^"]+)">', source)
    if not title or not summary or slug in article_files:
        raise ValueError(f'Expected a unique slug, heading and description in {publication.name}')
    article_files[slug] = publication
    time_notes.append((slug, 'OT troubleshooting', unescape(title[1]), unescape(summary[1])))
labs = [
 ('simulated-hmi-alarms','PLC / HMI','Testing an alarm from input to operator','Walk through a simulated sensor fault, acknowledgment and recovery.'),
 ('simulated-ioq','Validation','Writing an OQ test you can replay','Turn one fictional requirement into a test with explicit pass criteria.'),
]
brand = 'Industrial Automation Field Notes'
email = 'contact@industrialautomationfieldsnotes.com'

def write(path, title, description, content, *, main_class='', publication_date=''):
    display = brand if path == 'index' else f'{title} | {brand}'
    route = '/' if path == 'index' else f'/{path}'
    date_meta = f'<meta property="article:published_time" content="{escape(publication_date, quote=True)}">' if publication_date else ''
    (dist / f'{path}.html').write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(display)}</title>
<meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{origin}{route}">
{date_meta}
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead"><div class="wrap header-inner">
<a class="brand" href="/"><span class="brand-mark" aria-hidden="true">▦</span><span>Industrial Automation<strong>Field Notes</strong></span></a>
<nav class="site-nav" aria-label="Main navigation">
<details class="article-menu"><summary>Articles</summary>
<div class="article-menu-panel">
<a class="article-menu-all" href="/posts">All articles</a>
{''.join(f'<a href="/posts/{slug}"><span>Article {number}</span> {escape(title)}</a>' for number, (slug, _, title, _) in enumerate(time_notes, 1))}
<div class="article-menu-divider">Fundamentals</div>
{''.join(f'<a href="/posts/{slug}">{escape(title)}</a>' for slug, _, title, _ in fundamentals)}
</div></details>
<a href="/course">Course</a><a href="/case-studies">Case studies</a><a href="/portfolio">Portfolio</a><a href="/about">About</a><a class="contact" href="mailto:{email}">Contact</a></nav>
</div></header>
<main id="main" class="{main_class}">{content}</main>
<footer class="wrap footer"><a href="/">{brand}</a><a href="mailto:{email}">Get in touch</a></footer>
<script src="/site-nav.js" defer></script>
</body>
</html>
''', encoding='utf-8')

def cards(entries, kind):
    return '<div class="cards">' + ''.join(
        f'<article class="note"><span class="eyebrow">{topic} · {kind}</span><h3><a href="/posts/{slug}">{escape(title)}</a></h3><p>{escape(descr)}</p></article>'
        for slug,topic,title,descr in entries
    ) + '</div>'

def standard(label, title, intro, body):
    return f'<section class="wrap inner"><div class="page-intro"><p class="eyebrow">{escape(label)}</p><h1>{escape(title)}</h1><p>{escape(intro)}</p></div>{body}</section>'

for slug, topic, title, description in fundamentals + time_notes:
    source = article_files.get(slug, publication_source / f'{slug}.html').read_text(encoding='utf-8-sig')
    body = re.search(r'<article>(.*?)</article>', source, re.S).group(1)
    body = re.sub(r'^\s*<p class="kind">.*?</p>\s*<h1>.*?</h1>\s*<p class="lede">.*?</p>', '', body, count=1, flags=re.S)
    body = re.sub(r'href="([a-z0-9-]+)\.html"', r'href="/posts/\1"', body)
    if slug == 'plc-ladder-rung-basics':
        body = '<p><a href="/posts/pharma-automation-basics">Start with pharma automation fundamentals</a></p>' + body
    series_number = next((number for number, note in enumerate(time_notes, 1) if note[0] == slug), None)
    label = f'{topic} · Article {series_number}' if series_number else topic
    recorded_date = re.search(r'<meta name="published" content="(\d{4}-\d{2}-\d{2})">', source)
    publication_date = recorded_date[1] if recorded_date else ('2026-12-01' if series_number in (None, 1, 2) else '')
    dateline = f' · <time datetime="{escape(publication_date, quote=True)}">{escape(publication_date)}</time>' if publication_date else ''
    content = f'<article class="prose"><p class="publication-meta">{brand} · Version 1.0{dateline}</p>{body}</article>'
    write('posts/'+slug, title, description, standard(label, title, description, content), publication_date=publication_date)

case_cards = '<div class="cards">' + ''.join(
    f'<article class="note"><p class="eyebrow">{topic}</p><h3><a href="/case-studies/{slug}">{title}</a></h3><p>{description}</p></article>'
    for slug, topic, title, description, _ in CASES
) + '</div>'

write('index',brand,'Pharma automation fundamentals, an industrial automation course, and practical field notes.',f'''
<section class="wrap hero"><div class="hero-copy">
<h1>Learn <em>industrial automation</em> in pharma.</h1>
<p class="lede">Follow a signal from the sensor to the batch record. Then practice PLC logic, troubleshoot equipment and learn to verify what changed.</p>
<div class="actions"><a class="button primary" href="/posts/pharma-automation-basics">Start with pharma basics</a><a class="button secondary" href="/course">Explore the course</a></div>
</div><figure class="hero-art"><img src="/training-rig.webp" alt="Illustration of a generic PLC training rig with neatly routed wiring" width="1200" height="800"><figcaption>Illustrative PLC training bench</figcaption></figure></section>
<section class="wrap section"><div class="section-heading"><h2>Start learning</h2><a href="/start-here">Learning path</a></div>{cards(fundamentals, 'Study material')}</section>
<section class="wrap section"><div class="section-heading"><h2>Troubleshooting articles</h2><a href="/posts">All articles</a></div>{cards(time_notes, 'Troubleshooting guide')}</section>
<section class="wrap section"><div class="section-heading"><h2>Case studies</h2><a href="/case-studies">All case studies</a></div>
<p>Reconstructed training scenarios with fictional observations and results.</p>{case_cards}</section>
<section class="wrap section lab-section"><div class="section-heading"><div><span class="eyebrow">Portfolio</span><h2>Working through the problem</h2></div><a href="/portfolio">All lab walkthroughs</a></div>
<p>Original practice examples with fictional equipment and data.</p>{cards(labs, 'Simulated lab')}</section>''')
time_cards = '<div class="cards">' + ''.join(
    f'<article class="note"><p class="eyebrow">Article {number}</p><h3><a href="/posts/{slug}">{escape(title)}</a></h3><p>{escape(description)}</p></article>'
    for number, (slug, _, title, description) in enumerate(time_notes, 1)
) + '</div>'
write('posts','Articles','Browse pharma fundamentals, PLC tutorials and time synchronization guides.',standard('','Articles','Practical articles and worked examples for industrial automation.',f'<h2>OT troubleshooting</h2>{time_cards}<h2 class="course-links">Fundamentals</h2>{cards(fundamentals,"Study material")}'))
write('portfolio','Portfolio','Original industrial automation lab walkthroughs.',standard('Portfolio','Automation lab walkthroughs','Original simulated examples that show how to design a test, capture observations and evaluate the result.',cards(labs,'Simulated lab')))
write('about','About','About Industrial Automation Field Notes.',standard('About','Industrial Automation Field Notes','An independent publication and portfolio for sharing practical automation knowledge.',f'''<div class="prose"><h2>What you’ll find here</h2><p>Field notes cover PLC and HMI integration, OT networking, troubleshooting and validation documentation. The portfolio uses original simulations with fictional equipment, tags and data.</p><h2>Contact</h2><p>For technical feedback, topic suggestions or professional inquiries, email <a href="mailto:{email}">{email}</a>.</p></div>'''))
topics = [
    ('plc', 'Pharma fundamentals and PLC / HMI', fundamentals),
    ('network', 'OT troubleshooting', time_notes),
    ('validation', 'Validation', [labs[1]]),
    ('career', 'Portfolio', [labs[0]]),
]
write('categories','Categories','Explore field notes by topic.',standard('Archive','Categories','Find notes by area of practice.', '<div class="prose">'+''.join(f'<section id="{anchor}"><h2>{topic}</h2><ul>'+''.join(f'<li><a href="/posts/{slug}">{title}</a></li>' for slug, _, title, _ in entries)+'</ul></section>' for anchor,topic,entries in topics)+'</div>'))
write('start-here','Start here','An introduction to the field notes.',standard('Guide','Start here','Begin with the pharma signal path, then practice reading and checking PLC logic.',cards(fundamentals,'Study material')+'<p class="course-links"><a href="/course">Continue with the three-phase course</a></p>'))
write('404','Page not found','Browse the field notes and lab walkthroughs.',standard('404','Page not found','Explore the archive or return to the homepage.','<div class="actions"><a class="button primary" href="/">Home</a><a class="button secondary" href="/posts">Field notes</a></div>'))

lab_content = [
'''<h2>Set up the simulation</h2><p>Use a fictional high-level switch, <code>LAB_LEVEL_HIGH</code>, and an HMI alarm named <code>LAB-HI-01</code>. Start with the switch clear and the alarm inactive. For this exercise the alarm is non-latching and acknowledgment only records that an operator saw it.</p>
<h2>Run the checks</h2><ol><li>Set the simulated switch. Confirm the alarm becomes active and appears unacknowledged in the alarm list.</li><li>Acknowledge the alarm while the switch is still set. Confirm the acknowledgment is recorded and the alarm remains active.</li><li>Clear the switch. Confirm the alarm returns to normal and the event history records the transition.</li><li>Set the switch again. Confirm the new occurrence appears unacknowledged.</li></ol>
<h2>Record the result</h2><p>For each step, capture the simulated input, expected state, observed state and timestamp. If the input changes while the alarm list stays empty, inspect the mapping and active filters before repeating the sequence.</p>''',
'''<h2>Define the requirement</h2><p>In this fictional test, requirement <code>LAB-REQ-014</code> says that a simulated high-level alarm must appear on the HMI within two seconds of the input changing. Both timestamps come from the same simulation clock.</p>
<h2>Write the procedure</h2><ol><li>Record the simulator and HMI build identifiers. Confirm the alarm list is visible and the simulated input is clear.</li><li>Set the simulated input and record the transition timestamp. Record when the alarm first appears in the list.</li><li>Subtract the input timestamp from the alarm timestamp. Mark the trial as passed when the alarm appears within two seconds.</li><li>Clear the input, verify the alarm returns to normal, and repeat twice.</li></ol>
<h2>Assess the evidence</h2><p>Record the two timestamps, elapsed time and pass or fail for each trial. The sample acceptance criterion is three passing trials. Record any failed trial with the observed result and link the follow-up to the original test record.</p>''',
]
for (slug, topic, title, description), body in zip(labs, lab_content):
    write('posts/'+slug,title,description,standard(f'{topic} · Simulated lab',title,description,f'<article class="prose">{body}<p><a href="/portfolio">Back to portfolio</a></p></article>'))

from course_content import PHASES

(dist / 'course').mkdir(exist_ok=True)
lessons = [lesson for _, _, phase in PHASES for lesson in phase]
phase_sections = []
for number, (phase_name, summary, phase_lessons) in enumerate(PHASES, 1):
    links = ''.join(
        f'<li><a href="/course/{slug}">{title}</a><p>{objective}</p></li>'
        for slug, title, objective, *_ in phase_lessons
    )
    phase_sections.append(f'<section class="note"><p class="eyebrow">Phase {number}</p><h2>{phase_name}</h2><p>{summary}</p><ol class="lesson-list">{links}</ol></section>')

write('course', 'Industrial Automation Course', 'A three-phase course with lessons and a simulated tank lab.',
      standard('Self-paced course', 'Learn industrial automation',
               'Follow one fictional tank system from its first input signal to a tested control sequence. Start with the basics and work through all three phases.',
               '<div class="course-phases">'+''.join(phase_sections)+'</div>'
               '<div class="prose course-links"><h2>Explore real equipment</h2><p><a href="/course/components">Compare controllers, HMIs, isolators and packaging equipment</a> using official vendor resources.</p><h2>Review the essentials</h2><p><a href="/study">Open the study guide</a> for worked calculations, troubleshooting checks, and a test record template.</p><h2>Put it together</h2><p>Use the browser simulator to test normal operation, faults and recovery. Work through the capstone and compare your evidence with the rubric.</p>'
               '<p><a href="/course/capstone">Open the simulator and capstone</a></p></div>'))

for index, (slug, title, objective, concept, example, task, answer) in enumerate(lessons):
    previous = f'<a href="/course/{lessons[index-1][0]}">Previous lesson</a>' if index else ''
    following = f'/course/{lessons[index+1][0]}' if index+1 < len(lessons) else '/course/capstone'
    label = 'Next lesson' if index+1 < len(lessons) else 'Start the capstone'
    nav = f'<nav class="lesson-nav" aria-label="Lessons"><a href="/course">Course overview</a>{previous}<a href="{following}">{label}</a></nav>'
    write('course/'+slug, title, objective, standard(f'Phase {index//3 + 1} · Lesson {index+1}', title, objective,
         f'<article class="prose"><h2>Concept</h2><p>{concept}</p><h2>Worked example</h2><p>{example}</p>'
         f'<h2>Practice check</h2><p>{task}</p><details><summary>Show the worked answer</summary><p>{answer}</p></details>{nav}</article>'))

write('course/capstone','Tank control capstone','Test a fictional tank control sequence in a browser simulator.',
      standard('Capstone · Simulated lab','Test a tank control sequence',
               'Use the simulator to produce evidence for normal filling, a feedback timeout, invalid measurement and recovery.',
               '''<div class="prose"><h2>Simulation</h2><p>Level starts at 20%. Each step advances the model one second. The training inlet adds 10 percentage points per second when confirmed open. The target is 70%.</p>
<form id="tank-lab">
<fieldset><legend>Inject a fault</legend><label><input id="invalid-level" type="checkbox"> Invalid level measurement</label><label><input id="missing-feedback" type="checkbox"> Missing valve feedback</label></fieldset>
<div class="actions"><button type="button" id="start-fill">Request fill</button><button type="button" id="step-tank">Advance 1 second</button><button type="button" id="reset-tank">Reset simulation</button><button type="button" id="reset-fault">Reset fault</button></div>
</form>
<p id="tank-status" role="status" class="tank-status"></p>
<table><caption>Simulation observations</caption><thead><tr><th scope="col">Time</th><th scope="col">Level</th><th scope="col">State</th><th scope="col">Inlet</th><th scope="col">Feedback</th></tr></thead><tbody id="tank-log"></tbody></table>
<noscript><p>Enable JavaScript to run the simulator. The test cases and rubric remain available below.</p></noscript>
<h2>Test cases</h2><ol><li>Request fill and advance one second at a time. Record the evaluation where the command switches off.</li><li>Reset, enable missing valve feedback, request fill, and advance three seconds. Record the state and inlet command.</li><li>Reset and fill for one second. Inject invalid measurement and advance once. Record the resulting state and how the HMI should present the last level.</li><li>Clear the injected conditions and select Reset fault. Advance without requesting fill, then send a fresh start request. Verify the inlet remains off until the new request is evaluated.</li></ol>
<h2>What to submit</h2><p>Create a one-page test record with one row per case. Include the requirement, setup, expected result, observed result and pass or fail. Attach the simulation observations and record any mismatch as a deviation.</p>
<details><summary>Show the assessment rubric</summary><p>A complete record links every case to a requirement and includes time, state and inlet command. The nominal run reaches 70% in five seconds. Missing feedback produces a fault at three seconds with the inlet off. Invalid measurement produces a fault on the next evaluation. After clearing the conditions and resetting the fault, the state is Idle and the inlet is off until a fresh start.</p></details>
<nav class="lesson-nav" aria-label="Lessons"><a href="/course">Course overview</a><a href="/course/validation">Previous lesson</a></nav></div><script src="/tank-lab.js" defer></script>'''))

components = [
 ('Introduction', 'Rockwell Automation · CompactLogix 5380',
  'A PLC family for machine control. Find the controller, power and communication interfaces in the product documentation, then map them to the signal path in the tank lesson.',
  'https://www.rockwellautomation.com/en-us/products/hardware/allen-bradley/programmable-controllers/small-controllers/compactlogix-family/compactlogix-5380-controllers.html',
  'system'),
 ('Introduction', 'B&R · X20CP0484',
  'An X20 controller example. Find the Ethernet interface and identify where the controller sits relative to field I/O in a system drawing.',
  'https://www.br-automation.com/en-us/products/x20cp0484/',
  'io'),
 ('Intermediate', 'Rockwell Automation · CompactLogix and PanelView training workstation',
  'A training platform that pairs a controller with an operator terminal. Identify which part executes logic and which lets an operator see state and request actions.',
  'https://www.rockwellautomation.com/en-us/support/workforce-development-training/workstations/compactlogix-5380-panelview-7-abt-tdcmpx-pvp7.html',
  'hmi'),
 ('Advanced', 'SKAN · Customized process isolator',
  'A system-level example of process containment. Use public product descriptions to identify where an operator would need condition and alarm visibility. Sketch a conceptual display using fictional signal names.',
  'https://skan.com/en/products/pharma/isolators/customized-process-isolator',
  'validation'),
 ('Advanced', 'IMA Life · INJECTA Series',
  'An aseptic filling equipment example. Identify a sequence you can describe from public product information, then write one fictional acceptance criterion and its evidence record.',
  'https://imagroup.com/machines/injecta-series/',
  'validation'),
 ('Advanced', 'Körber · Dividella NeoTOP',
  'A top-load packaging example. Consider what observable signals would distinguish a product waiting for transfer from a completed transfer, then express those as fictional sequence states.',
  'https://www.koerber.com/en/insights-and-events/small-lot-packaging-sharp-dividella-neotop',
  'sequence'),
]
component_cards = ''.join(
    f'<article class="note"><p class="eyebrow">{phase}</p><h3>{name}</h3><p>{task}</p>'
    f'<p><a href="{escape(url, quote=True)}">Official vendor page</a> · <a href="/course/{lesson}">Related lesson</a></p></article>'
    for phase, name, task, url, lesson in components
)
write('course/components', 'Equipment examples', 'Public industrial automation examples from equipment vendors.',
      standard('Course resources', 'Equipment you’ll see in industry',
               'Use official product pages to connect the course concepts to commercially available equipment.',
               '<div class="cards equipment-cards">'+component_cards+'</div>'
               '<section class="prose course-links"><h2>Vendor programs</h2>'
               '<p>These resources are unpaid editorial links. Rockwell and B&amp;R list programs for industrial partners.</p>'
               '<ul><li><a href="https://www.rockwellautomation.com/en-us/company/partnernetwork/system-integrator-partners.html">Rockwell Automation system integrator program</a></li>'
               '<li><a href="https://www.br-automation.com/en-us/service/value-provider-program/">B&amp;R Value Provider Program</a></li></ul>'
               '<p><a href="/course">Back to course</a></p></section>'))


(dist / 'case-studies').mkdir(exist_ok=True)
write('case-studies', 'Automation case studies', 'Worked industrial automation investigations.',
      standard('Case studies', 'Automation case studies',
               'Follow the observations, diagnosis, and verification for three reconstructed training scenarios. All equipment records and results are fictional.',
               case_cards + '<p class="course-links"><a href="/study">Review the study guide</a></p>'))
for slug, topic, title, description, body in CASES:
    write(f'case-studies/{slug}', title, description,
          standard(f'{topic} · Reconstructed case study', title, description,
                   f'<article class="prose"><p><strong>Training scenario.</strong> Observations and results are illustrative.</p>{body}'
                   '<nav class="lesson-nav" aria-label="Case study resources"><a href="/case-studies">All case studies</a></nav></article>'))

study_intro = '<nav class="study-contents" aria-label="Study guide contents">' + ''.join(
    f'<a href="#{slug}">{title}</a>' for slug, title, _, _ in STUDY_GROUPS
) + '<a href="#worksheet">Test record template</a></nav>'
study_body = ''.join(
    f'<section id="{slug}"><h2>{title}</h2>{content}<p class="study-reading"><a href="/course/{lesson}">Read the related lesson</a></p></section>'
    for slug, title, content, lesson in STUDY_GROUPS
)
write('study', 'Industrial automation study guide', 'Review signals, troubleshooting, and validation evidence.',
      standard('Study guide', 'Industrial automation essentials',
               'Review the concepts before a practice lab, then use the template to document what you observe.',
               f'{study_intro}<article class="prose">{study_body}'
               '<section id="worksheet"><h2>Test record template</h2>'
               '<p>Use one record per test. For a repeated test, include each trial and the rule for the overall result.</p>'
               '<pre>Requirement and acceptance limit\nEquipment or simulator revision\nInitial condition\n'
               'Action and expected result\nObserved result and timestamp\nPass or fail and supporting evidence\nDeviation or follow-up, if any</pre>'
               '<p><a href="/course/capstone">Practice with the tank simulator</a></p></section></article>'))

routes = ['/' if page.stem == 'index' else '/' + page.relative_to(dist).with_suffix('').as_posix()
          for page in sorted(dist.rglob('*.html')) if page.stem != '404']
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap += ''.join(f'  <url><loc>{origin}{route}</loc></url>\n' for route in routes)
(dist / 'sitemap.xml').write_text(sitemap + '</urlset>\n', encoding='utf-8')
