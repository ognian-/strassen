// Restrict the earlier coefficient solver to one complete high cylinder.
// Emit every ninth survivor and distinguish translated from joint failures.
#define main archived_search_driver
#include "../fiftyseven/_marktails.cpp"
#undef main

int main() {
  H=10;D=4;
  for (int i=1;i<=H;i++) {
    int m;
    if (scanf("%d",&m)!=1) return 1;
    menu[i].resize(m);
    for(auto &v:menu[i]) if (scanf("%d",&v)!=1) return 2;
  }
  init<1>();
  for(int i=1;i<=5;i++) {
    assert(menu[i].size()==1);
    current[i]=menu[i][0];
  }
  long long count[11][3]{};
  auto check=[](int t) {
    switch(t) {
#define MM(i) case i:return ext<i-1>.solve(current[i]/2) ? (ext<i>.solve(0)?2:1):0
      MM(6); MM(7); MM(8); MM(9); MM(10);
#undef MM
      default:abort();
    }
  };
  auto walk=[&](auto &self,int i)->void {
    int accept=0,all=0,m=0;
    for(int w:menu[i]) {
      current[i]=w;
      int ok=check(i);
      count[i][ok]++;
      if(i==10){
        if(ok) accept|=1<<m;
        if(ok==2) all|=1<<m;
        m++;
      } else if (ok==2) self(self,i+1);
    }
    if(i==10){
      for(int j=9;j>=1;j--) printf("%d ",current[j]);
      printf("%d %d\n",accept,all);
    }
  };
  walk(walk,6);
  for(int i=6;i<=10;i++) printf("%d %lld %lld %lld\n",i,count[i][0],count[i][1],count[i][2]);
  return 0;
}
