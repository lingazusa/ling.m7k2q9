import re,json,html,glob,sys
sys.path.insert(0,'/home/claude/guide')
from names import NAMES
SP={'熱血':'熱血','魂':'魂','必中':'必中','閃避':'ひらめき','集中':'集中','加速':'加速','鐵壁':'鉄壁','氣合':'気合','激勵':'激励','覺醒':'覚醒','幸運':'幸運','努力':'努力','挑發':'挑発','擾亂':'かく乱','隱身':'隠れ身','手下留情':'てかげん','愛':'愛','信賴':'信頼'}
keys=sorted(NAMES,key=len,reverse=True);KANA='゠-ヿ'
rx=re.compile('|'.join('(?<![%s])'%KANA+re.escape(k)+'(?![%s])'%KANA for k in keys))
def nm(t):
    t=html.escape(t,quote=False)
    t=rx.sub(lambda m:'<b class="n" data-jp="%s">%s</b>'%(html.escape(m.group(0)),html.escape(NAMES[m.group(0)])) if NAMES[m.group(0)]!=m.group(0) else m.group(0),t)
    return re.sub(r'【(.+?)】',lambda m:('<b class="n sp" data-jp="%s">【%s】</b>'%(SP[m.group(1)],m.group(1))) if SP.get(m.group(1),m.group(1))!=m.group(1) else '<b class="sp">【%s】</b>'%m.group(1),t)
BATTLE={}
for f in sorted(glob.glob('battles/*.txt')):
    for blk in re.split(r'^=== ',open(f).read(),flags=re.M)[1:]:
        head,_,body=blk.partition('\n')
        cid,_,anc=head.partition('>')
        BATTLE.setdefault(cid.strip(),[]).append((anc.strip(),[l for l in body.split('\n') if l.strip()!='@']))
CH={};ORDER=[]
for f in sorted(glob.glob('ch/*.txt')):
    for blk in re.split(r'^=== ',open(f).read(),flags=re.M)[1:]:
        head,_,body=blk.partition('\n')
        cid,_,title=head.partition('|');cid=cid.strip();title=title.strip()
        paras=[];choices=[];auto=[];part=''
        for ln in body.split('\n'):
            s=ln.strip()
            if s.startswith('@auto'):
                m=re.match(r'@auto\s+(\S+)\s*->\s*(\S+)',s);auto.append([m.group(1),m.group(2)]);continue
            if s.startswith('@part'):part=s[5:].strip();continue
            if s.startswith('@'):
                cond=''
                mm=re.match(r'@\?(\S+)\s+(.*)',s)
                if mm: cond=mm.group(1); s='@ '+mm.group(2)
                m=re.match(r'@\s*(.+?)\s*->\s*(\S+)((?:\s+[+-]\S+)*)\s*(?:\[(.+)\])?$',s)
                txt,tgt,fl,note=m.groups()
                choices.append(dict(t=nm(txt),to=tgt,set=[x[1:] for x in fl.split() if x[0]=='+'],unset=[x[1:] for x in fl.split() if x[0]=='-'],note=nm(note or ''),if_=cond));continue
            paras.append(s)
        for anc,lines in BATTLE.get(cid,[]):
            idx=next((i for i,s in enumerate(paras) if s.startswith(anc) or (s.startswith('?') and s.split(' ',1)[-1].startswith(anc))),None)
            if idx is None: print('ANCHOR NOT FOUND',cid,anc); continue
            paras[idx+1:idx+1]=['']+lines+['']
        out=[];buf=[]
        def flush(cond):
            if buf: out.append([cond,nm(' '.join(buf))]); buf.clear()
        cond=''
        for s in paras+['']:
            m=re.match(r'^\?(!?[\w&!-]+)\s+(.*)',s)
            if m: flush(cond); out.append([m.group(1),nm(m.group(2))]); continue
            if s=='': flush(''); continue
            buf.append(s)
        CH[cid]=dict(t=nm(title),part=part,p=out,c=choices,a=auto);ORDER.append(cid)
missing=sorted({c['to'] for v in CH.values() for c in v['c']}|{a[1] for v in CH.values() for a in v['a']}-set(CH))
json.dump(dict(order=ORDER,ch=CH),open('site/story.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(CH),'chapters; missing targets:',[m for m in missing if m not in CH])
