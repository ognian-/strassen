// Terminal readouts on the unrestricted calendar with the LV tariff.
#define main archived_cut
#include "../fiftynine/_freecut.cpp"
#undef main
#include <queue>

int main(){
    setup();
    int n;
    cin>>n;
    while(n--){
        int x,y,z;
        cin>>x>>y>>z;
        fee.emplace(label(x,y),z);
    }
    for(int i=0,u;i<31;i++)cin>>u;
    struct Prefix {
        int d,h;
        const State* prev;
        Move action;
    };
    struct Last {
        Prefix path;
        State terminal;
    };
    State first;
    first.k=5;
    int cap,visits,discovered;
    while(cin>>cap>>visits>>discovered>>first.n>>first.m){
        for(int i=0;i<first.n+first.m;i++)
            assert(cin>>first.v[i]);
        unordered_map<State, Prefix, Hash, Same> table;
        map<array<int,4>,Last> results;
        using Item=tuple<int,int,long long,const State*>;
        priority_queue<Item,vector<Item>,greater<Item>> Q;
        long long calls=0;
        auto initial=table.emplace(first,Prefix{0,0,nullptr,{}});
        Q.emplace(0,0,calls++,&initial.first->first);
        int totals[24]={},edges[24]={},passing[24]={};
        int stop=cap+1;
        while(!Q.empty()){
            auto [d,h,serial,p]=Q.top();
            Q.pop();
            auto rec=table.at(*p);
            if(rec.d!=d||rec.h!=h)continue;
            if(--visits<0||int(table.size())>=discovered){
                stop=d;
                break;
            }
            totals[d]++;
            p->branches(true,[&](State& t,Move z){
                int f=z.n==2?cost(z.a,z.b,true):cost(z.b,z.c,false);
                assert(f>=0);
                if(d+f>cap)return;
                ++edges[d];
                t.step();
                Prefix next{d+f,h+1,p,z};
                auto better=[&](Prefix old){return tie(next.d,next.h)<tie(old.d,old.h);};
                if(t.k>=6){
                    ++passing[d];
                    if(z.n==1&&z.b>z.c)swap(z.b,z.c);
                    if(z.n==2&&z.a>z.b)swap(z.a,z.b);
                    array<int,4> tag={z.n,z.a,z.b,z.c};
                    auto [i,ok]=results.emplace(tag,Last{next,t});
                    if(!ok&&better(i->second.path))i->second={next,t};
                    return;
                }
                auto [it,ok]=table.emplace(t,next);
                if(!ok&&!better(it->second))return;
                it->second=next;
                Q.emplace(next.d,next.h,calls++,&it->first);
            });
        }
        cout<<"b "<<cap<<" "<<stop<<" "<<table.size()<<" "<<calls<<"\n";
        for(int i=0;i<min(cap+1,stop+1);i++)
            cout<<"l "<<i<<" "<<totals[i]<<" "<<edges[i]<<" "<<passing[i]<<"\n";
        for(auto [tag,out]:results){
            auto& t=out.terminal;
            auto path=out.path;
            cout<<"w 1 "<<path.d<<" "<<t.k<<" "<<t.n<<" "<<t.m;
            for(int i=0;i<t.n+t.m;i++)cout<<" "<<t.v[i];
            while(path.prev){
                auto z=path.action;
                cout<<" "<<z.n<<" "<<z.a<<" "<<z.b<<" "<<z.c;
                path=table.at(*path.prev);
            }
            cout<<"\n";
        }
        cout<<"-\n";
    }
}
