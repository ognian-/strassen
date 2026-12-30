// Simultaneous rival prices for mixed-width runs. One entry per rival start.
// All costs and comparisons are integral. Fractions use one common denominator.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <vector>

namespace {
constexpr int N = 24, J = 10, INF = 10000000;
int n, A[N][J], P[N], names[J] = {0, 2, 3, 5, 7, 11, 13, 17, 19, 23};
int preview, crossing, disclosed, den, price;
long long trials = 0;
int keep = 0, tail = 1000; // used only in the sufficient upper test
using V = std::array<int, N>;
using Mat = std::array<V, N>;
using Rows = std::vector<V>;
using Bank = std::vector<Rows>;
using std::max;
using std::min;

V constant(int v) {
    V t{};
    std::fill_n(t.begin(), n, v);
    return t;
}
Mat empty() {
    Mat m;
    for (auto &t : m)
        t = constant(INF);
    return m;
}
int bill(int b, int u, int width, int j) {
    if (j == 0) return 1 + width * 8 + min(width, 2);
    int d = std::abs(u - names[j]);
    int bits = std::bit_width(unsigned(d));
    return 6 + min(width, 2) - 3 * (j == P[b]) + 2 * bits;
}
Mat costs(int x, int w) {
    Mat m = empty();
    for (int i = 0; i < n; i++)
        for (int j = 0; j < J; j++)
            m[i][A[i][j]] = min(m[i][A[i][j]], den * bill(i, x, w, j));
    return m;
}
Mat mul(const Mat &a, const Mat &b) {
    Mat c = empty();
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (a[i][j] < INF)
                for (int k = 0; k < n; k++)
                    c[i][k] = min(c[i][k], a[i][j] + b[j][k]);
    return c;
}
void merge(Mat &a, const Mat &b) {
    for (int i = 0; i < n; i++)
        for (int k = 0; k < n; k++)
            a[i][k] = min(a[i][k], b[i][k]);
}
bool le(const V &v, const V &w) {
    bool ret = true;
    for (int i = 0; i < N; i++)
        ret &= v[i] <= w[i];
    return ret;
}
bool covered(const Rows &r, const V &v) {
    for (auto &u : r)
        if (le(u, v)) return true;
    return false;
}
V plus(V v, int k) {
    for (int i = 0; i < n; i++) {
        v[i] += k;
        assert(std::abs(v[i]) < INF / 4);
    }
    return v;
}
void insert(Rows &r, const V &v) {
    if (disclosed && !r.empty()) {
        for (int i = 0; i < n; i++)
            r.front()[i] = min(r.front()[i], v[i]);
        return;
    }
    trials += r.size();
    if (covered(r, v)) return;
    r.erase(std::remove_if(r.begin(), r.end(), [&](const V &w) { return le(v, w); }),
            r.end());
    r.push_back(v);
}
int sum(const V &v) {
    int r = 0;
    for (int i = 0; i < n; i++)
        r += v[i];
    return r;
}
// Upper tests may discard legal strategies but may never combine the
// coordinates of different strategies. Preserve at least one minimizer
// of each coordinate, then supplement in order of total allowance.
void prune(Bank &a) {
    if (keep == 0) return;
    for (auto &r : a)
        if ((int)r.size() > keep) {
            std::sort(r.begin(), r.end(), [](const V &v, const V &w) {
                int i = sum(v), j = sum(w);
                return i != j ? i < j : v < w;
            });
            Rows avail;
            for (int i = 0; i < n; i++) {
                int t = r.front()[i];
                for (auto &v : r)
                    t = min(t, v[i]);
                for (auto &v : r)
                    if (t == v[i]) {
                        insert(avail, v);
                        break;
                    }
            }
            for (auto &v : r) {
                if ((int)avail.size() >= keep) break;
                insert(avail, v);
            }
            r.swap(avail);
        }
}
Rows joint(const Rows &r, const Rows &s) {
    // Only incomparable remainders need a Cartesian product. A point
    // already in the other upward closure dominates all its own joins.
    Rows p, k, l;
    for (auto &v : r)
        if (covered(s, v))
            p.push_back(v);
        else
            k.push_back(v);
    for (auto &v : s)
        if (covered(r, v))
            insert(p, v);
        else
            l.push_back(v);
    for (auto &v : k)
        for (auto &w : l) {
            V t{};
            for (int i = 0; i < N; i++)
                t[i] = max(v[i], w[i]);
            insert(p, t);
        }
    return p;
}
void require(Bank &a, const Bank &b) {
    if (a.empty()) {
        a = b;
        return;
    }
    assert(a.size() == b.size());
    for (size_t i = 0; i < a.size(); i++)
        a[i] = joint(a[i], b[i]);
    prune(a);
}
void offer(Rows &dst, const Bank &policy, int k, const V &cost) {
    for (int j = 0; j < n; j++)
        if (cost[j] < INF)
            for (auto &v : policy[n * k + j])
                insert(dst, plus(v, cost[j]));
}
// The best rival may differ according to its initial state. The online
// choices in offer() have to serve *all* these coordinates at once.
Bank rival(const Bank &policy, const Mat &c, int toll) {
    Bank u(policy.size());
    for (size_t a = 0; a < policy.size(); a++)
        for (auto &v : policy[a]) {
            V w{};
            for (int b = 0; b < n; b++) {
                int best = -INF;
                for (int j = 0; j < n; j++)
                    best = max(best, v[j] - c[b][j]);
                assert(best > -INF / 2);
                w[b] = best - toll;
                assert(std::abs(w[b]) < INF / 4);
            }
            insert(u[a], w);
        }
    return u;
}
Mat zero, pair0;
struct End {
    Mat single, both, across, over, competitor;
    explicit End(int x)
        : single(costs(x, 1)), both(costs(x, 2)), across(costs(256 * x, 2)),
          over(mul(zero, across)), competitor(costs(x, 4)) {
        merge(both, mul(zero, single));
    }
};
// Before disclosing x there may be one unencoded zero. A last pair can
// consume the public leading zero of the next piece when crossing is allowed.
Bank close(const Bank &policy, const End &e, const Mat &c, int toll) {
    auto r = rival(policy, c, toll);
    Bank z(n * (1 + preview));
    for (int a = 0; a < n; a++) {
        offer(z[a], r, 0, e.single[a]);
        if (crossing) offer(z[a], r, 1, e.across[a]);
        if (preview) {
            offer(z[n + a], r, 0, e.both[a]);
            if (crossing) offer(z[n + a], r, 1, e.over[a]);
        }
    }
    return z;
}
Bank before_zero(const Bank &u) {
    Bank v(u.size());
    for (int a = 0; a < n; a++) {
        if (preview) {
            v[a] = u[n + a];
            offer(v[n + a], u, 1, zero[a]);
            offer(v[n + a], u, 0, pair0[a]);
        } else
            offer(v[a], u, 0, zero[a]);
    }
    return v;
}
Bank level(const Bank &policy, const std::vector<End> &words) {
    Bank after;
    for (auto &e : words)
        require(after, close(policy, e, e.competitor, 4 * price));
    after = before_zero(before_zero(after));
    Bank out(n * (1 + crossing));
    for (int i = 0; i < n; i++) {
        if (preview) {
            out[i] = after[n + i];
            if (crossing) out[n + i] = after[i];
        } else
            offer(out[i], after, 0, zero[i]);
    }
    return out;
}

void shift(Bank &U, int p) {
    for (auto &r : U)
        for (auto &v : r)
            v = plus(v, p);
}
int value(const Bank &U) {
    int q = INF;
    for (auto &v : U[0])
        q = min(q, v[0]);
    return q;
}
int size(const Bank &U) {
    int p = 0;
    for (auto &r : U)
        p += r.size();
    return p;
}
void order(Bank &U) {
    for (auto &r : U) {
        assert(!r.empty());
        std::sort(r.begin(), r.end());
    }
}
int read() {
    int q;
    if (std::scanf("%d", &q) != 1) std::abort();
    return q;
}
void init() {
    n = read();
    assert(n == 16 || n == 24);
    for (int i = 0; i < n; i++) {
        P[i] = read();
        for (auto &j : A[i]) {
            j = read();
            assert(0 <= j && j < n);
        }
    }
}
std::vector<End> ends() {
    std::vector<End> w;
    int k = read();
    assert(1 <= k && k <= 256);
    for (int t = 0; t < k; t++) {
        int x = read();
        assert(x >= 0 && x <= 255);
        w.emplace_back(x);
    }
    return w;
}
void exact(int limit, int warm) {
    auto w = ends();
    auto all = warm ? ends() : w;
    Bank U(n * (1 + crossing), Rows{constant(0)});
    std::vector<Bank> history;
    int base = 0;
    for (int k = 0; k <= limit; k++) {
        if (k < warm) {
            U = level(U, w);
            shift(U, -value(U));
            continue;
        }
        order(U);
        auto it = std::find(history.begin(), history.end(), U);
        int prior = it == history.end() ? -1 : int(it - history.begin());
        std::printf("l %d %d %d %d\n", k - warm, base, size(U), prior);
        std::fflush(stdout);
        if (prior >= 0) return;
        if (size(U) > 160000 || trials > 4000000000LL) break;
        history.push_back(U);
        U = level(U, all);
        int step = value(U);
        base += step;
        shift(U, -step);
    }
    std::printf("limit\n");
}
#include "_runupper.hpp"
} // namespace
int main() {
    init();
    int jobs = read();
    for (int v = 0; v < jobs; v++) {
        int kind = read();
        keep = 0;
        tail = 1000;
        preview = read();
        crossing = read();
        disclosed = read();
        den = read();
        price = read();
        int limit = read(), warm = read();
        assert(0 <= crossing && crossing <= preview && preview <= 1);
        assert(disclosed == 0 || disclosed == 1);
        assert(den > 0 && den <= 100 && price >= 0 && price < 9 * den);
        assert(0 < limit && limit <= 150 && 0 <= warm && warm < limit);
        zero = costs(0, 1);
        pair0 = costs(0, 2);
        trials = 0;
        std::printf("job %d\n", v);
        if (!kind)
            exact(limit, warm);
        else {
            assert(kind == 1 && warm == 0);
            verify(limit);
        }
    }
}
