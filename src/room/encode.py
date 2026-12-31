# render.py가 만든 F-*.npy를 public/room 의 webp로 바꾼다: python encode.py <npy 폴더> <public/room> [이름...]
import numpy as np,sys,os
from PIL import Image
src,out,only=sys.argv[1],sys.argv[2],sys.argv[3:]
L=lambda n:np.load(f'{src}/F-{n}.npy').astype('f')
def tone(c): return np.clip(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0,1)**(1/2.2)
def save(a,n,q=90): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f'{out}/{n}.webp',quality=q,method=6)
def layer(n):
    a=L(n); d=n.endswith('depth')
    a=np.clip(a,0,1) if d else np.cbrt(np.clip(a,0,4)/4)+np.random.default_rng(1).uniform(-.5,.5,a.shape)/255
    save(a,n,92 if d else 97)
for n in only or [f'{f}-{k}' for f in('wide','tall') for k in('lamp','moon','accent','depth','day','sky')]+['still','close','made']:
    if n=='still':
        for f in('wide','tall'):
            z=lambda a:a[int(a.shape[0]*.0175):-int(a.shape[0]*.0175),int(a.shape[1]*.0175):-int(a.shape[1]*.0175)]
            save(tone(z(L(f+'-lamp')+.3*L(f+'-moon')+.08*L(f+'-accent'))),f'still-{f}-night',84); save(tone(z(L(f+'-day'))),f'still-{f}-day',84)
    elif n=='close':
        for k in('books','keys','ring'): save(tone(L('close-'+k)),'close-'+k,88)
    elif n=='made':
        for k,g in(('lamp',1),('moon',1.5),('day',1)): im=(tone(L('wide-'+k)*g)[130:930,860:1660]*255).astype('u1'); Image.fromarray(im).resize((640,640),3).save(f'{out}/made-{k}.webp',quality=86,method=6)
    else: layer(n)
