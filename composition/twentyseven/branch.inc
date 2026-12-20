int nodes, separates, ceiling;
Row scale;
constexpr int idx[]={3,4,5,6,7,9,10,11};
Z costof(Row r){
 return inner_product(r.begin(),r.end(),scale.begin(),0LL);
}
bool ready[1024];
Row memo0[1024];
Row optimum(int m){
 if(ready[m])return memo0[m];
 ready[m]=true;
 Row a=tables[law][m][10];
 for(int i=0;i<10;i++){
    if((m>>i&1)||(i>=8&&(m&800)))continue;
    auto b=tables[law][m][i]+optimum(m|(1<<i));
    if(costof(b)<costof(a))a=b;
 }
 return memo0[m]=a;
}
void round_cut(Row &r){
 Z g=0;
 for(int i:idx)g=gcd(g,r[i]);
 if(!g)return;
 Z h=r[0]+r[8];
 for(int i:idx)r[i]/=g;
 r[0]=r[1]=h/g+(h>0&&h%g!=0);r[8]=0;
}
Row best;
int solvepair(vector<Row>&eq,Case&u,Case&v,int depth){
 ++nodes;
 int lo=combine(eq,0);
 if(lo>=ceiling)return ceiling;
 if(eq.size()>=346||depth>=48||nodes>=12000)return lo;
 Z sum=0;
 scale={};scale[8]=1;
 int bx=-1;
 double frac=0;
 for(int i:idx){
    if(!(solution[i]>=-0.01&&solution[i]<=500))return lo;
    scale[i]=llround(solution[i]);
    sum+=scale[i];
    double y=abs(solution[i]-scale[i]);
    if(y>frac){frac=y;bx=i;}
 }
 bool valid=true;
 scale[0]=1;
 for(auto r:eq)if(costof(r)>0)valid=false;
 for(law=0;law<2;law++){
    Case &c=law?v:u;
    scale[0]=!c.side;scale[1]=c.side;
    fill(ready,ready+1024,false);
    Row d=c.full-optimum(0);
    if(d[0]-d[1]==c.full[0]-c.full[1]){d[0]++;d[1]++;}
    if(costof(d)>0){
      d[0]=d[1]=d[c.side];round_cut(d);
      if(find(eq.begin(),eq.end(),d)==eq.end()){
         separates++;
         eq.push_back(d);
         int a=solvepair(eq,u,v,depth+1);
         eq.pop_back();
         return max(lo,a);
      }
    }
 }
 if(valid&&sum==lo){
    ceiling=lo;best=scale;
    return lo;
 }
 if(frac<1e-5)return lo;
 Row r{};
 r[bx]=1;r[0]=r[1]=-int(solution[bx]);
 eq.push_back(r);
 int a=solvepair(eq,u,v,depth+1);
 eq.back()[bx]=-1;eq.back()[0]=eq.back()[1]=1-r[0];
 int b=solvepair(eq,u,v,depth+1);
 eq.pop_back();
 return max(lo,min(a,b));
}
int main(){
 int bound;
 cin>>bound;
 for(law=0;law<2;law++){
   fill(seen,seen+1024,false);
   for(int m=0;m<1024;m++)for(int h=0;h<11;h++){
      for(auto &x:cost[m][h])cin>>x;
      tables[law][m][h]=cost[m][h];
   }
   int n;cin>>n;
   while(n--){
      int m;cin>>selected>>m;vector<int> p(m);for(auto &x:p)cin>>x;
      lower(p);
   }
 }
 assert(cin);
 int i=0;
 for(auto &u:sides[0]){
    int j=0;
    for(auto &v:sides[1]){
      nodes=separates=0;ceiling=bound;best={};
      vector<Row> eq=u.eq;
      eq.insert(eq.end(),v.eq.begin(),v.eq.end());
      for(auto &r:eq)round_cut(r);
      int value=solvepair(eq,u,v,0);
      for(int rep=0;rep<4 && value<bound;rep++){
        rotate(eq.begin(),eq.begin()+19,eq.end());
        value=max(value,solvepair(eq,u,v,0));
      }
      if(value<bound){
        cout<<i<<" "<<j<<" "<<value<<" "<<nodes<<" "<<separates;
        for(int z:idx)cout<<" "<<best[z];cout<<"\n";
      }
      j++;
    }
    i++;
 }
}
