import json, re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
BASE=Path(r'F:\沛沛文件\modern-history-review\sources\xuexitong\private')
CHAPTERS={
 1:'进入近代后中华民族的磨难与抗争', 2:'不同社会力量对国家出路的早期探索', 3:'辛亥革命与君主专制制度的终结',
 4:'中国共产党成立和中国革命新局面', 5:'中国革命的新道路', 6:'中华民族的抗日战争', 7:'为建立新中国而奋斗',
 8:'中华人民共和国的成立与中国社会主义建设道路的探索', 9:'改革开放与中国特色社会主义的开创和发展', 10:'中国特色社会主义进入新时代'
}
def clean_stem(s): return re.sub(r'\s+DescriptionList.*$','',s or '').strip()
def variants(s):
    s=re.sub(r'题目详情|definition|AI讲解','',s or '')
    parts=[p.strip().strip('"“”') for p in re.split(r'[;；]',s) if p.strip() and p.strip().strip('"“”') not in ('题目详情','definition')]
    return parts
items=[]
# chapter 1
d=json.load(open(BASE/'chapter1.json',encoding='utf-8'))
fix={134:['林则徐'],135:['官僚资本'],136:['《马关条约》','马关条约'],137:['《四洲志》','四洲志'],138:['关天培']}
for q in d['questions']:
    n=q['index']; typ=q['type']; stem=clean_stem(q['stem'])
    if n in fix:
        ans=fix[n][0]; acc=fix[n]
        if n==135: stem='在近代中国的资本主义经济中，外国资本及依附于它的【1】____居于主要和支配的地位。'
    elif typ=='fill':
        vs=variants(q.get('correctText',''))
        ans=vs[0] if vs else q.get('correctText','')
        acc=vs
    elif typ=='judge':
        ans='对' if q.get('correctText','').strip() in ('对','正确') else '错'; acc=[]
    else:
        ans=q.get('correctKeys',''); acc=[]
    opts=[o.get('text','') for o in q.get('options',[])]
    if typ=='judge': opts=['正确','错误']
    items.append({
      'id':f'mh-ch1-{n:03d}','type':typ,'chapterNo':1,'chapter':f'第1章 {CHAPTERS[1]}',
      'period':'中国近代史（1840—1949）','topic':CHAPTERS[1],'stem':stem,'options':opts,'ans':ans,
      'accepted':acc,'points':q.get('points',1.0),'source':'学习通《中国近现代史纲要》第1章练习题（25新）',
      'origin':'资料原题','year':'2025—2026学年','explanation':'','keywords':[],'keywordFallback':True,'importance':''
    })
# chapters 2-7
raw=json.load(open(BASE/'chapters-2-10.json',encoding='utf-8'))
for q in raw:
    n=q['chapterNo']; typ=q['type']; opts=q.get('options',[])
    ans=q.get('ans','')
    if typ=='judge': opts=['正确','错误']
    if typ=='fill':
        blanks=q.get('blanks',[])
        if len(blanks)>1:
            acc=[''.join(b['variants'][0] for b in blanks)]
            ans='|'.join(b['variants'][0] for b in blanks)
        else:
            acc=blanks[0]['variants'] if blanks else [q.get('ans','')]
            ans=acc[0] if acc else ''
    else:
        acc=[]
    items.append({
      'id':q['id'],'type':typ,'chapterNo':n,'chapter':q['chapter'],
      'period':'中国近代史（1840—1949）' if n<=7 else '中国现代史（1949—至今）','topic':q.get('topic') or CHAPTERS[n],'stem':q['stem'],'options':opts,'ans':ans,
      'accepted':acc,'points':q.get('points',1.0),'source':q.get('source') or f'学习通《中国近现代史纲要》第{n}章练习题（25新）',
      'origin':'资料原题','year':'2025—2026学年','explanation':'','keywords':[],'keywordFallback':True,'importance':''
    })
items.sort(key=lambda x:(x['chapterNo'],int(x['id'].split('-')[-1])))
(BASE/'items-raw.json').write_text(json.dumps(items,ensure_ascii=False,indent=1),encoding='utf-8')
from collections import Counter
print('total',len(items))
print('by chapter',Counter(x['chapterNo'] for x in items))
print('by type',Counter(x['type'] for x in items))
print('empty stem',sum(1 for x in items if not x['stem']))
print('bad',[(x['id'],x['type'],x['ans'])[:20] for x in items if x['type'] in ('single','multi','judge') and not x['ans']][:10])
