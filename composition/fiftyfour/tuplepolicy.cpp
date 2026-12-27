// An explicit search of all fixed masks and all depth-limited digit trees.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>

using List = std::vector<int>;
using Cache = std::unordered_map<unsigned, int>;
constexpr int M = 15;

struct Reader {
    int width;
    List words;
    Cache failed;
    uint64_t visits = 0;
    List tree;
    List fixed() const {
        int n = 1 << width;
        List ans;
        int best = width+1;
        // A mask is sufficient exactly when the projections are distinct.
        std::array<int, 1 << M> stamp{};
        int lo = std::bit_width(unsigned(words.size()-1));
        for (int h = 1; h < n; ++h) {
            int k = std::popcount(unsigned(h));
            if (k < lo || k > best) continue;
            bool ok = true;
            for (int x : words) {
                int y = x & h;
                if (stamp[y] == h) {
                    ok = false;
                    break;
                }
                stamp[y] = h;
            }
            if (ok) {
                if (k < best) ans.clear();
                best=k;
                ans.push_back(h);
            }
        }
        assert(!ans.empty());
        return ans;
    }

    bool test(const List& S, unsigned used, int d) {
        ++visits;
        if (S.size() <= 1) return true;
        if (int(S.size()) > (1<<d)) return false;
        unsigned key = (used << M) | (S[0] & used);
        auto it=failed.find(key);
        if (it != failed.end() && it->second >= d) return false;
        std::array<int, M> count{};
        for (int x : S) {
            for (unsigned a = unsigned(x) & ~used; a; a &= a-1)
                ++count[std::countr_zero(a)];
        }
        std::vector<std::pair<int,int>> choices;
        for (int i=0; i<width; ++i) {
            int big = std::max(count[i],int(S.size())-count[i]);
            if (big < int(S.size()) && big <= (1<<(d-1)))
                choices.emplace_back(big,i);
        }
        std::sort(choices.begin(),choices.end());
        auto pos = tree.size();
        for (auto [big,i] : choices) {
            (void)big;
            tree.push_back(i);
            List s[2];
            for (int x : S) s[(x>>i)&1].push_back(x);
            unsigned h=used | (1u<<i);
            if (test(s[0],h,d-1) && test(s[1],h,d-1)) return true;
            tree.resize(pos);
        }
        failed[key]=d;
        return false;
    }

    void solve() {
        auto A=fixed();
        int cap=std::popcount(unsigned(A[0]));
        int depth=std::bit_width(unsigned(words.size()-1));
        while (!test(words,0,depth)) {
            ++depth;
            assert(depth<=cap);
        }
        assert(tree.size()+1==words.size());
        std::cout << depth << ' ' << visits << ' ' << A.size();
        for(int a:A) std::cout << ' ' << a;
        for(int a:tree) std::cout << ' ' << a;
        std::cout << '\n';
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int w,n;
    while (std::cin>>w>>n) {
        assert(w>=1 && w<=M && n>=2 && n<=1<<w);
        Reader r;
        r.width=w;
        r.words.resize(n);
        for (auto& x : r.words) {
            if (!(std::cin>>x)) return 1;
            assert(0<=x && x<(1<<w));
        }
        r.solve();
    }
}
