"""Self-contained animated vector sections, matching the reference video's layout."""
from pathlib import Path
import datetime as dt
import html
import math
import xml.etree.ElementTree as ET

ASSETS=Path(__file__).resolve().parents[1]/'assets'
BG,LINE,RED,TEXT,MUTED='#0d1117','#2b2027','#ff493f','#f0f3f6','#a6afba'
CSS='''text{font-family:Consolas,"DejaVu Sans Mono",monospace}
.pixel{animation:assemble 22s linear infinite;animation-fill-mode:both}
@keyframes assemble{0%,2%{opacity:0}9%,86%{opacity:1}93%,100%{opacity:0}}
@media(prefers-reduced-motion:reduce){.pixel{animation:none;opacity:1}}'''

def text(x,y,value,size=16,color=TEXT,weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(value))}</text>'

def rect(x,y,w,h,fill,radius=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"/>'

def motion(body,delay=0):
    return f'<g class="pixel" style="animation-delay:{delay:.2f}s">{body}</g>'

def label(x,y,title,command=''):
    return rect(x,y-12,10,10,RED)+text(x+21,y,title,19,TEXT,700)+text(x+28+len(title)*11.5,y,command,12,MUTED)

def save(name,height,body,title,width=1000):
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title"><title id="title">{html.escape(title)}</title><style>{CSS}</style>{rect(0,0,width,height,BG,10)}<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="10" fill="none" stroke="{LINE}"/>{body}</svg>'''
    (ASSETS/name).write_text(svg,encoding='utf-8')

def icon(name,x,y,size=42,prefix=''):
    source=ET.parse(ASSETS/'icons'/f'{name}.svg').getroot()
    for elem in source.iter():
        for key,value in list(elem.attrib.items()):
            if key=='id':elem.set(key,prefix+value)
            elif 'url(#' in value:elem.set(key,value.replace('url(#','url(#'+prefix))
            elif key.endswith('href') and value.startswith('#'):elem.set(key,'#'+prefix+value[1:])
    source.set('x',str(x));source.set('y',str(y));source.set('width',str(size));source.set('height',str(size))
    if name=='github':
        for elem in source.iter():
            if elem.tag.endswith('path'):elem.set('fill','#f0f3f6')
    return ET.tostring(source,encoding='unicode')

def streaks(days):
    counts={dt.date.fromisoformat(d['date']):d['contributionCount'] for d in days}
    longest=run=0
    for date in sorted(counts):
        run=run+1 if counts[date] else 0;longest=max(longest,run)
    date=max(counts);current=0
    if not counts[date]:date-=dt.timedelta(days=1)
    while counts.get(date,0):current+=1;date-=dt.timedelta(days=1)
    return current,longest

def render(data):
    repos=[r for r in data['repositories']['nodes'] if r['name'].lower()!='halit1elnehsen']
    by_name={r['name']:r for r in repos}
    collection=data['contributionsCollection'];cal=collection['contributionCalendar']
    summaries={'UniSplit':'Android gider ve borç yönetimi geliştiriyorum.',
      'yevmiye-takip':'Flutter ile çevrimdışı yevmiye ve çalışan takibi.',
      'GymCore-AI':'C# / .NET ile üyelik ve ödeme yönetimi.',
      'kolay-iletisim-':'Metin, ses ve kamera ile çeviri uygulaması.'}
    body=label(26,37,'about','git log --graph')
    body+='<path d="M38 76V224" fill="none" stroke="#f34337" stroke-width="2"/>'
    ordered=sorted((by_name[n] for n in summaries if n in by_name),key=lambda r:r['pushedAt'],reverse=True)
    for i,repo in enumerate(ordered):
        commit=repo['defaultBranchRef']['target'];y=90+i*43
        node=f'<rect x="31" y="{y-12}" width="14" height="14" rx="2" fill="{BG if i==0 else RED}" stroke="{RED}" stroke-width="2"/>'
        row=node+text(61,y,commit['abbreviatedOid'],14,MUTED,700)
        row+=text(145,y,'(HEAD → '+repo['defaultBranchRef']['name']+')' if i==0 else repo['name'],13,RED,700)
        row+=text(329,y,summaries[repo['name']],14)
        row+=text(969,y,commit['committedDate'][:10],11,MUTED,anchor='end')
        body+=motion(row,i*.18)
    body+=text(61,263,'Güncel çalışmalar · gerçek commit kimlikleri · herkese açık projeler',12,MUTED)
    save('about.svg',286,body,'Hakkımda — gerçek proje commitlerinden bir zaman çizgisi')

    logos=[('flutter','Flutter'),('dart','Dart'),('kotlin','Kotlin'),('csharp','C#'),('dotnetcore','.NET'),('sqlite','SQLite'),('postgresql','PostgreSQL'),('supabase','Supabase'),('docker','Docker'),('git','Git'),('android','Android'),('github','GitHub')]
    body=label(26,37,'stack','ls ~/stack | wc -l   12')
    for i,(name,title) in enumerate(logos):
        x=26+(i%6)*160;y=64+(i//6)*111
        card=f'<rect x="{x}" y="{y}" width="147" height="98" rx="5" fill="#0f1118" stroke="#251b23"/>'
        card+=icon(name,x+53,y+14,40,f'logo{i}-')+text(x+73.5,y+79,title,14,TEXT,anchor='middle')
        body+=motion(card,.12*(i%6)+.35*(i//6))
    save('stack.svg',300,body,'Teknolojiler — 12 gerçek logo ve iki sıra halinde animasyon')

    langs={}
    for repo in repos:
        if repo['isFork']:continue
        for edge in repo['languages']['edges']:
            key=edge['node']['name'];langs[key]=langs.get(key,0)+edge['size']
    ordered=sorted(langs.items(),key=lambda a:-a[1]);top=ordered[:4]
    if len(ordered)>4:top.append(('Diğer',sum(v for _,v in ordered[4:])))
    total=sum(langs.values()) or 1
    metrics=[(collection['totalCommitContributions'],'commits'),(collection['totalPullRequestContributions'],'PRs'),(collection['totalIssueContributions'],'issues'),(sum(r['stargazerCount'] for r in repos),'stars'),(len(repos),'repos')]
    body=label(26,37,'stats')+label(604,37,'languages')+text(26,62,'Son 12 ay / sütunlar: log ölçeği',10,MUTED)
    maxlog=max(math.log1p(value) for value,_ in metrics) or 1
    for i,(value,name) in enumerate(metrics):
        x=39+i*106;count=round(math.log1p(value)/maxlog*13) if value else 0
        body+=text(x+30,279,name,13,MUTED,anchor='middle')
        body+=motion(text(x+30,246-count*12,str(value),23,TEXT,700,anchor='middle'),.2+i*.1)
        for j in range(count):
            y=252-(j+1)*12
            body+=motion(rect(x,y,61,9,['#7c1c22','#a62829','#cf302c','#f14135','#ff6250'][min(4,j*5//max(count,1))]),.04*j+.13*i)
    shades=['#ff493f','#d53632','#ad2e32','#78313c','#49313b']
    counts=[int(v/total*100) for _,v in top]
    if top:
        for i in sorted(range(len(top)),key=lambda n:top[n][1]/total*100-counts[n],reverse=True)[:100-sum(counts)]:counts[i]+=1
    slots=[i for i,n in enumerate(counts) for _ in range(n)]
    for i,category in enumerate(slots):body+=motion(rect(604+(i%10)*16,83+(i//10)*16,12,12,shades[category]),(i%10)*.04+(i//10)*.025)
    for i,(name,value) in enumerate(top):
        y=100+i*28
        body+=motion(rect(788,y-10,8,8,shades[i])+text(807,y,name,12)+text(974,y,f'{value/total:.1%}',12,MUTED,anchor='end'),i*.12)
    body+=text(604,274,'Kod boyutuna göre · forklar hariç',10,MUTED)
    save('metrics.svg',308,body,'Yan yana kare sütun istatistikleri ve dil dağılımı')

    colors={'NONE':'#17171e','FIRST_QUARTILE':'#572027','SECOND_QUARTILE':'#a72b2e','THIRD_QUARTILE':'#df3b33','FOURTH_QUARTILE':'#ff6655'}
    body=label(26,37,'streak','git log --since="1 year ago"');last_month=None;days=[]
    for w,week in enumerate(cal['weeks']):
        for day in week['contributionDays']:
            date=dt.date.fromisoformat(day['date']);days.append(day)
            x=43+w*12.7;y=91+((date.weekday()+1)%7)*15
            if day==week['contributionDays'][0] and date.month!=last_month:
                if w<51:body+=text(x,75,['Oca','Şub','Mar','Nis','May','Haz','Tem','Ağu','Eyl','Eki','Kas','Ara'][date.month-1],9,MUTED)
                last_month=date.month
            tile=f'<g><title>{day["date"]}: {day["contributionCount"]} katkı</title>'+rect(x,y,9.7,11,colors[day['contributionLevel']])+ '</g>'
            body+=motion(tile,(w%12)*.035+date.weekday()*.045)
    for y,name in [(115,'Pzt'),(145,'Çar'),(175,'Cum')]:body+=text(11,y,name,8,MUTED)
    current,longest=streaks(days)
    for i,(value,label_text) in enumerate([(cal['totalContributions'],'son 12 ay katkı'),(current,'gün · güncel seri'),(longest,'gün · en uzun seri')]):
        y=89+i*54
        body+=motion(text(757,y,str(value),25,RED if i==0 else TEXT,700)+text(757,y+19,label_text,11,MUTED),i*.15)
    body+=text(26,229,f'GitHub verileri · {dt.datetime.now(dt.timezone.utc):%d.%m.%Y} UTC',10,MUTED)
    save('activity.svg',249,body,'Gerçek katkı takvimi, toplam katkı ve güncel/en uzun seri')

    save('projects-heading.svg',61,label(26,37,'projects','gh repo list --public'),'Seçili projeler')
    projects=[('unisplit.svg','UniSplit','Kotlin · Android',['Öğrenciler için gider ve borç yönetimi.','Geliştirme aşamasında.']),('yevmiye.svg','Yevmiye Takip','Flutter · Dart · SQLite',['Çevrimdışı çalışan ve yevmiye takibi.','Çok dilli arayüz ve günlük kayıtlar.']),('speakbridge.svg','SpeakBridge','Flutter · Dart',['Metin, ses ve kamera ile çeviri.','Günlük iletişim için mobil araçlar.']),('gymcore.svg','GymCore AI','C# · .NET · DevExpress',['Spor salonu üyelik ve ödeme yönetimi.','WinForms tabanlı masaüstü uygulaması.'])]
    for idx,(filename,title,tech,lines) in enumerate(projects):
        body='<g fill="none" stroke="#9aa3af" stroke-width="1.6"><path d="M25 25h12v17H25z M28 29h6 M28 33h6 M28 37h4"/></g>'
        body+=text(48,40,title,21,RED,700)+text(26,69,'Public',11,MUTED)
        body+=text(26,110,lines[0],14)+text(26,136,lines[1],14)
        body+=rect(26,177,9,9,RED)+text(44,186,tech,13,TEXT)
        for k in range(3):body+=motion(rect(427+k*13,29,8,8,['#722129','#bc2b2d',RED][k]),idx*.13+k*.15)
        save(filename,216,motion(body,idx*.15),title+': '+lines[0],490)
    for filename,title,subtitle,glyph in [('github-link.svg','GitHub','Halit1elnehsen','github'),('portfolio-link.svg','Portfolyo','halidenehsen.netlify.app',None)]:
        logo=icon('github',26,23,27,'link-') if glyph else text(26,48,'↗',31,RED)
        save(filename,91,motion(logo+text(71,41,title,18,TEXT,700)+text(71,65,subtitle,12,MUTED),.2),title,490)
    body=text(26,39,'$ git push origin main',17,TEXT,700)+text(26,66,'Writing objects: 100% · yeni fikirler, yeni uygulamalar.',13,MUTED)
    for i in range(65):body+=motion(rect(26+i*14.5,88,10,10,'#ff493f' if i<57 else '#82232c'),i*.012)
    save('footer.svg',123,body,'Terminal biçiminde hareketli kapanış')
