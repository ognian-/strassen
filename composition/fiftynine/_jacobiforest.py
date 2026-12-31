"""Generate endpoint price bounds and all short-path pairs before residual DFS."""

# Append to the LVIII solver before its main. A pair of short paths is
# represented by its consumed gaps and its entire list of distances.
DRIVER = r"""
struct Short {
  Bits gaps, adjacent;
  Wide paid;
  int p[4];
};
static int dim[N], core[N], endpoints[N], nc, ne;
static Bits palette;
static bool in(int a) {
    return n < a && a < n+65 && (palette&bit(a-n-1));
}
static vector<Short> paths(int m) {
    vector<Short> out;
    for(int i=0;i<ne;i++)
    for(int j=i+1;j<ne;j++)
    for(int k=0;k<nc;k++)
    for(int l=0;l<(m==4?nc:1);l++) {
        if(m==4 && k==l)continue;
        Short s{};
        s.p[0]=endpoints[i]; s.p[1]=core[k]; s.p[2]=core[l]; s.p[m-1]=endpoints[j];
        bool ok=true;
        for(int x=0;x<m&&ok;x++) {
            s.gaps|=bit(s.p[x]);
            int a=s.p[x];
            for(int y=x+1;y<m&&ok;y++) {
                a+=s.p[y];
                assert(a>0 && a<=126);
                Wide t=Wide(1)<<a;
                if((y==x+1)!=in(a) || a<=n || (s.paid&t))ok=false;
                else {
                    if(y==x+1)s.adjacent|=bit(a-n-1);
                    s.paid|=t;
                }
            }
        }
        if(ok)out.push_back(s);
    }
    return out;
}

static void pair_jobs(int m1,int m2,int index,Count quota) {
    auto x=paths(m1),y=paths(m2);
    Count jobs=0, tried=0, stopcount=0;
    truncated=0;
    limit=46; first=false;
    budget=quota;
    nodes=solutions=lean=0;
    fill(debts,debts+N,0);fill(losses,losses+N,0);
    for(auto line:{failed,cross,attained})fill(line,line+N,0);
    for(unsigned i=0;i<x.size();i++) for(unsigned j=0;j<y.size();j++) {
        if((m1==m2 && i>=j) || x[i].gaps&y[j].gaps || x[i].paid&y[j].paid)continue;
        ++jobs;
        shallow=nodes>=budget;
        if(shallow) budget=nodes+1;
        ++tried;
        Bits taken=x[i].gaps|y[j].gaps;
        Wide held=x[i].paid|y[j].paid;
        Bits sums=palette&~(x[i].adjacent|y[j].adjacent);
        Bits avail=0;
        money=ends=triples=0;
        for(int k=1;k<=n;k++) {
            rem[k]=D[k]=taken&bit(k)?0:dim[k];
            op[k]=k;deg[k]=0;
            if(rem[k])avail|=bit(k);
            if(rem[k]==1)++ends;
            if(rem[k]==2){++triples;money-=k;}
            used[k]=true;
        }
        assert(ends==2 && !lean);
        available3=~(palette|Bits(held>>(n+1)));
        for(int k=n+1;k<=126;k++)
            used[k]=in(k) || (held&(Wide(1)<<k));
        for(auto z=sums;z;z&=z-1) money+=2*(n+1+low(z));
        stop=false;
        dfs(avail,sums,0);
        if(stop)++stopcount;
    }
    Count debt=0,match=0,reach=0;
    for(int k=0;k<N;k++) {
        debt+=debts[k];match+=losses[k];reach+=attained[k];
    }
    assert(reach+stopcount==nodes);
    printf("%d %d %d %llu %llu %llu %llu %llu %llu %llu %llu %llu %llu %llu\n",
           m1,m2,index,jobs,tried-stopcount-truncated,nodes,solutions,debt,match,
           debts[0],losses[0],failed[0],truncated,stopcount);
    fflush(stdout);
}

// Prefix of one long path with endpoint i, next gap j and then k.
// Reserve both adjacent sums. Every remaining endpoint payment is an
// unused adjacent sum and every remaining triple is outside the palette.
static Count observations[4][5];
static void prefix_test(int b) {
    int cash=0;
    for(auto z=palette;z;z&=z-1)cash+=2*(n+1+low(z));
    for(int j=0;j<nc;j++)cash-=core[j];
    Count *r=observations[b];++r[0];
    for(int i=0;i<ne;i++)for(int j=0;j<nc;j++)for(int k=0;k<nc;k++) {
        if(k==j)continue;
        int a=endpoints[i],v=core[j],w=core[k],h=a+v,u=v+w,t=a+v+w;
        if(!in(h)||!in(u)||in(t))continue;
        ++r[1];
        Bits triples=(~palette)&~bit(t-n-1);
        Bits sums=palette&~bit(h-n-1)&~bit(u-n-1);
        int lb=lower(triples,nc-1)+lower(sums,ne-1);
        if(h+t+lb>cash){++r[2];continue;}
        // w is still an exposed interior. Its next neighbor must pay
        // a triple that fits the residual budget and avoids the two used gaps.
        bool valid=false;
        for(int q=1;q<=n;q++) {
            if(!dim[q]||q==a||q==v||q==w||!in(w+q))continue;
            int y=w+q, z=v+w+q;
            if(y==h||in(z)||z==t)continue;
            int ee=dim[q]==1;
            int L=h+t+z+ee*y+lower(triples&~bit(z-n-1),nc-2)
                    +lower(sums&~bit(y-n-1),ne-1-ee);
            if(L<=cash){valid=true;break;}
        }
        if(!valid)++r[3];else ++r[4];
    }
}
int main() {
    int b,id;
    n=33;
    Count quota;
    while(scanf("%d%d%llu",&b,&id,&quota)==3) {
        nc=ne=0;palette=0;
        for(int j=1;j<=n;j++) {
            assert(scanf("%d",&dim[j])==1);
            if(dim[j]==1)endpoints[ne++]=j;
            if(dim[j]==2)core[nc++]=j;
        }
        for(int j=0;j<22;j++) {
            int k;assert(scanf("%d",&k)==1);
            palette|=bit(k-n-1);
        }
        prefix_test(b);
        if(b==3){
            pair_jobs(3,3,id,1000000);
            pair_jobs(3,4,id,quota);
            pair_jobs(4,4,id,quota);
        }
    }
    for(int b=1;b<=3;b++) {
        for(auto v:observations[b])printf("%llu ",v);
        printf("\n");
    }
}
"""
