#include "../twentythree/forced.h"
using namespace std;
// Allow one additional, named direction from the original support of
// another leg. Projecting it and any basis member costs two products
// unless they occur on the very same product.
int main(){
 Term a[23];
 for(auto &t:a)for(auto &u:t)cin>>u;
 U m,u,v[7];int s;
 map<tuple<U,U,int,U>,bool> cache;
 while(cin>>m>>s>>u){
   Tensor t;
   for(int i=0;i<23;i++) if(m>>i&1)t.push_back(a[i]);
   t=project(t,s,u);
   for(auto &x:v)cin>>x;
   cout<<m;
   for(int h=0;h<3;h++) if(s!=h){
     set<U> used;
     for(auto term:t)used.insert(term[h]);
     for(auto y:used)if(y){
       U forced=0;
       for(int i=0;i<7;i++){
         auto [it,new_]=cache.emplace(make_tuple(m,v[i],h,y),false);
         if(new_){
           Lower p;
           it->second=p.fails(project(project(t,s,v[i]),h,y),1);
         }
         if(it->second)forced|=1u<<i;
       }
       cout<<" "<<h<<" "<<y<<" "<<forced;
     }
   }
   cout<<endl;
 }
}
