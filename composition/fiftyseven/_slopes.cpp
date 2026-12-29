// Check triple and quadruple changes on the measured slope rows.
// Compare centered residues to a predeclared upper bound.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <cstdint>
#include <algorithm>
using namespace std;
using u = uint64_t;
using wide = __uint128_t;
constexpr u P=(1ull<<61)-1;
u fold(wide t){
    // At most six terms of magnitude below P^2. The first fold fits in 64 bits.
    u a=(u(t)&P)+u(t>>61);
    a=(a&P)+(a>>61);
    return a>=P?a-P:a;
}
struct Six {u a,b,c,d,e,f;};
struct Four {int a,b,c,d;};
int main(){
    int n,m,k;
    u inv,limit;
    cin>>n>>m>>k>>inv>>limit;
    assert(inv<P&&limit<P/2&&(k==3||k==4));
    vector<vector<u>>Y(n,vector<u>(m)),C=Y;
    for(int i=0;i<n;i++)for(int j=0;j<m;j++){
        u y;cin>>y;assert(cin&&y<P);
        Y[i][j]=y;
        C[i][j]=fold(wide(y)*inv);
    }
    vector<vector<u>>K(n*n,vector<u>(m*m));
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
    for(int x=0;x<m;x++)for(int y=x+1;y<m;y++)
        K[i*n+j][x*m+y]=fold(wide(Y[i][x])*C[j][y]+wide(P-Y[i][y])*C[j][x]);
    u hit=0,steps=0;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
        const auto &h=K[i*n+j];
        if(k==3){
            for(int z=j+1;z<n;z++)
            for(int a=0;a<m;a++)for(int b=a+1;b<m;b++)for(int c=b+1;c<m;c++){
                u x=fold(wide(h[a*m+b])*C[z][c]+wide(P-h[a*m+c])*C[z][b]+wide(h[b*m+c])*C[z][a]);
                ++steps;
                u v=min(x,P-x);
                if(v&&v<=limit){
                    cout<<v<<" "<<i<<" "<<j<<" "<<z<<" "<<a<<" "<<b<<" "<<c<<"\n";
                    ++hit;
                }
            }
        }else{
            vector<Four> cols;
            vector<Six> U;
            for(int a=0;a<m;a++)for(int b=a+1;b<m;b++)for(int c=b+1;c<m;c++)for(int d=c+1;d<m;d++){
                cols.push_back({a,b,c,d});
                U.push_back({h[a*m+b],P-h[a*m+c],h[a*m+d],h[b*m+c],P-h[b*m+d],h[c*m+d]});
            }
            vector<u> B(m*m);
            for(int z=j+1;z<n;z++)for(int w=z+1;w<n;w++){
                for(int l=0;l<m*m;l++)B[l]=fold(wide(K[z*n+w][l])*inv);
                steps+=cols.size();
                for(size_t t=0;t<cols.size();t++){
                    auto [a,b,c,d]=cols[t];
                    auto &s=U[t];
                    u x=fold(wide(s.a)*B[c*m+d]+wide(s.b)*B[b*m+d]+wide(s.c)*B[b*m+c]+
                             wide(s.d)*B[a*m+d]+wide(s.e)*B[a*m+c]+wide(s.f)*B[a*m+b]);
                    u v=min(x,P-x);
                    if(v&&v<=limit){
                        cout<<v<<" "<<i<<" "<<j<<" "<<z<<" "<<w<<" "<<a<<" "<<b<<" "<<c<<" "<<d<<"\n";
                        ++hit;
                    }
                }
            }
        }
    }
    cout<<steps<<" "<<hit<<"\n";
}
