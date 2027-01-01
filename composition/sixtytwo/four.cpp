// Index of four missing readings. Last r-2 checks contain -I on the spares.
// The signed row pivots on the first old address. Bound all reduced entries
// by 2^40, so 6 times the cube, including every partial sum, fits in i128.
#include <cstdint>
#include <cassert>
#include <iostream>
using Z=__int128;
using namespace std;

Z gcd128(Z a,Z b){
    if (b<0) b=-b;
    while(b){
        Z t=a%b; a=b; b=t;
    }
    return a;
}
int main(){
    int r;cin>>r;
    assert(5<=r && r<=40);
    int n=r+70;
    int64_t h[40][110]{};
    for(int i=0;i<r;i++)for(int j=0;j<n;j++){
        cin>>h[i][j];
        assert(abs(h[i][j])<(1LL<<39));
        if(j>=72) assert(h[i][j]==-(i==j-70));
        else if(i==0) assert(abs(h[i][j])==1);
    }
    assert(cin);
    for(int a=0;a<72;a++){
        Z t[40][72];
        for(int i=1;i<r;i++)for(int j=a+1;j<72;j++)
            t[i][j]=h[i][j]-h[i][a]*h[0][j]*h[0][a];
        for(int b=a+1;b<72;b++)for(int c=b+1;c<n;c++)for(int d=c+1;d<n;d++){
            Z g=0;
            for(int i=1;i<r && g!=1;i++){
                if((c>=72 && i==c-70) || (d>=72 && i==d-70)) continue;
                if(c>=72){g=gcd128(g,t[i][b]);continue;}
                for(int j=i+1;j<r && g!=1;j++){
                    if(d>=72 && j==d-70) continue;
                    Z minor=t[i][b]*t[j][c]-t[i][c]*t[j][b];
                    if(d>=72){g=gcd128(g,minor);continue;}
                    Z u=t[i][c]*t[j][d]-t[i][d]*t[j][c];
                    Z v=t[i][d]*t[j][b]-t[i][b]*t[j][d];
                    for(int k=j+1;k<r && g!=1;k++)
                        g=gcd128(g,minor*t[k][d]+u*t[k][b]+v*t[k][c]);
                }
            }
            if(g!=1){
                assert(g>1 && g<=INT64_MAX);
                cout<<a<<" "<<b<<" "<<c<<" "<<d<<" "<<(int64_t)g<<"\n";
            }
        }
    }
}
