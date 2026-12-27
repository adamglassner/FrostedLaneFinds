import sys,time; sys.path.insert(0,'.')
from items import *
names=sorted(REG); part=int(sys.argv[1]); names=names[part*36:(part+1)*36]; lying=len(sys.argv)>2
reset(); setup(1440,960,14,exposure=.6)
cols=9
for i,n in enumerate(names):
    g=build(n,lying); s=.8/max(g.size); g.root.scale=(s,)*3; g.root.location=((i%cols)*1.02,(i//cols)*1.0*0,0); g.root.location=((i%cols)*1.02,0,-(i//cols)*1.08)
    box(1,.6,.03,wood("#8a7358"),((i%cols)*1.02,0.1,-(i//cols)*1.08-.03))
box(12,.05,8,paint("#8f8a80"),(4,.5,-5))
area((2,-4,3),(4,0,-1),3,500,"#fff0dc"); area((9,-3,0),(4,0,-1),2,150,"#c8dcff"); world("#a0a8b8",.4)
camera((4.08,-14,-1.1),(4.08,0,-1.25),54)
print(names); render("/tmp/sheet%d.png"%part)
