// Check raw signed readings on each chosen site panel, independently of
// the conversion from occupied edges to faces and hitting obligations.
#define main allfaces_main
#include "_allfaces.cpp"
#undef main

namespace {
using Letter=int16_t;
using Trace=vector<Letter>;
bool paid[3][F];
Trace selected[3][E];
U64 assignment[3][4]={}, counts[3][4]={}, visited=0, checked=0;
U64 surprise[2]={}, peak=0;

void shorten(Trace& x){
    int i=0,h=int(x.size());
    while(2*i<h&&x[i]==-x[h-1-i])i++;
    if(i){
        x.resize(h-i);
        x.erase(x.begin(),x.begin()+i);
    }
    rotate_low(x,int(x.size()));
}

void report(const Walk* t,int size){
    if(size==1){
        for(int i=0;i<3;i++){assignment[i][0]++;counts[i][0]++;}
        return;
    }
    checked++;
    vector<Route> cycle(size);
    for(int j=0;j<size;j++){
        cycle[j]=t[j].word;
        rotate_low(cycle[j],length);
    }
    int first[3]={3,3,3};
    vector<Trace> rawword(size),freeword(size);
    for(int k=0;k<3;k++){
        bool based=true,cyclic=true;
        visited++;
        for(int j=0;j<size && (based||cyclic);j++){
            auto& w=rawword[j];
            w.clear();
            for(int i=0;i<length;i++){
                for(auto x:selected[k][t[j].word[i]]){
                    if(!w.empty()&&w.back()==-x)w.pop_back();
                    else w.push_back(x);
                }
            }
            peak=max(peak,U64(w.size()));
            if(cyclic){
                freeword[j]=w;
                shorten(freeword[j]);
            }
            for(int i=0;i<j && (based||cyclic);i++){
                if(based && w==rawword[i])based=false;
                if(cyclic && freeword[j]==freeword[i] && cycle[j]!=cycle[i])cyclic=false;
            }
        }
        if(based)first[0]=min(first[0],k);
        if(cyclic)first[1]=min(first[1],k);
        if(based&&cyclic){first[2]=k;break;}
    }
    for(int i=0;i<3;i++){
        assignment[i][first[i]]+=size;
        counts[i][first[i]]++;
        if(i<2&&first[i]<first[2])surprise[i]++;
    }
}
}
int main(){
    setup();
    assert(n==6);
    for(int k=0;k<3;k++){
        int h=readnumber();
        assert(h<=inner/2);
        while(h--){
            int z=readnumber();
            assert(z>0&&z<=cells&&eligible[z]&&!paid[k][z]);
            paid[k][z]=true;
        }
        for(int e=0;e<links;e++)for(int x:cuts[e])if(paid[k][abs(x)])selected[k][e].push_back(x);
    }
    int r[3]={n,n,n};
    tokens.reserve(17153136);
    walks(0,r,0,0,0);
    sort(tokens.begin(),tokens.end());
    vector<Walk> block;
    for(size_t i=0,j=0;i<tokens.size();i=j){
        j=i+1;
        while(j<tokens.size() && ((tokens[i]^tokens[j])>>32)==0)j++;
        if(j==i+1){report(nullptr,1);continue;}
        block.clear();
        for(size_t a=i;a<j;a++)block.push_back(restore(U32(tokens[a])));
        sort(block.begin(),block.end(),[](auto& x,auto& y){
            return x.sorted!=y.sorted ? x.sorted<y.sorted : x.code<y.code;
        });
        for(size_t a=0,b=0;a<block.size();a=b){
            b=a+1;
            while(b<block.size() && block[b].sorted==block[a].sorted)b++;
            report(block.data()+a,int(b-a));
        }
    }
    for(int i=0;i<3;i++){
        for(U64 z:assignment[i])printf(" %llu",(unsigned long long)z);
        for(U64 z:counts[i])printf(" %llu",(unsigned long long)z);
        puts("");
    }
    for(U64 z:{checked,visited,surprise[0],surprise[1],peak})printf(" %llu",(unsigned long long)z);
    puts("");
}
