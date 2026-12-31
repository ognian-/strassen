// At most 2^8 requests per address. The last alternating cut certifies optimality.
#include <cassert>
#include <cstdio>
#include <cstring>

namespace {
constexpr int N = 14, V = 1 << N, W = 4782969, L = V, B = 256;
int n, k, row[3*1024*1024], start[L+1], mask[L], tag[L], count[L], rank_of[L], ptr[L];
int by_degree[15], bought[15], queue[L], ternary[V], power[N+1];
short owner[W];  // -1 when free
unsigned char degree[W];  // number of Z symbols

int shells() {
    int a = 0, b = 0, depth = n+1;
    for (int i=0; i<n; ++i) {
        ptr[i] = start[i];
        rank_of[i] = -1;
        if (count[i] < B) {
            queue[b++] = i;
            rank_of[i] = 0;
        }
    }
    while (a < b) {
        int i = queue[a++], h = rank_of[i];
        if (h >= depth) break;
        for (int j=start[i]; j<start[i+1]; ++j) {
            int r=row[j];
            int w = owner[r];
            if (w == -1) depth = h;
            else if (rank_of[w] < 0) {
                rank_of[w] = h+1;
                queue[b++] = w;
            }
        }
    }
    return depth;
}

bool push(int i, int d) {
    for (; ptr[i] < start[i+1]; ++ptr[i]) {
        int r = row[ptr[i]], w = owner[r];
        if ((w == -1 && rank_of[i] == d) ||
            (w >= 0 && rank_of[i] < d && rank_of[w] == rank_of[i]+1 && push(w, d))) {
            owner[r] = i;
            ++ptr[i];
            return true;
        }
    }
    return false;
}

void emit(int *a) {
    std::printf("[");
    for (int j=0; j<=14; ++j) std::printf("%s%d",j?",":"",a[j]);
    std::printf("]");
}

void solve(){
    int demand=0;
    for (int i=0; i<n; ++i) {
        int got = std::scanf("%d%d",mask+i,tag+i);
        assert(got == 2 && !(tag[i] & ~mask[i]) && __builtin_popcount(mask[i])<=10);
        start[i+1] = start[i]+(1<<__builtin_popcount(mask[i]));
        assert(start[i+1] <= int(sizeof(row)/sizeof(row[0])));
        int a=0;
        for (int u=mask[i];;u=(u-1)&mask[i]) {
            int r = ternary[u] + ternary[u & tag[i]];
            row[start[i]+a++] = r;
            if (owner[r] == -2) {
                owner[r] = -1;
                ++by_degree[degree[r]];
                ++demand;
            }
            if (!u) break;
        }
        assert(a==start[i+1]-start[i]);
    }
    int phases=0;
    while (true) {
        int d = shells();
        if (d>n) break;
        bool changed = false;
        for (int i=0; i<n; ++i) if (!rank_of[i]) {
            while (count[i]<B && push(i,d)) {
                ++count[i]; changed=true;
            }
        }
        assert(changed);
        ++phases;
    }
    int residual=0, full=0, paid=0, first=0, cut=0, load[L]={};
    for (int i=0; i<n; ++i) {
        if (rank_of[i]<0) assert(count[i]==B);
        else {
            ++residual;
            for (int j=start[i];j<start[i+1];++j) {
                int r=row[j];
                assert(owner[r] >= 0 && rank_of[owner[r]]>=0);
            }
        }
        full += count[i]==B;
    }
    // A separate ternary reader checks every assignment without the submask rule.
    for (int r=0; r<W; ++r) if (owner[r]>=0) {
        int i = owner[r], v=r;
        for(int p=0; p<N; ++p) {
            int x = v%3;
            assert(!x || ((mask[i]>>p & 1) && (tag[i]>>p & 1)==x-1));
            v/=3;
        }
        ++load[i]; ++bought[degree[r]]; ++paid;
        first += i<k;
        cut += rank_of[i]>=0;
    }
    for (int i=0; i<n; ++i) assert(load[i]==count[i] && load[i]<=B);
    assert(paid==(n-residual)*B+cut);
    std::printf("{\"addresses\":%d,\"union\":%d,\"matched\":%d,\"first\":%d,"
                "\"saturated\":%d,\"cut\":[%d,%d],\"phases\":%d,\"eligible\":",
                n,demand,paid,first,full,residual,cut,phases);
    emit(by_degree);
    std::printf(",\"used\":");
    emit(bought);
    std::printf("}\n");
    std::fflush(stdout);
}
}
int main() {
    power[0]=1;
    for (int i=1;i<=N;++i) power[i]=3*power[i-1];
    assert(power[N]==W);
    for (int i=1;i<V;++i)
        ternary[i]=ternary[i&(i-1)]+power[__builtin_ctz(i)];
    degree[0]=N;
    for (int i=1;i<W;++i) degree[i]=degree[i/3]-(i%3!=0);
    while (std::scanf("%d%d",&n,&k)==2) {
        assert(0<k && k<=n && n<=L);
        std::memset(count,0,sizeof count);
        std::memset(by_degree,0,sizeof by_degree);
        std::memset(bought,0,sizeof bought);
        for (auto &x:owner) x=-2;
        solve();
    }
}
