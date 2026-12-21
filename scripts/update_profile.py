"""Render public GitHub data as self-contained, accessible SVG panels."""
from pathlib import Path
import datetime as dt
import html
import json
import os
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
USER = 'Halit1elnehsen'
BG, PANEL, LINE, RED, TEXT, MUTED = '#0d1117', '#10151c', '#252b34', '#ff554f', '#f0f3f6', '#a6afba'

def text(x, y, value, size=16, color=TEXT, weight=400):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}">{html.escape(str(value))}</text>'

def rect(x, y, w, h, fill, radius=2, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" {extra}/>'

def panel(name, title, command, height, body):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title desc">
<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(command)}</desc>
<style>text{{font-family:'DejaVu Sans Mono',Consolas,monospace}} .reveal{{animation:show 1.4s ease-out both}} @keyframes show{{from{{opacity:.15}}to{{opacity:1}}}} @media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
{rect(0,0,1000,height,BG,12)}<rect x=".5" y=".5" width="999" height="{height-1}" rx="12" fill="none" stroke="{LINE}"/>
{rect(28,27,9,9,RED)}{text(49,37,title,18,weight=700)}{text(960,36,command,12,MUTED).replace('<text ', '<text text-anchor="end" ')}
{body}</svg>'''
    (ASSETS / name).write_text(svg, encoding='utf-8')

def fetch():
    token = os.environ.get('GH_TOKEN') or subprocess.check_output(['gh','auth','token'], text=True).strip()
    query = '''query { user(login:"Halit1elnehsen") { followers {totalCount} repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER) { totalCount nodes {name stargazerCount isFork languages(first:8,orderBy:{field:SIZE,direction:DESC}) {edges {size node {name color}}}}} contributionsCollection {contributionCalendar {totalContributions weeks {contributionDays {date contributionCount contributionLevel}}}}}}'''
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query':query}).encode(), headers={'Authorization':f'Bearer {token}','Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=45) as response:
        payload = json.load(response)
    if payload.get('errors'):
        raise RuntimeError(payload['errors'])
    return payload['data']['user']

def render(data):
    about = ''
    items = [
        ('01', 'mobil', 'Flutter ile günlük ihtiyaçlara yönelik uygulamalar.'),
        ('02', 'android', 'UniSplit: gider ve borç yönetimi projesi geliştiriyorum.'),
        ('03', 'masaüstü', 'C# / .NET ile uygulama ve arayüz geliştirme.'),
        ('04', 'yaklaşım', 'Anlaşılır arayüzler. Gerçek kullanım senaryoları.'),
    ]
    about += '<path d="M36 72V214" stroke="#913630" stroke-width="2"/>'
    for i,(num, label, line) in enumerate(items):
        y=82+i*44
        about += rect(30,y-9,12,12,RED,2)+text(58,y,num,13,MUTED)+text(104,y,label,15,RED,700)+text(250,y,line,15)
    panel('about.svg','hakkımda','git log --oneline',255,about)

    stack = ''
    for i,(abbr,label,sub,color) in enumerate([
        ('Fl','Flutter','mobil / web','#54c5f8'),('Da','Dart','uygulama','#4cb5bb'),
        ('Kt','Kotlin','Android','#b789ff'),('C#','C# / .NET','masaüstü','#aa8bff'),
        ('SQL','SQLite','yerel veri','#77b7cf'),('Git','Git','sürüm takibi','#ff7566')]):
        x=28+i*161
        stack+=rect(x,65,144,133,PANEL,8)+rect(x+46,80,52,48,'#161e28',6)+text(x+72,111,abbr,21,color,700).replace('<text ','<text text-anchor="middle" ')+text(x+72,154,label,14,TEXT,700).replace('<text ','<text text-anchor="middle" ')+text(x+72,177,sub,11,MUTED).replace('<text ','<text text-anchor="middle" ')
    panel('stack.svg','teknolojiler','ls ~/stack',220,stack)

    repos=[r for r in data['repositories']['nodes'] if r['name'].lower()!=USER.lower()]
    metrics=[(len(repos),'açık depo'),(sum(r['stargazerCount'] for r in repos),'yıldız'),(data['followers']['totalCount'],'takipçi'),(data['contributionsCollection']['contributionCalendar']['totalContributions'],'son 12 ay katkı')]
    stats=''
    for i,(value,label) in enumerate(metrics):
        x=28+i*239
        stats+=text(x,102,f'{value:,}'.replace(',','.'),36,TEXT,700)+text(x,132,label,13,MUTED)
        for j in range(16):
            stats+=rect(x+j*12,155,9,9,RED if j<min(16,max(1,round(value**.5))) else '#2b1c20')
    panel('stats.svg','GitHub / sayılar','yalnızca herkese açık veriler',192,stats)

    langs={}
    for repo in repos:
        if repo['isFork']: continue
        for edge in repo['languages']['edges']:
            key=edge['node']['name']; langs[key]=langs.get(key,0)+edge['size']
    ordered=sorted(langs.items(),key=lambda a:-a[1]); top=ordered[:4]
    if len(ordered)>4: top.append(('Diğer',sum(v for _,v in ordered[4:])))
    total=sum(langs.values()) or 1
    shades=['#ff554f','#d83d3a','#a82c31','#73303a','#45303b']
    body=''; counts=[int(v/total*100) for _,v in top]
    for i in sorted(range(len(top)),key=lambda n: top[n][1]/total*100-counts[n],reverse=True)[:100-sum(counts)]: counts[i]+=1
    slots=[i for i,n in enumerate(counts) for _ in range(n)]
    for i,category in enumerate(slots):body+=rect(28+(i%25)*20,72+(i//25)*20,16,16,shades[category])
    for i,(label,value) in enumerate(top):
        y=77+i*23
        body+=rect(586,y-10,10,10,shades[i])+text(608,y,label,13)+text(946,y,f'{value/total:.1%}',13,MUTED).replace('<text ','<text text-anchor="end" ')
    panel('languages.svg','diller','kaynak kod boyutuna göre',214,body)

    cal=data['contributionsCollection']['contributionCalendar']; weeks=cal['weeks']; body=''; last_month=None
    colors={'NONE':'#1b222c','FIRST_QUARTILE':'#572329','SECOND_QUARTILE':'#a13437','THIRD_QUARTILE':'#de4944','FOURTH_QUARTILE':'#ff6c60'}
    flat=[]
    for w,week in enumerate(weeks):
        for day in week['contributionDays']:
            date=dt.date.fromisoformat(day['date']); flat.append(day)
            x=43+w*17; y=93+((date.weekday()+1)%7)*17
            if (day==week['contributionDays'][0]) and date.month!=last_month:
                if w<51: body+=text(x,77,['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'][date.month-1],10,MUTED)
                last_month=date.month
            body+=f'<g><title>{day["date"]}: {day["contributionCount"]} katkı</title>'+rect(x,y,13,13,colors[day['contributionLevel']])+ '</g>'
    body+=text(29,239,f'{cal["totalContributions"]:,} katkı · Son 12 ay'.replace(',','.'),13,TEXT)
    body+=text(970,239,f'Güncelleme: {dt.datetime.now(dt.timezone.utc):%d.%m.%Y} UTC',11,MUTED).replace('<text ','<text text-anchor="end" ')
    panel('activity.svg','katkı takvimi','GitHub contribution calendar',265,body)

    projects=[('unisplit.svg','UniSplit','Android / Kotlin · Geliştirme aşamasında',['Öğrenciler için gider ve borç yönetimi.','Android ve veri altyapısı geliştiriliyor.']),('yevmiye.svg','Yevmiye Takip','Flutter / Dart / SQLite',['Şantiyede çalışan ve yevmiye takibi.','Çevrimdışı kayıt, çok dilli arayüz.']),('speakbridge.svg','SpeakBridge','Flutter / Dart',['Metin, ses ve kamera ile çeviri.','Günlük iletişimi kolaylaştıran araçlar.']),('gymcore.svg','GymCore AI','C# / .NET / DevExpress',['Spor salonu üyelik ve ödeme yönetimi.','WinForms tabanlı masaüstü uygulaması.'])]
    for filename,title,tech,lines in projects:
        body=rect(0,0,490,190,BG,10)+'<rect x=".5" y=".5" width="489" height="189" rx="10" fill="none" stroke="#252b34"/>'
        body+=text(24,37,title,20,RED,700)+text(24,77,lines[0],13)+text(24,101,lines[1],13)+text(24,157,tech,12,MUTED)+text(456,157,'↗',23,RED)
        (ASSETS/filename).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="490" height="190" viewBox="0 0 490 190" role="img"><title>{title}: {html.escape(lines[0])}</title><g font-family="Consolas,monospace">{body}</g></svg>',encoding='utf-8')

if __name__=='__main__':
    ASSETS.mkdir(exist_ok=True)
    render(fetch())
    print('Updated profile SVG panels with public GitHub data.')
