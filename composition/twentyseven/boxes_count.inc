// Last few unresolved pairs. Integer intervals only, no floating point.
using Bounds=array<int,8>;
int leaves;
bool narrow(const vector<Row>& rows,Bounds lo, Bounds hi, int budget){
 ++leaves;
 bool change=true;
 while(change){
  change=false;
  int paid=accumulate(lo.begin(),lo.end(),0);
  if(paid>budget)return false;
  for(int j=0;j<8;j++){
    hi[j]=min(hi[j],budget-paid+lo[j]);
    if(lo[j]>hi[j])return false;
  }
  for(const Row& r:rows){
    Z low=r[0]+r[8];
    for(int i=0;i<8;i++){
      Z v=r[idx[i]];
      low+=v*(v<0?hi[i]:lo[i]);
    }
    if(low>0)return false;
    for(int i=0;i<8;i++){
      Z v=r[idx[i]];
      if(!v)continue;
      Z d=(-low)/abs(v);
      if(d<hi[i]-lo[i]){
        if(v<0)lo[i]=hi[i]-d;
        else hi[i]=lo[i]+d;
        change=true;
      }
    }
  }
 }
 int p=-1;
 for(int i=0;i<8;i++)if(lo[i]<hi[i]&&(p<0||hi[i]-lo[i]>hi[p]-lo[p]))p=i;
 if(p<0){
    for(int i=0;i<8;i++)scale[idx[i]]=lo[i];
    return true;
 }
 int h=(lo[p]+hi[p])/2;
 Bounds v=hi;v[p]=h;
 if(narrow(rows,lo,v,budget))return true;
 lo[p]=h+1;
 return narrow(rows,lo,hi,budget);
}
void resolve(Case&u,Case&v,int limit){
 vector<Row> eq=u.eq;
 eq.insert(eq.end(),v.eq.begin(),v.eq.end());
 leaves=0;
 int cuts=0;
 Bounds lo{},hi{};hi.fill(limit-1);
 while(narrow(eq,lo,hi,limit-1)){
   bool again=false;
   for(law=0;law<2;law++){
     auto &c=law?v:u;
     scale[8]=1;scale[0]=!c.side;scale[1]=c.side;
     fill(ready,ready+1024,false);
     Row d=c.full-optimum(0);
     if(d[0]-d[1]==c.full[0]-c.full[1]){d[0]++;d[1]++;}
     if(costof(d)>0){
        d[0]=d[1]=d[c.side];eq.push_back(d);cuts++;
        again=true;
     }
   }
   if(!again){
      cout<<leaves<<" "<<cuts;
      for(int i:idx)cout<<" "<<scale[i];
      cout<<"\n";return;
   }
 }
 cout<<leaves<<" "<<cuts<<"\n";
}
