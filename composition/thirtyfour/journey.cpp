#define main saved_main
#include "../twentyeight/exchange.cpp"
#undef main
// State is one surviving discrepancy component. Recover the exact
// trade between movement count and charged travel for each first arc.
int main(){
 int m,r,t,n,d,b,lo;
 while(cin>>m>>r>>t>>n>>d>>b>>lo){
   vector<array<int,4>> table(m);
   for(auto &a:table)for(auto &j:a)cin>>j;
   Adj g(N);
   for(int i=0;i<n;++i){
     int u,v,c,l;cin>>u>>v>>c>>l;
     g[u].push_back({v,c,l});
   }
   Solver s(r,t,table,g);
   s.available(b);
   cout<<s.expanded;
   for(auto edge:s.arcs[r]){
     using Id=pair<int,int>;
     vector<unordered_map<int,Id>> layers(d+1);
     auto add=[&](int j,int i,int cost,int prev){
       if(cost+s.distance[i]>b)return;
       auto [it,ok]=layers[j].emplace(i,Id{cost,prev});
       if(!ok && it->second.first>cost)it->second={cost,prev};
     };
     for(int k=0;k<8;k++)add(1,edge.dst*s.n+s.next[k][edge.letter],edge.cost,-1);
     int best=b+1;
     for(int j=1;j<=d;j++){
       Id win{best,-1};
       for(auto [i,p]:layers[j]){
         int u=i/s.n,k=i%s.n;
         if(u==r+N && s.delta[k])win=min(win,{p.first,i});
         if(j<d)for(auto e:s.arcs[u])
           add(j+1,e.dst*s.n+s.next[k][e.letter],p.first+e.cost,i);
       }
       cout<<" "<<edge.dst%N<<" "<<j<<" "<<layers[j].size();
       if(win.first<best){
         cout<<" "<<win.first;
         best=win.first;
         vector<int> path;
         int i=win.second;
         for(int l=j;l;l--){
           path.push_back(i/s.n%N);
           i=layers[l].at(i).second;
         }
         for(auto h=path.rbegin();h!=path.rend();++h)cout<<" "<<*h;
       }else cout<<" -1";
       if(layers[j].empty()||best==lo)break;
     }
   }
   cout<<endl;
 }
}
