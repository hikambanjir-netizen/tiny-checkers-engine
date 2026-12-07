import os,json,urllib.request as U
ST=[];EB=[];EK=[]
AV=(0,3,6,10,16,24,36,52)
for i in range(32):
 r,f=i//4,2*(i%4)+(i//4&1)
 ST.append(tuple((r+dr)*4+(f+df)//2 if 0<=r+dr<8 and 0<=f+df<8 else -1 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1))))
 EB.append(100+AV[r]+(4 if f in(3,4) else 2 if f in(2,5) else 0))
 EK.append(290+(min(r,7-r)+min(f,7-f))*2)
NM=["abcdefgh"[2*(i%4)+(i//4&1)]+str(i//4+1) for i in range(32)]
E2=[EB[(7-i//4)*4+i%4] for i in range(32)]
OWN={1:(1,2),-1:(3,4)}
DIRS={1:(0,1),3:(2,3),2:(0,1,2,3),4:(0,1,2,3)}
INF=10**7
TT={}
ND=[0]
def _cap(b,i,p,s,path,out):
 fd=False
 for d in DIRS[p]:
  m=ST[i][d]
  if m<0:continue
  l=ST[m][d]
  if l<0 or b[l] or b[m] not in OWN[-s]:continue
  fd=True;k=b[m];b[m]=0;b[i]=0;b[l]=p
  if p in(1,3) and l//4==(7 if s==1 else 0):out.append(path+[l])
  elif not _cap(b,l,p,s,path+[l],out):out.append(path+[l])
  b[m]=k;b[i]=p;b[l]=0
 return fd
def caps(b,s):
 out=[]
 for i in range(32):
  if b[i] in OWN[s]:_cap(b,i,b[i],s,[i],out)
 return out
def quiets(b,s):
 out=[]
 for i in range(32):
  p=b[i]
  if p in OWN[s]:
   for d in DIRS[p]:
    t=ST[i][d]
    if t>=0 and not b[t]:out.append([i,t])
 return out
def moves(b,s):
 c=caps(b,s)
 return c if c else quiets(b,s)
def apply(b,mv):
 p=b[mv[0]];b[mv[0]]=0;t=False
 for a,c in zip(mv,mv[1:]):
  if abs(c//4-a//4)==2:
   for m in ST[a]:
    if m>=0 and c in ST[m]:b[m]=0;t=True
 b[mv[-1]]=p+(1 if p in(1,3) and mv[-1]//4==(7 if p==1 else 0) else 0)
 return t
def ev(b,s):
 t=0
 for i,p in enumerate(b):
  if p==1:t+=EB[i]
  elif p==3:t-=E2[i]
  elif p==2:t+=EK[i]
  elif p==4:t-=EK[i]
 return t*s
def qs(b,s,al,be,nc,qd):
 ND[0]+=1
 if nc>=40:return 0
 c=caps(b,s)
 if not c:return ev(b,s) if quiets(b,s) else 1-INF
 if qd<=0:return ev(b,s)
 B=1-INF
 for mv in c:
  n=b[:];t=apply(n,mv);v=-qs(n,-s,-be,-al,0 if t else nc+1,qd-1)
  if v>B:B=v
  if B>al:al=B
  if al>=be:break
 return B
def ab(b,s,dep,al,be,nc):
 ND[0]+=1
 if nc>=40:return 0
 if dep<=0:return qs(b,s,al,be,nc,24)
 ms=moves(b,s)
 if not ms:return 1-INF
 tm=TT.get((bytes(b),s))
 if tm:ms.sort(key=lambda mv:0 if mv==tm else 1)
 B=1-INF;bm=None
 for mv in ms:
  n=b[:];t=apply(n,mv);v=-ab(n,-s,dep-1,-be,-al,0 if t else nc+1)
  if v>B:B=v;bm=mv
  if B>al:al=B
  if al>=be:break
 TT[(bytes(b),s)]=bm
 return B
def choose(b,s,nc,legal):
 TT.clear()
 bn={"".join(NM[i] for i in mv):mv for mv in moves(b,s)}
 cand=[n for n in bn if n in legal] or list(bn)
 if len(cand)==1:return cand[0]
 best=cand[0];dep=1
 while dep<=40:
  ND[0]=0;sc=[];al=-INF
  for n in cand:
   nb=b[:];t=apply(nb,bn[n]);v=-ab(nb,-s,dep-1,-INF,-al,0 if t else nc+1)
   sc.append((v,n))
   if v>al:al=v
  sc.sort(reverse=True);cand=[n for _,n in sc];best=cand[0]
  if ND[0]>9000:break
  dep+=1
 return best
CH={".":0,"b":1,"B":2,"w":3,"W":4}
URL=os.environ["MAKEFUN_ENV_URL"]
def post(pth,o):
 q=U.Request(URL+pth,data=json.dumps(o).encode(),headers={"Content-Type":"application/json"})
 with U.urlopen(q) as r:return json.loads(r.read())
st=post("/game",{})
while st.get("status")!="done":
 if st["status"]=="over":
  st=post("/game",{});continue
 t=st["position"].split();b=[CH[c] for c in t[0]]
 try:mv=choose(b,1 if t[1]=="b" else -1,int(t[2]),set(st["legal_moves"]))
 except Exception:mv=st["legal_moves"][0]
 st=post("/move",{"game":st["game"],"move":mv})
