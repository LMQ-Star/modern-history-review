import json,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
base=Path(r'F:\沛沛文件\modern-history-review\sources\xuexitong\private')
items=json.load(open(base/'items-raw.json',encoding='utf-8'))
for n in [1,2,3,4,5,6,7,9,10]:
    sub=[x for x in items if x['chapterNo']==n]
    (base/f'items-ch{n}.json').write_text(json.dumps(sub,ensure_ascii=False,indent=1),encoding='utf-8')
    print(n,len(sub),'chars',len((base/f'items-ch{n}.json').read_text(encoding='utf-8')))
