"""python render.py alice SHOT OUTDIR first last step W H samples     Alice alone on a see-through background"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from rig import *
def go(out,pics,W,H,sp,each,fast=None):
    """pictures that move fast (fast: number of extra moments per picture) are drawn several times inside half a sixtieth of a second"""
    os.makedirs(out,exist_ok=True);r.resolution_x,r.resolution_y=W,H
    for i in pics:
        n=(fast or{}).get(i,0)
        for j in range(n+1):
            fp=f'{os.path.abspath(out)}/{i:04d}'+(f'_{j}' if j else '')+'.png'
            if os.path.exists(fp):continue
            cy.samples=max(3,round(sp/(1+n*.5)));each(i+j/(n+1)*.62);r.filepath=fp;bpy.ops.render.render(write_still=True)
def joints(X,i):a=int(i);q=i-a;return X[a] if q==0 else[u*(1-q)+v*q for u,v in zip(X[a],X[min(a+1,len(X)-1)])]
def fast(shot,limit=(38,80,150)):
    """how many extra moments every picture needs: from the way hands, feet and head travel on the screen (1920 wide)"""
    from mathutils import Vector as V;away=shot=='B';c=CAMS[shot];p=D(90+c['pitch']);Mi=(Matrix.Translation(c['loc'])@Euler((p,0,0)).to_matrix().to_4x4()).inverted();o={}
    def dots(i):
        P=DA.pose(shot,i);M0,T,G,hip,pel,s=frame(P,away,big=DA.BIG[shot]);L=[G['head']@V((0,0,z)) for z in(0,12)];M=np.array(T)
        for n,g in(('la',1),('ra',-1)):
            U,F=[unit(np.array([v[0]*g,-v[1],v[2]])) for v in P[n]];sh=(M@np.array([g*5.5,0,10,1]))[:3];st=float(P['st'+n[0]] if 'st'+n[0] in P else P['stretch']);L.append(M0@V(sh+(U*6+F*6)*st))
        for f in('fl','fr'):L.append(M0@V((s*P[f][0],-P[f][1],P[f][2])))
        return np.array([(lambda q:(q.x/max(2,-q.z),q.y/max(2,-q.z)))(Mi@v) for v in L])*c['f']*1.875
    if os.environ.get('NOFAST'):return o
    for i in range(DA.NA if shot=='A' else DA.NB):v=np.linalg.norm(dots(i+.62)-dots(i),axis=1).max();o[i]=sum(v>l for l in limit)+(v>150)
    return o
def alice(shot,out,pics,W,H,sp):
    away=shot=='B';HAT[:]=(7,.8) if away else (17,1.7);O=player('alice');C=(tails() if away else [])+curl();camera(shot);lights(shot);wd.cycles.sampling_method='NONE';X=swing(C,shot,away,max(pics)+1,big=DA.BIG[shot])
    def each(i):
        P=DA.pose(shot,i);eyes('alice',O,DA.eyes(shot,i));G=put(O,P,'alice',away,big=DA.BIG[shot])
        for c,x in zip(C,joints(X,i)):c.x=x;c.show(G)
    go(out,pics,W,H,sp,each,fast(shot))
if __name__=='__main__':
    k=sys.argv[1];n=[int(v) for v in sys.argv[4:10]]
    if k=='alice':alice(sys.argv[2],sys.argv[3],list(range(n[0],n[1]+1,n[2])),*n[3:])
