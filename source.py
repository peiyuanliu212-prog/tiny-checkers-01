import json,os,sys
from urllib.request import urlopen,Request

U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
BIG=100000
BUDGET=48000
WIN=50000

J=[[] for _ in range(32)];JB=[[] for _ in range(32)];JW=[[] for _ in range(32)]
SB=[[] for _ in range(32)];SW=[[] for _ in range(32)];SK=[[] for _ in range(32)]
POS=[[0]*32 for _ in range(5)]
MV=[0,100,260,-100,-260]
VV=[0,100,260,100,260]
ADV=[0,0,2,4,7,11,16,0]
for s in range(32):
    r=s>>2;f=(s&3)*2+(r&1)
    for d in range(4):
        dr=1 if d<2 else -1
        df=-1 if d&1==0 else 1
        r1=r+dr;f1=f+df;r2=r+2*dr;f2=f+2*df
        t1=r1*4+((f1-(r1&1))>>1)
        if 0<=r1<8 and 0<=f1<8:
            if d<2:SB[s].append(t1)
            else:SW[s].append(t1)
            SK[s].append(t1)
        if 0<=r2<8 and 0<=f2<8:
            p=(t1,r2*4+((f2-(r2&1))>>1))
            J[s].append(p)
            if d<2:JB[s].append(p)
            else:JW[s].append(p)
    a=ADV[r]
    if 2<=r<=5 and 2<=f<=5:a+=3
    if f==0 or f==7:a-=1
    if r==0:
        if f==2 or f==6:a+=8
        elif f==4:a+=4
    POS[1][s]=a
    a=ADV[7-r]
    if 2<=r<=5 and 2<=f<=5:a+=3
    if f==0 or f==7:a-=1
    if r==7:
        if f==2 or f==6:a+=8
        elif f==4:a+=4
    POS[3][s]=-a
    a=3*(min(f,7-f)+min(r,7-r))-6
    POS[2][s]=a
    POS[4][s]=-a

def ev(b):
    m=0;p=0;n=0
    for s,v in enumerate(b):
        if v:
            n+=1
            m+=MV[v]
            p+=POS[v][s]
    return m+p+int(m*(24-n)/96)

def gencap(b,sq,pc,path,caps,out):
    if pc==1:a=JB[sq]
    elif pc==3:a=JW[sq]
    else:a=J[sq]
    ext=False
    for mid,land in a:
        t=b[mid]
        if not t or (t<3)==(pc<3):continue
        if b[land]:continue
        b[sq]=0;b[mid]=0;b[land]=pc
        path.append(land);caps.append(mid)
        if (pc==1 and land>27) or (pc==3 and land<4):
            b[land]=pc+1
            out.append((path[:],caps[:]))
            ext=True
            b[land]=pc
        elif gencap(b,land,pc,path,caps,out):
            ext=True
        b[land]=0;b[mid]=t;b[sq]=pc
        path.pop();caps.pop()
    if not ext and len(path)>1:
        out.append((path[:],caps[:]))
        ext=True
    return ext

def gen(b,side,only=False):
    ms=[]
    sg=side>0
    for s,v in enumerate(b):
        if v and (v<3)==sg:
            if v==1:a=JB[s]
            elif v==3:a=JW[s]
            else:a=J[s]
            for mid,land in a:
                t=b[mid]
                if t and (t<3)!=sg and not b[land]:
                    gencap(b,s,v,[s],[],ms)
                    break
    if ms or only:return ms
    for s,v in enumerate(b):
        if v and (v<3)==sg:
            if v==1:a=SB[s]
            elif v==3:a=SW[s]
            else:a=SK[s]
            for t in a:
                if not b[t]:ms.append(([s,t],[]))
    return ms

def do(b,mv):
    path,caps=mv
    f=path[0];pc=b[f];t=path[-1]
    b[f]=0
    vs=[b[m] for m in caps]
    for m in caps:b[m]=0
    if (pc==1 and t>27) or (pc==3 and t<4):b[t]=pc+1
    else:b[t]=pc
    return (f,pc,caps,vs,t)

def undo(b,st):
    f,pc,caps,vs,t=st
    b[t]=0;b[f]=pc
    for i in range(len(caps)):b[caps[i]]=vs[i]

TT={}
H={}
K=[[None,None] for _ in range(20)]
nod=0

class A(Exception):pass

def qs(b,side,alpha,beta,ply):
    global nod
    nod+=1
    if nod>BUDGET:raise A
    ms=gen(b,side,True)
    if not ms:return ev(b)*side
    def key(mv):
        v=0
        for m in mv[1]:
            v+=VV[b[m]]
        return v+len(mv[1])
    ms.sort(key=key,reverse=True)
    for mv in ms:
        st=do(b,mv)
        sc=-qs(b,-side,-beta,-alpha,ply+1)
        undo(b,st)
        if sc>alpha:alpha=sc
        if alpha>=beta:break
    return alpha

def ne(b,side,depth,alpha,beta,ply,quiet,total):
    global nod
    nod+=1
    if nod>BUDGET:raise A
    if depth<=0:return qs(b,side,alpha,beta,ply)
    if quiet>39 or total>399:return 0
    key=bytes(b)
    e=TT.get(key)
    ttm=None
    if e:
        ttm=e[3]
        if e[0]>=depth:
            if e[1]==0:return e[2]
            if e[1]==1:
                if e[2]>alpha:alpha=e[2]
            elif e[2]<beta:beta=e[2]
            if alpha>=beta:return e[2]
    ms=gen(b,side)
    if not ms:return -BIG+ply
    kills=K[ply]
    def key(mv):
        if mv==ttm:return 1<<30
        cs=mv[1]
        if cs:
            v=1000+10*len(cs)
            for m in cs:
                v+=VV[b[m]]
            return v
        if kills[0] is not None and mv==kills[0]:return 970
        if kills[1] is not None and mv==kills[1]:return 960
        p=mv[0][-1]
        v=b[mv[0][0]]
        if (v==1 and p>27) or (v==3 and p<4):return 980
        return H.get((mv[0][0],p),0)
    ms.sort(key=key,reverse=True)
    a0=alpha
    best=-BIG*2
    bm=ms[0]
    i=0
    for mv in ms:
        cap=1 if mv[1] else 0
        st=do(b,mv)
        q=0 if cap else quiet+1
        if i==0:
            sc=-ne(b,-side,depth-1,-beta,-alpha,ply+1,q,total+1)
        else:
            sc=-ne(b,-side,depth-1,-alpha-1,-alpha,ply+1,q,total+1)
            if alpha<sc<beta:
                sc=-ne(b,-side,depth-1,-beta,-alpha,ply+1,q,total+1)
        undo(b,st)
        i=1
        if sc>best:
            best=sc;bm=mv
            if sc>alpha:
                alpha=sc
                if alpha>=beta:
                    if not cap:
                        if kills[0]!=mv:
                            kills[1]=kills[0];kills[0]=mv
                        H[(mv[0][0],mv[0][-1])]=H.get((mv[0][0],mv[0][-1]),0)+depth*depth
                    break
    TT[key]=(depth,0 if best<=a0 else (2 if best>=beta else 1),best,bm)
    return best

def choose(b,side,quiet,total):
    global nod
    ms=gen(b,side)
    if len(ms)<2:return ms[0]
    if len(TT)>150000:TT.clear()
    best=ms[0];prev=None
    nod=0
    for d in range(1,10):
        try:
            alpha=-BIG*2
            bm=None;i=0
            order=ms if prev is None else [prev]+[m for m in ms if m!=prev]
            for mv in order:
                bb=b[:]
                do(bb,mv)
                q=0 if mv[1] else quiet+1
                if i==0:
                    sc=-ne(bb,-side,d-1,-BIG*2,-alpha,1,q,total+1)
                else:
                    sc=-ne(bb,-side,d-1,-alpha-1,-alpha,1,q,total+1)
                    if alpha<sc<BIG*2:
                        sc=-ne(bb,-side,d-1,-BIG*2,-alpha,1,q,total+1)
                i=1
                if sc>alpha:alpha=sc;bm=mv
        except A:
            break
        best=bm;prev=bm
        if alpha>WIN:break
    return best

def mvstr(mv):
    return "".join(chr(97+((s&3)*2+((s>>2)&1)))+str((s>>2)+1) for s in mv[0])

def post(p,body):
    r=Request(U+p,json.dumps(body).encode(),{"content-type":"application/json"})
    return json.load(urlopen(r))

while True:
    g=post("/game",{})
    if g["status"]=="done":break
    while g["status"]=="your_move":
        pos=g["position"].split()
        b=[0]*32
        for i,c in enumerate(pos[0]):
            b[i]=".bBwW".index(c)
        side=1 if pos[1]=="b" else -1
        mv=choose(b,side,int(pos[2]),g["plies"])
        t=mvstr(mv)
        if t not in g["legal_moves"]:
            mine=set(mvstr(m) for m in gen(b,side))
            sys.stderr.write("MISMATCH ours=%s env=%s\n"%(sorted(mine),sorted(g["legal_moves"])))
            t=g["legal_moves"][0]
        g=post("/move",{"game":g["game"],"move":t})
    sys.stderr.write("game %s %s %s\n"%(g.get("game"),g.get("outcome"),g.get("reason")))
sys.stderr.write("done %s/%s/%s\n"%(g.get("wins"),g.get("draws"),g.get("losses")))
