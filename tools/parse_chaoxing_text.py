import re, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
BASE=Path(r'F:\沛沛文件\modern-history-review\sources\xuexitong\private')
TYPE={'单选题':'single','多选题':'multi','填空题':'fill','判断题':'judge'}
CHAPTERS={
 1:'进入近代后中华民族的磨难与抗争', 2:'不同社会力量对国家出路的早期探索', 3:'辛亥革命与君主专制制度的终结',
 4:'中国共产党成立和中国革命新局面', 5:'中国革命的新道路', 6:'中华民族的抗日战争', 7:'为建立新中国而奋斗',
 8:'中华人民共和国的成立与中国社会主义建设道路的探索', 9:'改革开放与中国特色社会主义的开创和发展', 10:'中国特色社会主义进入新时代'
}
CN='一二三四五六七八九十'
sec_re=re.compile(r'^([一二三四五六七八九十]+)\.\s*(单选题|多选题|填空题|判断题)（共(\d+)题，([\d.]+)分）')
q_re=re.compile(r'^(\d+)\.\s*\((单选题|多选题|填空题|判断题)\)(.*)$')
opt_re=re.compile(r'^([A-H])[.、．]\s*(.*)$')

def parse_file(n, filename=None):
    text=(BASE/(filename or f'chapter{n}.txt')).read_text(encoding='utf-8').replace('\r\n','\n').replace('\r','\n')
    lines=text.splitlines()
    sections=[]; cur=None; qs=[]; i=0
    while i<len(lines):
        line=lines[i].strip()
        m=sec_re.match(line)
        if m:
            cur={'type':TYPE[m.group(2)],'declared':int(m.group(3)),'index':-1}
            sections.append(cur); i+=1; continue
        m=q_re.match(line)
        if m and cur:
            num=int(m.group(1)); qt=TYPE[m.group(2)]
            pts=1.0
            pm=re.search(r'\((\d+(?:\.\d+)?)分\)',line)
            if pm: pts=float(pm.group(1))
            inline=re.sub(r'^(单选题|多选题|填空题|判断题)\s*\(\d+(?:\.\d+)?分\)\s*','',m.group(3).strip())
            i+=1; block=[]
            while i<len(lines):
                if q_re.match(lines[i].strip()) or sec_re.match(lines[i].strip()): break
                block.append(lines[i]); i+=1
            qs.append(parse_block(num,qt,pts,((inline+'\n') if inline else '')+'\n'.join(block)))
            continue
        i+=1
    return sections,qs

def parse_block(num,qt,pts,block):
    lines=block.splitlines()
    stem=[]; opts=[]; answers=[]; blanks=[]; mode='stem'; in_correct=False
    for raw in lines:
        l=raw.strip()
        if not l: continue
        if l.startswith('我的答案'):
            mode='answer'; continue
        if l.startswith('正确答案'):
            mode='correct'; continue
        if l in ('AI讲解','答案解析：','答案解析:'): continue
        if re.match(r'^\d+(\.\d+)?分$',l): continue
        if mode in ('answer','correct') and qt=='fill':
            bm=re.match(r'^\((\d+)\)\s*(.*)$',l)
            if bm:
                blanks.append((int(bm.group(1)),bm.group(2).strip()))
            elif blanks and blanks[-1][1]=='':
                blanks[-1]=(blanks[-1][0],l)
            continue
        if mode in ('answer','correct'):
            if '正确答案' in l:
                # single-line answer
                m=re.search(r'正确答案[:：]\s*([A-H]+)',l)
                if m: answers.append(m.group(1))
            continue
        om=opt_re.match(l)
        if om:
            mode='opts'
            opts.append([om.group(1),om.group(2).strip()])
        elif mode=='stem':
            stem.append(l)
        elif mode=='opts':
            if opts: opts[-1][1]=(opts[-1][1]+' '+l).strip()
    # answers from full block
    am=re.search(r'正确答案[:：]\s*([A-H]+)',block)
    corr=am.group(1) if am else ''
    if qt=='judge':
        tm=re.search(r'正确答案[:：]\s*([对错正确错误]+)',block)
        corr=tm.group(1) if tm else ''
        opts=[['A','正确'],['B','错误']]
    if qt=='fill':
        # only take corrected section, last occurrence
        after=block.split('正确答案')[-1]
        pairs=re.findall(r'\((\d+)\)\s*([^\n]+)',after)
        # regex fails if answer on next line; handle linewise
        if not pairs:
            arr=[]
            for line in after.splitlines():
                mm=re.match(r'^\((\d+)\)\s*(.*)$',line.strip())
                if mm: arr.append((int(mm.group(1)),mm.group(2).strip()))
            pairs=arr
        pairs=[(k,v.strip()) for k,v in pairs if v.strip()]
        # alternatives may be separated by Chinese/English semicolon
        clean=[]
        for k,v in pairs:
            if k in [x[0] for x in clean]: continue
            clean.append((k,v))
    stem_text=re.sub(r'^(单选题|多选题|填空题|判断题)\s*\(\d+(?:\.\d+)?分\)\s*','',' '.join(stem).strip())
    if qt=='fill':
        clean=sorted(clean)
        by_blank=[]
        for k,v in clean:
            variants=[x.strip() for x in re.split(r'[;；]',v) if x.strip()]
            if variants: by_blank.append({'index':k,'variants':variants})
        primary='|'.join(b['variants'][0] for b in by_blank)
        return {'number':num,'type':qt,'points':pts,'stem':stem_text,'options':[],
                'ans':primary,'correctText':'; '.join(v for k,v in clean),
                'accepted':[v for k,v in clean],'blanks':by_blank,'_raw':block}
    return {'number':num,'type':qt,'points':pts,'stem':stem_text,
            'options':[x[1] for x in opts], 'optionKeys':[x[0] for x in opts],
            'ans':corr,'correctAnswer':corr,'correctText':'','_raw':block}

allq=[]; report=[]
for n in [2,3,4,5,6,7,9,10]:
    sections,qs=parse_file(n)
    report.append((n,len(qs),sum(s['declared'] for s in sections),[(s['type'],s['declared']) for s in sections]))
    for q in qs:
        q['chapterNo']=n; q['chapter']=f'第{n}章 {CHAPTERS[n]}'; q['id']=f'mh-ch{n}-{q["number"]:03d}'
        q.pop('_raw',None)
        allq.append(q)
# 洋务运动随堂测试（学习通第 11 个作业）
yw_sections, yw_qs = parse_file(2, 'yangwu.txt')
report.append(('洋务', len(yw_qs), sum(s['declared'] for s in yw_sections), [(s['type'], s['declared']) for s in yw_sections]))
for q in yw_qs:
    q['chapterNo']=2; q['chapter']=f'第2章 {CHAPTERS[2]}'; q['topic']='洋务运动'
    q['id']=f'mh-yw-{q["number"]:03d}'; q['source']='学习通《中国近现代史纲要》洋务运动随堂测试'
    q['assignment']='洋务运动随堂测试'
    q.pop('_raw',None); allq.append(q)
out=BASE/'chapters-2-10.json'
out.write_text(json.dumps(allq,ensure_ascii=False,indent=1),encoding='utf-8')
for n,c,d,secs in report: print('chapter',n,'parsed',c,'declared',d,'sections',secs)
print('total',len(allq))
from collections import Counter
print(Counter(q['type'] for q in allq))
bad=[q['id'] for q in allq if not q['stem'] or (q['type'] in ('single','multi','judge') and not q['ans']) or (q['type']=='fill' and not q['ans'])]
print('bad',bad[:50],len(bad))
