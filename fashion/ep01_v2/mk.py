import json
L=[(0,[(.12,2.25,"₹5,000 ki shirt, phir bhi sasta look?"),(2.4,3.9,"Wajah? Ye 5 GALTIYAN!")])]
R=[("Ek! Dheeli fitting","Shoulder seam, seedha kandhe par!"),("Do! Bada logo","Asli premium chillata nahi!"),("Teen! Gande joote","Poora look wahin khatam!"),("Chaar! Belt brown, joote black?","Dono ka rang ek rakhiye!"),("Paanch! Silvatein","Iron nahi, toh impression nahi!")]
for i,(a,b) in enumerate(R):s=4+3*i;L.append((s,[(s+.12,s+1.4,a),(s+1.5,s+2.95,b)]))
L.append((19,[(19.12,19.95,"Paanchon theek,"),(19.95,21.4,"toh simple shirt bhi PREMIUM!")]))
L.append((21.5,[(21.62,22.4,"SAVE kijiye,"),(22.4,24.5,"aur Brandwale Bhaiya ko FOLLOW kijiye!")]))
json.dump({'lines':[l for _,l in L],'total':25.0},open('timing.json','w'),ensure_ascii=False)
s=open('render.py').read()
def r(a,b):
    global s
    assert a in s,a[:50];s=s.replace(a,b)
r("d=LN[0][1][0]+.9","d=LN[0][1][0]+.35")
r("k,a=pop(lt,1.0+i*.2)","k,a=pop(lt,.75+i*.17)")
r("if i and lt<.2:c.translate(70*(1-eo(lt/.2)),0)","""b=(t%.5)/.5;z=1+(.02 if t>=4 else .01)*math.exp(-b*6)+.012*min(lt,3)/3
    c.translate(W/2,945);c.scale(z,z);c.translate(-W/2,-945)
    if i and lt<.22:c.translate((260 if i%2 else -260)*(1-eo(lt/.22)),0);c.rotate((.03 if i%2 else -.03)*(1-eo(lt/.22)))""")
r("('Logo chillata hai','Plain = classy')","('Logo chillata hai','Plain = premium')");r("('Pehla impression kharab','Saaf = sharp')","('Look khatam','Saaf = sharp')")
open('render.py','w').write(s)
