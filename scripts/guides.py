"""Export searchable box directions and permanent, JavaScript-independent slip pages."""
from datetime import date
from html import escape as esc
import json
import re
from urllib.parse import urlsplit

def read(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    date.fromisoformat(data['reviewed'])
    if data['year'] != 2025 or not data['forms']:
        raise ValueError("Review the year-specific rendering before changing editions")
    def cra(url):
        address = urlsplit(url)
        return (address.scheme=='https' and address.netloc=='www.canada.ca'
                and address.path.startswith(('/en/revenue-agency/', '/content/dam/cra-arc/')))
    if not cra(data['t1']) or not data['t1'].endswith('-25e.pdf'):
        raise ValueError("Expected a 2025 CRA T1")
    for info in data['sources'].values():
        if not cra(info['url']) or not info['label'] or date.fromisoformat(info['date'])>date.fromisoformat(data['reviewed']):
            raise ValueError("Invalid source")
    for line,item in data['lines'].items():
        if not re.fullmatch('[1-9][0-9]{4}',line) or not item['label'] or item['page'] not in range(3,9):
            raise ValueError("Invalid return line")
    seen=set()
    for form in data['forms']:
        key=form['id']
        if key in seen or not re.fullmatch(r't[0-9][a-z]*',key):
            raise ValueError("Invalid or duplicate slip")
        seen.add(key)
        numbers=set()
        for box in form['boxes']:
            n=box['box']
            if n in numbers or not re.fullmatch(r'[0-9]{1,3}[A-Z]?',n):
                raise ValueError("Invalid or duplicate box")
            numbers.add(n)
            if (not box['step'].strip() or not box['title'].strip() or
                box['kind'] not in ['Total','Schedule','Report','Reference','Included','Worksheet','Check'] or
                (not box['lines'] and box['kind'] not in ['Schedule','Included','Reference']) or
                any(line not in data['lines'] for line in box['lines'])):
                raise ValueError("Invalid directions")
            if key not in box['sources'] or not set(box['sources']).issubset(data['sources']):
                raise ValueError("Unverified box")
        if form['first'] not in numbers:
            raise ValueError("Default box missing")
    return data


def a(url,text):
    return f'<a href="{esc(url)}">{esc(text)}</a>'


def key(form,box):
    return form['id']+'-'+box['box'].lower()


def details(data,form,box,prefix):
    destination=''.join(a(data['t1']+'#page='+str(data['lines'][n]['page']), 'Line '+n+' · '+data['lines'][n]['label']) for n in box['lines'])
    if not destination:
        destination={'Included':'Already included','Schedule':'Schedule only','Reference':'Reference only'}[box['kind']]
    sources=' · '.join(a(data['sources'][s]['url'],'CRA '+data['sources'][s]['label']) for s in box['sources'])
    boxlabel=form['name']+' box '+box['box']
    return f"""<article class="entry" id="{key(form,box)}">
    <div class="route">{a(prefix+'#'+key(form,box),boxlabel+' →')}<span>{esc(box['kind'])}</span></div>
    <h3>{esc(box['title'])}</h3>
    <div class="targets">{destination}</div><p>{esc(box['step'])}</p>
    <small>{sources} · Checked {data['reviewed']}</small></article>"""


def cards(data,prefix,exclude=None):
    return ''.join(f'<a href="{prefix}slips/{f["id"]}/"><strong>{esc(f["name"])}</strong> {esc(f["title"])}</a>'
                   for f in data['forms'] if f['id']!=exclude)


def prepare(html,data,prefix,withheld=False):
    forms=data['forms']
    count=sum(len(f['boxes']) for f in forms)
    coverage=f'{data["year"]} tax year · {count} selected boxes · {len(forms)} slips · {len(data["lines"])} federal lines · Checked {data["reviewed"]}'
    if withheld:
        html=html.replace('<body ', '<body data-withholding ')
        html=html.replace('<title>2025 Canadian tax slip box and return line lookup · CoolCode</title>',
                          '<title>Line 43700 for 2025 – find tax withheld on Canadian slips · CoolCode</title>')
        html=html.replace('<h1>{{TITLE}}</h1>', '<p class="brand">Slip to Line</p><h1>{{TITLE}}</h1>')
        html=html.replace('<!-- line guide -->', f"""<section class="guide-note">
            <h2>Before combining tax withheld</h2>
            <p>Find the box labelled income tax deducted on each Canadian slip. On a T4, check box 22. On a T4FHSA, check box 30 instead. Its box 22 records a taxable withdrawal.</p>
            <p>If you lived in Quebec on December 31, 2025, report Quebec provincial withholding on the provincial return. If you lived elsewhere in Canada, include Quebec provincial tax withheld on the federal line. For eligible pension splitting, check Form T1032.</p>
            <p>{a(data['sources']['43700']['url'],'CRA instructions for line 43700 ↗')} · {a(data['t1']+'#page=8','2025 T1, page 8 (PDF)')} · Checked {data['reviewed']}</p>
            <p>Use the main {a(prefix,'Slip to Line lookup')} to compare other codes. This selection is not exhaustive.</p></section>""")
        example='<h2>Find the withholding box</h2>'+''.join(details(data,f,b,prefix) for f in forms for b in f['boxes'] if '43700' in b['lines'])
    else:
        f=forms[0]
        b=next(box for box in f['boxes'] if box['box']==f['first'])
        example='<h2>Example lookup</h2>'+details(data,f,b,prefix)
    sibling=a(prefix,'Look up any covered box →') if withheld else a(prefix+'line-43700/','Which slips feed line 43700? →')
    return (html.replace('<!-- year -->',str(data['year'])).replace('<!-- coverage -->',coverage)
            .replace('<!-- shelf -->',cards(data,prefix)+sibling).replace('<!-- worked -->',example))


def guides(stage,data,tool,template,render,coolcode):
    root=tool['url']
    urls=[root]
    def save(slug,title,desc,body,prefix):
        directory=stage/slug
        directory.mkdir(exist_ok=False)
        item=dict(tool,title=title,description=desc,url=root+slug+'/')
        page=render(body,item,prefix)
        (directory/'index.html').write_text(page,encoding='utf-8')
        urls.append(item['url'])
    save('line-43700','Line 43700','Find the box for tax withheld across T4, T4FHSA and other Canadian slips. Check exceptions before combining amounts.',
         prepare(template,data,'../',True),'../')
    def guide(slug,title,desc,body,prefix):
        html="""<!doctype html>
<html lang="en-CA"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{{DESCRIPTION}}"><meta name="referrer" content="no-referrer">
<title>{{TITLE}} · CoolCode</title>
<link rel="icon" type="image/svg+xml" href="{{ASSET_PREFIX}}mark.svg">
<link rel="stylesheet" href="{{ASSET_PREFIX}}style.css">
{{VISIT_COUNTER}}</head>
<body data-tool-id="{{TOOL_ID}}" class="static"><a class="skip" href="#main">Skip to boxes</a>
<header><div class="wrap"><nav class="top"><a href="{{ASSET_PREFIX}}">← Slip to Line</a>
<a href="https://coolcode.ca/">CoolCode.ca</a></nav>
<div class="hero"><div class="lead"><div class="stamp">Slip to Line / Canada</div>
<h1>{{TITLE}}</h1><p class="intro">{{DESCRIPTION}}</p>{{COMMITMENTS}}</div>
<div class="drawing" aria-hidden="true"></div></div></div></header>
<main id="main" class="wrap">""" + body + """
<section class="notes"><p>Independent federal reference for individuals. CRA pages may change after review. Follow the CRA instructions for the correct year, including provincial and residency exceptions. Use the box links to explore related lines without entering amounts.</p>
<p><a href="{{ASSET_PREFIX}}line-43700/">Check line 43700 across slips</a> · <a href="{{ASSET_PREFIX}}">Return to lookup</a></p></section></main>
<footer class="wrap"><a href="{{SOURCE_URL}}">Source code</a>{{ISSUE_LINK}}<span>By Jeffrey Dyer</span></footer></body></html>"""
        save(slug,title,desc,html,prefix)
    entries=''
    for f in data['forms']:
        entries+=f"""<article class="entry"><h2>{a('./'+f['id']+'/',f['name']+' · '+f['title']+' →')}</h2>
        <p>{esc(f['summary'])}</p><small>{len(f['boxes'])} selected boxes · {a(data['sources'][f['id']]['url'],'CRA source')}</small></article>"""
    guide('slips','2025 Canadian tax slip directory','Choose a slip to view its selected boxes, matching federal return lines and CRA instructions.',
          f'<p class="guide-note">Checked {data["reviewed"]} against the {a(data["t1"],"2025 T1 (PDF)")} and CRA guidance. This directory includes selected boxes only.</p><div class="entries">{entries}</div>', '../')
    for f in data['forms']:
        sources=dict.fromkeys(s for b in f['boxes'] for s in b['sources'])
        titles=''.join(f'<li>{a(data["sources"][s]["url"],data["sources"][s]["label"])} · CRA page date {data["sources"][s]["date"]}</li>' for s in sources)
        nav=''.join(a('#'+key(f,b),b['box']) for b in f['boxes'])
        rows=''.join(details(data,f,b,'../../') for b in f['boxes'])
        guide('slips/'+f['id'], f'{f["name"]} boxes and return lines for 2025',
              f'{f["title"]}. {f["summary"]}', f"""<div class="guide-note"><h2>{esc(f["name"])} · {len(f["boxes"])} selected boxes</h2>
              <p>{esc(f['tip'])}</p><p>{a('../','All slips')} · {a('../../#'+f['id']+'-'+f['first'].lower(),'Open interactive '+f['name']+' →')}</p>
              <nav aria-label="Go to box" class="jump">{nav}</nav></div><div class="entries">{rows}</div>
              <section class="notes"><h2>Sources and dates</h2>
              <p>Checked on {data["reviewed"]}. Line links open the {a(data['t1'],'2025 T1 (PDF)')}. The source dates below describe the CRA pages.</p>
              <ul>{titles}</ul><h2>Other slip guides</h2><div class="shelf-links">{cards(data,'../../',f['id'])}</div></section>""", '../../')
    if coolcode:
        parts=''.join(f'<url><loc>https://coolcode.ca{esc(url)}</loc></url>\n' for url in urls)
        (stage/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+parts+'</urlset>\n',encoding='utf-8')
