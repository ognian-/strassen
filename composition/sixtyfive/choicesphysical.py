"""Replay all linear extensions of retained term histories, charging each exterior action."""

from ._write import emit
from .choicescommute import CPP as PRE
from .choicescommute import encode, execute, inputs, s

CHECK = r"""
struct Move{int n,p[3];};
struct Record{
 int counts[4]{};
 long long states=0;
 int depth=0;
} stats[335];
constexpr int W=700;
int N,col[W],held[W],stock[W],due[W],goal[W];
Move call[16],paid[130],exterior[335][4];
int tally65=0,current=0,threshold=0,maxdepth=0,cap=0;
M pred[130],child[130],allsel=0,initial=0;
int selected[130];
void read(Move& x){cin>>x.n>>x.p[0]>>x.p[1]>>x.p[2];}
void setup(){
 cin>>N;assert(N<W);
 for(int i=0;i<N;i++){cin>>col[i]>>stock[i]>>goal[i];held[col[i]]+=stock[i];}
 for(auto& q:paid)read(q);
 for(auto& q:call)read(q);
 for(auto& a:exterior)for(auto& q:a)read(q);
}
bool present(const Move& x){
 for(int i=0;i<x.n;i++)if(!stock[x.p[i]])return false;
 return true;
}
bool legal(const Move& x){
 if(!present(x))return false;
 for(int i=x.n;i<3;i++){
   int u=col[x.p[i]];
   if(held[u]&&u!=col[x.p[0]]&&(x.n==1||u!=col[x.p[1]]))return false;
 }
 return true;
}
void act(const Move& x,int dir){
 for(int i=0;i<3;i++){
   int t=x.p[i],a=i<x.n?-dir:dir;
   stock[t]+=a;held[col[t]]+=a;
 }
}
int advance(int k){while(k<16&&legal(call[k]))act(call[k++],1);return k;}
void back(int j,int k){while(k>j)act(call[--k],-1);}
bool pay(const Move& x,int k,bool opening){
 if(!legal(x))return false;
 if(x.n==1)return due[x.p[0]]!=0;
 if(k==16||(!opening&&present(call[k])))return false;
 for(int a:{0,1}){
    if(due[x.p[a]])return false;
    for(int b=0;b<call[k].n;b++)if(call[k].p[b]==x.p[a])return false;
 }
 return true;
}
void use(const Move& x,int dir){
 act(x,dir);
 if(x.n==2)due[x.p[2]]+=dir;
 else due[x.p[0]]-=dir;
}
struct Cell{
 int time,extra[2],cost,age;
 M done;
} slots[16384];
int path[150]{};
bool search(int depth,M taken,M enabled,int k,int l,int r,int d){
 if(d+abs(l)+abs(r)>cap)return false;
 uint64_t hash=(uint64_t(taken>>64)*35763+uint64_t(taken)*69997+(k*257+l)*283+r)*0x9e3779b97f4a7c15ULL;
 int i=hash>>50;
 while(true){
    Cell& c=slots[i];
    if(c.age!=current){
      if(++tally65>threshold)return false;
      c={k,{l,r},d,current,taken};
      break;
    }
    if(c.done==taken&&c.time==k&&c.extra[0]==l&&c.extra[1]==r){
       if(c.cost<=d)return false;
       c.cost=d;break;
    }
    i=(i+1)&16383;
 }
 maxdepth=max(maxdepth,weight(taken));
 if(k==16&&taken==allsel&&!l&&!r){
   for(int a=0;a<N;a++)if(stock[a]!=goal[a]||due[a])return false;
   path[depth]=0;
   return true;
 }
 for(M b=taken?enabled:M(1);b&&tally65<=threshold;b&=b-1){
   int i=low(b);
   const Move& x=paid[selected[i]];
   if(!pay(x,k,!taken))continue;
   M p=taken|bit(i),ready=enabled^bit(i);
   for(M c=child[i];c;c&=c-1){
      int j=low(c);
      if(!(pred[j]&~p))ready|=bit(j);
   }
   use(x,1);
   int f=advance(k);
   path[depth]=selected[i]+1;
   bool good=search(depth+1,p,ready,f,l,r,d);
   back(k,f);use(x,-1);
   if(good)return true;
 }
 if(taken&&d<cap)for(int j=0;j<4&&tally65<=threshold;j++){
    const Move& x=exterior[initial][j];
    if(!pay(x,k,false))continue;
    int a=(j%2)?-1:1;
    use(x,1);int f=advance(k);
    path[depth]=-j-1;
    bool good=search(depth+1,taken,enabled,f,l+(j<2?a:0),r+(j>=2?a:0),d+1);
    back(k,f);use(x,-1);
    if(good)return true;
 }
 return false;
}
int replay(int a,M y){
 current++;tally65=maxdepth=0;
 int n=0;initial=a;
 int last[W]{};M roots=0;
 for(int i=0;i<130;i++)if(y&bit(var[i])){
   selected[n]=i;
   pred[n]=child[n]=0;
   for(int t:paid[i].p){
     if(last[t]){int k=last[t]-1;pred[n]|=bit(k);child[k]|=bit(n);}
     last[t]=n+1;
   }
   if(!pred[n])roots|=bit(n);
   n++;
 }
 assert(n<=124&&selected[0]==0);
 allsel=bit(n)-1;cap=128-n;
 int k=advance(0);
 assert(k==1);
 threshold=4000;
 bool yes=search(0,0,roots,k,0,0,0);
 back(0,k);
 Record &r=stats[a];
 r.states+=tally65;
 r.depth=max(r.depth,maxdepth);
 int status=yes?2:tally65>threshold?1:0;
 r.counts[status]++;
 if(yes){
   cerr<<"positive "<<a;
   for(int j=0;path[j];j++)cerr<<" "<<path[j];
   cerr<<endl;
   throw 1;
 }
 return status;
}
"""
CPP = (
    PRE.replace("int main(){", CHECK + "\nint main(){")
    .replace("long long pass=0", "setup();long long pass=0")
    .replace("pass++;", "pass++; if(!replay(a,y))continue;")
)
CPP = (
    CPP[: CPP.index(" cout<<visited")]
    + r"""
 cerr<<visited<<" "<<raw<<" "<<matched<<" "<<pass<<" "<<keys.size()<<"\n";
 for(int i=0;i<335;i++){
  Record &r=stats[i];
  cout<<i<<" "<<r.counts[0]<<" "<<r.counts[1]<<" "<<r.states<<" "<<r.depth<<" ";
 }
 cout<<keys.size()<<"\n";
 cout.write((const char*)keys.data(),keys.size()*sizeof(M));
}
"""
)


def lines(data):
    pair, _compact, L = encode(data)
    ((I, protected, T), labels, paid, _V, _old, proof) = data
    allterms = sorted(
        set(I)
        | set(proof["terminal"])
        | {t for r in T for t in r[1:]}
        | {t for r in labels[1:] for t in r}
    )
    columns = {z: i for i, z in enumerate(sorted(set(map(s.column, allterms))))}
    ids = {t: i for i, t in enumerate(allterms)}
    L.append([len(ids)])
    for t in allterms:
        L.append([columns[s.column(t)], int(t in I), int(t in proof["terminal"])])

    def op(q):
        n, *ts = q
        assert len(set(map(s.column, ts))) == 3
        assert not set(s.label(*q)[:2]) & set(protected)
        return [n, *[ids[t] for t in ts]]

    L.extend([op(r[1:]) for r in paid])
    L.extend([[r[0], *[ids[t] for t in r[1:]]] for r in T])
    for a, b in pair:
        for i in (a, b):
            x, y, z = labels[i]
            L.extend([op([2, x, y, z]), op([1, z, x, y])])
    return L


def run():
    data = inputs()
    A, B = execute(CPP, lines(data))
    table = [A[i : i + 5] for i in range(0, len(A) - 1, 5)]
    assert sum(a + b for i, a, b, n, t in table) == 35619
    print(len(B), sum(v[3] for v in table), max(v[4] for v in table), flush=True)
    return {"table": table, "remaining": B}


if __name__ == "__main__":
    emit(run)
