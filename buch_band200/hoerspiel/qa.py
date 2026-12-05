import os,sys,re,difflib
sys.path.insert(0,'/home/user/App/buch_band200/hoerspiel')
import stapel
from zerlegen import modell, lade, norm
sc={}
for l in open('/tmp/claude-0/hs/ernte.log'):
    p=l.split()
    if len(p)==3 and '/' in p[1]: sc[p[1]]=float(p[2])
txt={f'{k:02d}/{nr:03d}':(r,t) for k in range(2,16) for nr,r,t in stapel.zeilen(k)}
schlecht=[]
for i,(r,t) in txt.items():
    f=f'stimmen/{i}.wav'
    if not os.path.exists(f): schlecht.append((i,r,'FEHLT',t)); continue
    if sc.get(i,1)>=0.75: continue
    seg,_=modell().transcribe(lade(f,16000),language='de',beam_size=5,condition_on_previous_text=False)
    h=' '.join(s.text for s in seg)
    q=difflib.SequenceMatcher(a=[norm(w) for w in t.split()],b=[norm(w) for w in h.split()]).ratio()
    if q<0.7: schlecht.append((i,r,round(q,2),t+'  ||  '+h))
for s in schlecht: print(*s,sep=' | ')
