// Canonical low-trit trees of four anonymous endpoint lists.
// A, B are the early lists and C, D the remaining supplies.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using Sizes = array<int, 4>;
struct Tree {
  array<unsigned char, 12> x{};
};
using Pool = vector<Tree>;

struct Trees {
  map<pair<int, Sizes>, Pool> memo;
  const Pool &get(int d, Sizes v) {
    auto key = make_pair(d, v);
    auto [pos, first] = memo.try_emplace(key);
    Pool &p = pos->second;
    if (first)
      emit(d, v, [&](Tree z) { p.push_back(z); });
    return p;
  }
  template <class F> void emit(int d, Sizes v, F f) {
    if (!d || !(v[0] + v[2]) || !(v[1] + v[3])) {
      f(Tree{});
      return;
    }
    Sizes a, b, c;
    auto split = [&](auto &&self, int i) -> void {
      if (i != 4) {
        for (a[i] = 0; a[i] <= v[i]; a[i]++)
          for (b[i] = 0; a[i] + b[i] <= v[i]; b[i]++) {
            c[i] = v[i] - a[i] - b[i];
            self(self, i + 1);
          }
        return;
      }
      if (b < a || c < b)
        return;
      auto &A = get(d - 1, a), &B = get(d - 1, b), &C = get(d - 1, c);
      const Sizes *s[3] = {&a, &b, &c};
      for (size_t u = 0; u < A.size(); u++)
        for (size_t w = (a == b ? u : 0); w < B.size(); w++)
          for (size_t r = (b == c ? w : 0); r < C.size(); r++) {
            const Tree *q[3] = {&A[u], &B[w], &C[r]};
            int k = 0, j[3] = {};
            Tree out{};
            for (int t = 0; t < 4; t++)
              for (int h = 0; h < 3; h++)
                for (int l = 0; l < (*s[h])[t]; l++)
                  out.x[k++] = h + 3 * q[h]->x[j[h]++];
            f(out);
          }
    };
    split(split, 0);
  }
};

using Word = array<int, 6>;
struct Universe {
  int n, e, d, t, l, stop;
  vector<Word> P;
  vector<vector<int>> adj;
  vector<int> blocks;
  bool floors[4096]{};
  using Mask = array<int, 4>;
  map<Mask, long long> result;
  long long total = 0, possible = 0;
  Universe(int n, int e, int d) : n(n), e(e), d(d) {
    t = l = 0;
    stop = 1;
    for (int i = 0; i < d; i++) {
      t += stop * (n / d);
      l += stop * (e / d);
      stop *= 8;
    }
    map<Word, int> idx;
    Word p{};
    iota(p.begin(), p.begin() + n, 0);
    do {
      idx[p] = int(P.size());
      P.push_back(p);
    } while (next_permutation(p.begin(), p.begin() + n));
    for (int k = 0; k < stop; k++) {
      floors[k] = true;
      for (int s = 1; s < stop; s *= 8)
        if ((k / s) % 8 < e / d)
          floors[k] = false;
    }
    for (auto u : P) {
      if (*max_element(u.begin(), u.begin() + e) < e)
        blocks.push_back(idx.at(u));
      vector<int> v;
      for (int i = 0; i < n; i++)
        for (int j = 0; j < i; j++) {
          swap(u[i], u[j]);
          v.push_back(idx.at(u));
          swap(u[i], u[j]);
        }
      adj.push_back(v);
    }
  }
  void operator()(Tree z) {
    total++;
    int X[6], Y[6], L[6][6];
    for (int i = 0; i < n; i++) {
      X[i] = z.x[i + (i >= e ? e : 0)];
      Y[i] = z.x[i + (i >= e ? n : e)];
    }
    for (int i = 0; i < n; i++)
      for (int j = 0; j < n; j++) {
        int v = 1;
        for (int a = X[i] - Y[j]; v < stop && a % 3 == 0; a /= 3)
          v *= 8;
        L[i][j] = v;
      }
    bool early = false;
    int start[720], ns = 0;
    for (int k : blocks) {
      auto &p = P[k];
      int c = 0;
      for (int i = 0; i < e; i++)
        c += L[i][p[i]];
      if (c == l) {
        early = true;
        start[ns++] = k;
      }
    }
    if (!early)
      return;
    possible++;
    int score[720], num = 0;
    for (int k = 0; k < int(P.size()); k++) {
      auto &p = P[k];
      int c = 0;
      for (int i = 0; i < n; i++)
        c += L[i][p[i]];
      score[k] = c;
      num += c == t;
    }
    if (!num)
      return;
    int init[720], ni = 0;
    for (int i = 0; i < ns; i++)
      if (score[start[i]] < stop)
        init[ni++] = start[i];
    auto bfs = [&](int *src, int count, bool keep = false) {
      if (!count)
        return -2;
      unsigned char seen[720] = {};
      int Q[720], w = 0;
      for (int i = 0; i < count; i++) {
        int id = src[i];
        if (score[id] == t)
          return 0;
        seen[id] = 1;
        Q[w++] = id;
      }
      int j = 0;
      for (int step = 1; j < w; step++) {
        int last = w;
        while (j < last)
          for (int b : adj[Q[j++]])
            if (!seen[b] && score[b] < stop && (!keep || floors[score[b]])) {
              if (score[b] == t)
                return step;
              Q[w++] = b;
              seen[b] = 1;
            }
      }
      return -1;
    };
    int legal = bfs(init, ni);
    int loose = ns == ni ? legal : bfs(start, ns);
    int floor0 = (legal <= 1 && legal != -1) ? legal : bfs(init, ni, true);
    int floor1 =
        ns == ni ? floor0 : (loose <= 1 ? loose : bfs(start, ns, true));
    if (!(result[{legal, loose, floor0, floor1}]++)) {
      cout << "record " << legal << " " << loose << " " << floor0 << " "
           << floor1;
      for (int i = 0; i < n; i++)
        cout << " " << X[i];
      for (int i = 0; i < n; i++)
        cout << " " << Y[i];
      cout << "\n";
    }
  }
  void run() {
    Trees tree;
    tree.emit(d, {e, e, n - e, n - e}, [&](Tree t) { (*this)(t); });
    cout << "count " << total << " " << possible << "\n";
    for (auto [k, v] : result)
      cout << "bin " << k[0] << " " << k[1] << " " << k[2] << " " << k[3] << " "
           << v << "\n";
    cout.flush();
  }
};
int main(int argc, char **argv) {
  assert(argc == 4);
  int n = atoi(argv[1]), e = atoi(argv[2]), d = atoi(argv[3]);
  assert(0 < e && e < n && n <= 6 && d > 0 && d <= 3 && e % d == 0 &&
         n % d == 0);
  Universe(n, e, d).run();
}
