// Simultaneous breadth-first distances for the two legal interval-edit graphs.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using mask = unsigned __int128;
using I = int;

using Edge = pair<I, I>;
struct Arc {
  mask x;
  int v, d;
};
struct Node {
  int n = 0;
  vector<Arc> a;
};
int pop(mask a) {
  return __builtin_popcountll(a) + __builtin_popcountll(a >> 64);
}
struct Graph {
  vector<Node> M;
  int root, zero, n;
  vector<int> opt, number;
  Graph() {
    int m;
    cin >> m >> root >> zero;
    M.resize(m);
    for (int j = 0; j < m; j++) {
      int l;
      cin >> l;
      auto &N = M[j];
      N.n = j == 1;
      while (l--) {
        uint64_t a, b;
        int v;
        cin >> a >> b >> v;
        assert(v < j);
        N.a.push_back({(mask(a) << 64) | b, v, N.n});
        N.n += M[v].n;
      }
    }
    n = M[root].n;
    number.assign(n, -1);
    auto same = [&](auto &rec, int w, int z, int i) -> void {
      if (w == z) {
        for (int j = 0; j < M[w].n; j++) {
          number[i + j] = opt.size();
          opt.push_back(i + j);
        }
        return;
      }
      for (auto b : M[z].a)
        for (auto a : M[w].a)
          if (a.x == b.x)
            rec(rec, a.v, b.v, i + a.d);
    };
    same(same, root, zero, 0);
    assert(int(opt.size()) == M[zero].n);
  }
  vector<Edge> edges;
  // Mode zero has identical prefixes. One is inside the substitution.
  // Mode two forbids further mismatches. Enumerate each undirected edge once.
  void both(int u, int v, int i, int j, int mode = 0, mask a = 0, mask b = 0) {
    if (u == v && mode == 2) {
      for (int l = 0; l < M[u].n; l++)
        edges.emplace_back(i + l, j + l);
      return;
    }
    if (u == 1) {
      if (mode)
        edges.emplace_back(i, j);
      return;
    }
    for (auto x : M[u].a)
      for (auto y : M[v].a) {
        if (x.x == y.x)
          both(x.v, y.v, i + x.d, j + y.d, mode ? 2 : 0);
        else if (mode == 0 && x.x < y.x && pop(x.x ^ y.x) == 2)
          both(x.v, y.v, i + x.d, j + y.d, 1, x.x & ~y.x, y.x & ~x.x);
        else if (mode == 1 && (x.x & ~y.x) == a && (y.x & ~x.x) == b)
          both(x.v, y.v, i + x.d, j + y.d, 1, a, b);
      }
  }
  vector<int> lookup, G;
  void build(bool low) {
    edges.clear();
    int t = low ? zero : root;
    int size = M[t].n;
    both(t, t, 0, 0);
    lookup.assign(size + 1, 0);
    G.resize(2 * edges.size());
    for (auto [a, b] : edges) {
      lookup[a]++;
      lookup[b]++;
    }
    partial_sum(lookup.begin(), lookup.end(), lookup.begin());
    for (auto [a, b] : edges) {
      G[--lookup[a]] = b;
      G[--lookup[b]] = a;
    }
    vector<Edge>().swap(edges);
  }
};
vector<Edge> products(Graph &A, Graph &B, int extra) {
  vector<Edge> P;
  map<pair<int, int>, bool> ok;
  auto allowed = [&](auto &me, int u, int v) -> bool {
    if (u == 1)
      return true;
    auto [it, fresh] = ok.emplace(pair{u, v}, false);
    if (fresh)
      for (auto x : A.M[u].a)
        for (auto y : B.M[v].a)
          if (!(y.x & ~x.x) && me(me, x.v, y.v))
            return it->second = true;
    return it->second;
  };
  auto walk = [&](auto &r, int u, int v, int i, int j) -> void {
    if (u == 1) {
      if (extra != 0)
        i = A.opt[i];
      if (extra != 1)
        j = B.opt[j];
      if ((A.number[i] < 0) == (extra == 0) &&
          (B.number[j] < 0) == (extra == 1))
        P.emplace_back(i, j);
      return;
    }
    for (auto x : A.M[u].a)
      for (auto y : B.M[v].a)
        if (!(y.x & ~x.x) && allowed(allowed, x.v, y.v))
          r(r, x.v, y.v, i + x.d, j + y.d);
  };
  walk(walk, extra == 0 ? A.root : A.zero, extra == 1 ? B.root : B.zero, 0, 0);
  return P;
}

// R links an optimum of B to every compatible terminal word of A.
// Each bit describes one source schedule on B (groups of 64 at once).
using Table = vector<vector<int>>;
using Byte = uint8_t;
using Cost = vector<Byte>;
constexpr Byte inf = 100;
Cost distance_table(Graph &H, const Table &R, const Cost &delays, int sources,
                    bool low) {
  int n = H.lookup.size() - 1, m = H.opt.size();
  Cost D(sources * m, inf);
  vector<uint64_t> old(n), next(n);

  for (int beg = 0; beg < sources; beg += 64) {
    fill(old.begin(), old.end(), 0);
    int K = min(64, sources - beg);
    int last = 0;
    vector<vector<pair<int, uint64_t>>> wait(inf);
    for (int j = 0; j < K; j++) {
      if (delays.empty()) {
        for (int x : R[beg + j])
          old[low ? H.number[x] : x] |= 1ull << j;
      } else {
        for (int i = 0; i < m; i++) {
          int r = delays[i * sources + beg + j];
          if (r < inf) {
            last = max(last, r);
            wait[r].push_back({low ? i : H.opt[i], 1ull << j});
          }
        }
      }
    }
    for (int d = 0;; d++) {
      assert(d < inf);
      for (auto [i, z] : wait[d])
        old[i] |= z;
      for (int i = 0; i < m; i++) {
        int z = low ? i : H.opt[i];
        uint64_t v = old[z];
        while (v) {
          int j = __builtin_ctzll(v);
          v &= v - 1;
          auto &b = D[(beg + j) * m + i];
          b = min<int>(d, b);
        }
      }
      bool more = false;
      for (int i = 0; i < n; i++) {
        uint64_t x = old[i];
        for (int l = H.lookup[i]; l < H.lookup[i + 1]; l++)
          x |= old[H.G[l]];
        next[i] = x;
        more |= x != old[i];
      }
      if (!more && d >= last)
        break;
      old.swap(next);
    }
  }
  return D;
}
Cost route(Graph &A, Graph &B, const vector<Edge> &P, int extra, bool low) {
  bool rev = extra == 1;
  auto &X = rev ? B : A;
  auto &Y = rev ? A : B;
  Table R(Y.opt.size());
  for (auto [i, j] : P) {
    if (rev)
      swap(i, j);
    assert(Y.number[j] >= 0);
    R[Y.number[j]].push_back(i);
  }
  auto V = distance_table(X, R, {}, Y.opt.size(), low);
  auto W = distance_table(Y, {}, V, X.opt.size(), low);
  if (!rev)
    return W;
  Cost D(W.size());
  for (int i = 0; i < int(A.opt.size()); i++)
    for (int j = 0; j < int(B.opt.size()); j++)
      D[i * B.opt.size() + j] = W[j * A.opt.size() + i];
  return D;
}
vector<int> sizes(Graph &H) {
  int n = H.opt.size();
  vector<int> D(n);
  for (int i = 0; i < n; i++)
    if (!D[i]) {
      vector<int> Q{i};
      D[i] = -1;
      for (size_t j = 0; j < Q.size(); j++)
        for (int k = H.lookup[Q[j]]; k < H.lookup[Q[j] + 1]; k++) {
          int t = H.G[k];
          if (!D[t]) {
            D[t] = -1;
            Q.push_back(t);
          }
        }
      for (int h : Q)
        D[h] = Q.size();
    }
  return D;
}

// Recover one farthest route by an independent ordinary BFS on each graph.
struct Tree {
  vector<int> length, parent;
  Tree(const Graph &H, int start) : length(H.n, 10000000), parent(H.n, -1) {
    vector<int> Q{start};
    length[start] = 0;
    for (size_t j = 0; j < Q.size(); j++) {
      int i = Q[j];
      for (int k = H.lookup[i]; k < H.lookup[i + 1]; k++) {
        int v = H.G[k];
        if (length[v] > length[i] + 1) {
          length[v] = length[i] + 1;
          parent[v] = i;
          Q.push_back(v);
        }
      }
    }
  }
  void output(int t) {
    vector<int> V;
    for (int i = t; i >= 0; i = parent[i])
      V.push_back(i);
    reverse(V.begin(), V.end());
    for (int i : V)
      cout << i << " ";
    cout << "\n";
  }
};
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  int paid;
  cin >> paid;
  Graph A, B;
  int a = A.opt.size(), b = B.opt.size();
  auto P = products(A, B, paid ? 0 : -1);
  auto Q = paid ? products(A, B, 1) : vector<Edge>{};
  cout << a << " " << b << " " << A.n << " " << B.n << " " << P.size() << " "
       << Q.size() << endl;
  Cost D;
  vector<int> C;
  if (!paid) {
    A.build(true);
    B.build(true);
    C = sizes(B);
    D = route(A, B, P, -1, true);
  }
  A.build(false);
  B.build(false);
  cout << A.G.size() << " " << B.G.size() << endl;
  auto E = route(A, B, P, paid ? 0 : -1, false);
  if (paid)
    D = route(A, B, Q, 1, false);
  assert(E.size() == D.size());
  if (paid) {
    for (int j = 0; j < b; j++) {
      int k, target;
      cin >> k >> target;
      assert(0 <= k && k < b);
      for (int i = 0; i < a; i++) {
        assert(E[i * b + j] == E[i * b + k]);
        assert(D[i * b + j] == E[i * b + j] + target);
      }
    }
  }
  map<array<int, 3>, int> counts;
  int far = -1, index = -1;
  for (int i = 0; i < a * b; i++) {
    assert(min(E[i], D[i]) < inf);
    if (!paid)
      assert(E[i] <= D[i]);
    if (paid || D[i] == inf) {
      int t = min(E[i], D[i]);
      if (t > far)
        far = t, index = i;
    }
    counts[{paid ? 0 : C[i % b], D[i], E[i]}]++;
  }
  assert(index >= 0);
  Tree X(A, A.opt[index / b]), Y(B, B.opt[index % b]);
  bool swap = paid && D[index] < E[index];
  int x = -1, y = -1, best = 10000000;
  for (auto [i, j] : (swap ? Q : P)) {
    int d = X.length[i] + Y.length[j];
    if (d < best)
      x = i, y = j, best = d;
  }
  assert(best == far);
  X.output(x);
  Y.output(y);
  for (auto [p, n] : counts)
    cout << p[0] << " " << p[1] << " " << p[2] << " " << n << "\n";
}
