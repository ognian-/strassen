// Distinct questions, one residual lie. A mask bit identifies a possible history.
// Input for one game: number of questions, all and clean masks, three label
// masks, then (original address, truth mask) in increasing address order.
#include <algorithm>
#include <cassert>
#include <cstdio>

using Word = unsigned long long;
struct Test { int id; Word truth; };
constexpr int width = 1669;

Word labels[3];
Test tests[width];
bool used[width];
int n, tree[32], calls;

int volume(Word clean, Word spent, int d) {
    int a = 0;
    for (Word l : labels) a += (l & clean) ? (d + 1) : bool(l & spent);
    return a;
}

bool win(Word a, Word b, int d, int node) {
    if (volume(a,b,0) <= 1) return true;
    if (!d || volume(a,b,d) > (1 << d)) return false;
    ++calls;
    const Word current = a | b;
    const Word low = current & -current;
    // At this state equivalent questions up to reversal can exchange addresses
    // everywhere in the continuation. Check equality on collisions.
    Word seen[width];
    int slot[4096];
    std::fill(slot, slot + 4096, -1);
    for (int j = 0; j < n; ++j) {
        if (used[j]) continue;
        Word x = tests[j].truth;
        Word t = x & current;
        if (t & low) t ^= current;
        if (!t) continue;
        int h = (t * 11400714819323198485ULL) >> 52;
        while (slot[h] != -1 && seen[slot[h]] != t) h = (h + 1) & 4095;
        if (slot[h] != -1) continue;
        seen[j] = t;
        slot[h] = j;
        Word a1 = a & x, a0 = a & ~x;
        Word b1 = (b & x) | a0, b0 = (b & ~x) | a1;
        int l = volume(a1,b1,d-1), r = volume(a0,b0,d-1);
        if (std::max(l,r) > (1 << (d-1))) continue;
        used[j] = true;
        bool ok = l > r
            ? win(a1,b1,d-1,2*node+1) && win(a0,b0,d-1,2*node)
            : win(a0,b0,d-1,2*node) && win(a1,b1,d-1,2*node+1);
        used[j] = false;
        if (ok) {
            tree[node] = tests[j].id;
            return true;
        }
    }
    return false;
}

int main() {
    Word full, clean;
    while (std::scanf("%d%llu%llu", &n, &full, &clean) == 3) {
        assert(0 <= n && n <= width);
        for (auto &x : labels) if (std::scanf("%llu", &x) != 1) return 1;
        for (int i = 0; i < n; ++i)
            if (std::scanf("%d%llu", &tests[i].id, &tests[i].truth) != 2) return 1;
        std::fill(tree, tree + 32, -1);
        calls = 0;
        bool ok = win(clean, full ^ clean, 5, 1);
        std::printf("%d %d", int(ok), calls);
        if (ok) for (int j : tree) std::printf(" %d", j);
        std::puts("");
    }
}
