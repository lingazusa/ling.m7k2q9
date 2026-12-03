import json,re,html,sys
sys.path.insert(0,'/home/claude/guide')
from names import NAMES
from impact_notes import N
keys=sorted(NAMES,key=len,reverse=True);KANA='゠-ヿ'
rx=re.compile('|'.join('(?<![%s])'%KANA+re.escape(k)+'(?![%s])'%KANA for k in keys))
def nm(t):
    t=html.escape(t,quote=False)
    return rx.sub(lambda m:'<b class="n" data-jp="%s">%s</b>'%(html.escape(m.group(0)),html.escape(NAMES[m.group(0)])) if NAMES[m.group(0)]!=m.group(0) else m.group(0),t)
used=set()
for f in sys.argv[1:]:
    D=json.load(open(f))
    for s in D:
        tn=['']*len(s['tl'])
        for i,x in enumerate(s['tl']):
            t=re.sub('<[^>]+>','',x)
            for (sid,frag),note in N.items():
                if sid==s['id'] and frag in t and not tn[i]:
                    tn[i]=nm(note);used.add((sid,frag))
        s['tn']=tn if any(tn) else []
    json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print('unused:',[k for k in N if k not in used])
