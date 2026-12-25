// Joint rotation/character feasibility near the first visible free words.
// One byte per set of three obligations, six low bits for successor edges.
// A separate terminal sentinel never conflicts with an incoming edge.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
namespace {
using L = uint64_t;
constexpr int N = 429;
constexpr L low = 0x0101010101010101ULL;
constexpr L even = 0x0001000100010001ULL;
constexpr L carry = 0x7f7f7f7f7f7f7f7fULL;
constexpr L no_turn = 0x0101010100000000ULL;
constexpr L early = 0x0000ffff0000ffffULL;
struct Edge {
  int dst, t, back;
};
using Adj = array<array<Edge, 6>, N>;
struct Query {
  array<int, 7> path;
  array<int, 8> state;
  int reverse, tag, schedule;
};
struct Machine {
  int n;
  vector<array<int, 4>> next;
  vector<int> h, d;
  Machine() {
    int m;
    cin >> m;
    n = m * 8;
    next.resize(n);
    h.assign(n, 255);
    d.assign(n, 255);
    vector<array<int, 4>> prev(n, {-1, -1, -1, -1});
    vector<int> Q;
    for (int k = 0; k < m; k++) {
      int out, A, B;
      cin >> out >> A >> B;
      for (int l = 1; l < 9; l++) {
        int i = k * 8 + l - 1;
        if (out) {
          assert(out == -1);
          d[i] = 0;
          Q.push_back(i);
        }
        for (int t = 0; t < 4; t++) {
          int x = l / 3, y = l % 3;
          int a = t >= 2 ? x : y, z = a == 0 ? k : a == 1 ? A : B;
          int delta = t % 2 ? 1 : -1;
          if (t < 2)
            x = (x + delta * y + 3) % 3;
          else
            y = (y + delta * x + 3) % 3;
          int j = 8 * z + 3 * x + y - 1;
          assert(prev[j][t] < 0);
          prev[j][t] = i;
          next[i][t] = j;
        }
      }
    }
    for (int j = 0; j < int(Q.size()); j++) {
      int i = Q[j];
      for (int v : prev[i])
        if (d[v] == 255) {
          d[v] = 1 + d[i];
          Q.push_back(v);
        }
    }
    assert(int(Q.size()) == n);
    Q.clear();
    for (int i = 0; i < 8; i++) {
      Q.push_back(i);
      h[i] = 0;
      assert(d[i] == 28);
    }
    for (int j = 0; j < int(Q.size()); j++) {
      int i = Q[j];
      for (int v : next[i])
        if (h[v] == 255) {
          h[v] = 1 + h[i];
          Q.push_back(v);
        }
    }
    assert(int(Q.size()) == n);
  }
};
struct Graph {
  int root, goal;
  Adj V;
  vector<Query> ask;
  int edge(int i, int j) const {
    for (int l = 0; l < 6; l++)
      if (V[i][l].dst == j)
        return l;
    abort();
  }
  void enum6(int depth, Query &q, int i, const Machine &M) {
    q.path[depth] = i;
    if (depth == 6) {
      ask.push_back(q);
      return;
    }
    for (int k = 0; k < 6; k++) {
      Edge a = V[i][k];
      if (depth && q.path[depth - 1] == a.dst)
        continue;
      auto r = q;
      for (int &s : r.state)
        s = M.next[s][a.t];
      r.reverse = a.back;
      r.tag |= a.dst == goal;
      enum6(depth + 1, r, a.dst, M);
    }
  }
  Graph(const Machine &M) {
    cin >> root >> goal;
    assert(root != goal);
    for (auto &row : V)
      for (auto &x : row)
        cin >> x.dst >> x.t;
    for (int i = 0; i < N; i++)
      for (auto &x : V[i])
        x.back = edge(x.dst, i);
    Query q{};
    iota(q.state.begin(), q.state.end(), 0);
    enum6(0, q, root, M);
    assert(ask.size() == 18750);
    for (int i = 0; i < int(ask.size()); i++)
      ask[i].schedule = i % 5 != 0;
  }
};
struct Layer {
  vector<int> index;
  vector<array<L, N>> data;
  Layer(const Machine &M, int k, int n) : index(M.n, -1) {
    int m = 0;
    for (int i = 0; i < M.n; i++)
      if (M.h[i] <= k && M.d[i] <= n - k)
        index[i] = m++;
    data.resize(m);
  }
};
struct Table {
  const Machine &M;
  const Graph &G;
  int n;
  vector<Layer> R;
  Table(const Machine &M, const Graph &G, int n) : M(M), G(G), n(n) {
    for (int i = 0; i <= n; i++)
      R.emplace_back(M, i, n);
    for (auto &z : R[n].data)
      z[G.root] = 64 * even;
    for (int k = n - 1; k >= 6; k--) {
      auto &X = R[k];
      auto &Y = R[k + 1];
      for (int i = 0; i < M.n; i++) {
        int u = X.index[i];
        if (u < 0)
          continue;
        int target[4];
        for (int t = 0; t < 4; t++)
          target[t] = Y.index[M.next[i][t]];
        auto &row = X.data[u];
        for (int v = 0; v < N; v++) {
          L mask = 0;
          for (int e = 0; e < 6; e++) {
            auto a = G.V[v][e];
            int y = target[a.t];
            if (y < 0)
              continue;
            L s = Y.data[y][a.dst] & ~(no_turn << a.back);
            // Nonempty byte selects its incoming edge. No carries cross bytes.
            mask |= (((s + carry) >> 7) & low) << e;
          }
          if (v == G.goal)
            mask |= (mask & (even * 63)) << 8;
          if (v == G.root)
            mask &= early;
          row[v] = mask;
        }
      }
    }
  }
  L choices(int k, int label, int v, int reverse, bool done) const {
    auto &Z = R[k];
    int i = Z.index[label];
    if (i < 0)
      return 0;
    L b = Z.data[i][v] & ~(no_turn << reverse);
    if (done)
      b |= (b & (even * 63)) << 8;
    return b;
  }
  int feasible(const Query &q) const {
    L v = 0;
    for (auto i : q.state)
      v |= choices(6, i, q.path[6], q.reverse, q.tag);
    int flags = 0;
    for (int j = 0; j < 8; j++)
      if (v >> (8 * j) & 255)
        flags |= 1 << j;
    for (int j = 0; j < 8; j++)
      if (flags >> j & 1)
        for (int e = 0; e < 3; e++)
          assert(flags >> (j & ~(1 << e)) & 1);
    return flags;
  }
  vector<int> witness(const Query &q, int mode) const {
    vector<int> seq(q.path.begin(), q.path.end());
    int v = seq.back(), j = q.reverse;
    int a = 0;
    while (a < 8 && !(choices(6, q.state[a], v, j, q.tag) >> (8 * mode) & 63))
      a++;
    assert(a < 8);
    int state = q.state[a];
    bool done = q.tag;
    for (int k = 6; k < n; k++) {
      L bits = choices(k, state, v, j, done) >> (8 * mode) & 63;
      assert(bits);
      auto edge = G.V[v][__builtin_ctzll(bits)];
      j = edge.back;
      done |= edge.dst == G.goal;
      state = M.next[state][edge.t];
      v = edge.dst;
      seq.push_back(v);
    }
    assert(v == G.root && (!(mode & 1) || done));
    int sign = 0;
    // Replay the complete route and the eight labels independently.
    array<int, 8> word;
    iota(word.begin(), word.end(), 0);
    for (int k = 1; k <= n; k++) {
      if (k < n && (mode & 2))
        assert(seq[k] != G.root);
      if (k > 1 && (mode & 4) && !(k == 7 && q.reverse == 6))
        assert(seq[k] != seq[k - 2]);
      int t = G.V[seq[k - 1]][G.edge(seq[k - 1], seq[k])].t;
      for (int &z : word)
        z = M.next[z][t];
    }
    assert(word[a] == state && !M.d[state]);
    for (int z : word)
      sign += !M.d[z];
    assert(sign);
    seq.push_back(a);
    seq.push_back(sign);
    return seq;
  }
};
} // namespace
int main() {
  Machine M;
  int jobs;
  cin >> jobs;
  for (int j = 0; j < jobs; j++) {
    Graph G(M);
    Table X(M, G, 28), Y(M, G, 29);
    using Key = array<int, 4>;
    map<Key, pair<int, int>> bins;
    int r = 0;
    array<int, 11> detail{};
    for (int i = 0; i < int(G.ask.size()); i++) {
      auto &q = G.ask[i];
      if (find(q.path.begin() + 1, q.path.end(), G.root) != q.path.end())
        continue;
      int first = 40;
      for (int s : q.state)
        first = min(first, 6 + M.d[s]);
      int a = X.feasible(q), b = Y.feasible(q);
      // Test every next physical address before reading any suffix.
      int v = q.path.back();
      unsigned usable = 0;
      for (int s : q.state)
        for (int t = 0; t < 4; t++)
          if (M.d[M.next[s][t]] == 21)
            usable |= 1U << t;
      assert(usable == 0 || usable == 3 || usable == 12 || usable == 15);
      assert((first == 28) == bool(usable));
      bool now = false, rev = false, early = false, once = false;
      for (int e = 0; e < 6; e++) {
        auto move = G.V[v][e];
        if (!(usable >> move.t & 1))
          continue;
        if (e == q.reverse) {
          rev = true;
          continue;
        }
        if (move.dst == G.root) {
          early = true;
          // Permit the root at step seven only.
          if (a < 255)
            for (auto newedge : G.V[move.dst]) {
              if (newedge.dst == v)
                continue;
              for (int s : q.state) {
                int j = M.next[M.next[s][move.t]][newedge.t];
                if (X.choices(8, j, newedge.dst, newedge.back,
                              q.tag || newedge.dst == G.goal) >>
                    56)
                  once = true;
              }
            }
          continue;
        }
        now = true;
        detail[4]++;
        bool doable = false, open = false;
        for (int s : q.state) {
          int j = M.next[s][move.t];
          if (X.choices(7, j, move.dst, move.back,
                        q.tag || move.dst == G.goal) >>
              56)
            doable = true;
          for (auto ne : G.V[move.dst]) {
            if (ne.dst == v || ne.dst == G.root)
              continue;
            if (M.d[M.next[j][ne.t]] == 20)
              open = true;
          }
        }
        assert(!doable || open);
        detail[5] += doable;
        detail[6] += open;
        if (!doable && open && !detail[9]) {
          detail[9] = i + 1;
          detail[10] = move.dst;
        }
      }
      assert((a == 255) == now && b == 255);
      detail[usable == 0 ? 0 : usable == 3 ? 1 : usable == 12 ? 2 : 3]++;
      if (!now && usable) {
        assert(rev && (a == 63) == early);
        auto allow = q;
        allow.reverse = 6;
        if (X.feasible(allow) == 255) {
          auto P = X.witness(allow, 7);
          assert(P[7] == P[5]);
          detail[7]++;
        }
        detail[8] += once;
      }
      Key key = {q.schedule, first, a, b};
      auto &[count, example] = bins[key];
      if (!count)
        example = i;
      count++;
      if (a == 255)
        X.witness(q, 7);
      else if (b == 255)
        Y.witness(q, 7);
      else
        r++;
    }
    cout << j << " " << r << " " << bins.size();
    for (int x : detail)
      cout << " " << x;
    cout << "\n";
    for (auto &[key, v] : bins) {
      auto &q = G.ask[v.second];
      for (int w : key)
        cout << w << " ";
      cout << v.first << " " << v.second;
      for (auto *Z : {&X, &Y}) {
        int bits = Z->feasible(q);
        int mode = -1;
        for (int i = 0; i < 8; i++)
          if (bits >> i & 1) {
            if (mode < 0 || __builtin_popcount(i) >= __builtin_popcount(mode))
              mode = i;
          }
        cout << " " << mode;
        if (mode >= 0)
          for (int x : Z->witness(q, mode))
            cout << " " << x;
      }
      cout << "\n";
    }
  }
  return 0;
}
