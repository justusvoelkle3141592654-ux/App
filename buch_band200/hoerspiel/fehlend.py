import os,sys
sys.path.insert(0,'/home/user/App/buch_band200/hoerspiel')
import stapel
for k in range(2,16):
    f=[nr for nr,r,t in stapel.zeilen(k) if not os.path.exists(f'/home/user/App/buch_band200/hoerspiel/stimmen/{k:02d}/{nr:03d}.wav')]
    if f: print(k,f)
