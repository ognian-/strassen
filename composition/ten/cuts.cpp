// Directed cut packing for an undirected unit graph with a set of free roots.
// Reverse arcs point out of the region being grown. A charged cut makes
// every entering arc free. Future regions are closed under these free arcs.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
constexpr int N = 32768;
int norm(int x) { return x >= N ? x ^ 65535 : x; }
struct Packing {
  vector<int> g[N];
  int marked[N] = {}, stamp = 0;
  unsigned long long free_edge[N] = {};
  unsigned long long label[N] = {};
  vector<int> touched, queue;
  int root;
  bool grow(int terminal) {
    stamp++;
    queue.clear();
    auto add = [&](int x) {
      if (marked[x] != stamp) {
        marked[x] = stamp;
        queue.push_back(x);
      }
    };
    add(terminal);
    for (int i = 0; i < int(queue.size()); i++) {
      int x = queue[i];
      if (x == root)
        return false;
      for (auto bits = free_edge[x]; bits; bits &= bits - 1)
        add(g[x][__builtin_ctzll(bits)]);
    }
    for (int x : queue) {
      if (!free_edge[x])
        touched.push_back(x);
      for (unsigned j = 0; j < g[x].size(); j++)
        if (marked[g[x][j]] != stamp)
          free_edge[x] |= 1ull << j;
    }
    return true;
  }
  int bound(const vector<int> &terms, int r, int goal, bool record = false) {
    for (int x : touched)
      free_edge[x] = 0;
    touched.clear();
    root = terms[r];
    vector<int> pending;
    for (int x : terms)
      if (x != root)
        pending.push_back(x);
    int cost = 0;
    while (!pending.empty()) {
      int j = 0;
      for (int x : pending)
        if (grow(x)) {
          if (record)
            for (int u : queue)
              label[u] |= 1ull << cost;
          pending[j++] = x;
          if (++cost >= goal)
            return cost;
        }
      pending.resize(j);
    }
    return cost;
  }
  void verify(const vector<int> &terms, int r, int goal) {
    assert(goal <= 63 && r < int(terms.size()));
    fill(label, label + N, 0);
    int paid = bound(terms, r, goal, true);
    assert(paid == goal && !label[terms[r]]);
    unsigned long long hit = 0;
    for (int t : terms)
      hit |= label[t];
    assert(hit == (1ull << goal) - 1);
    // At most one region separates each ordered pair of neighbours
    // in the given direction, independently of how growth was priced.
    for (int u = 0; u < N; u++)
      if (label[u])
        for (int v : g[u]) {
          auto diff = label[u] & ~label[v];
          assert(!(diff & (diff - 1)));
        }
  }
};
#ifndef CUT_LIBRARY
int main() {
  static Packing a;
  int y, m, n, goal, rounds;
  cin >> y >> m >> n >> goal >> rounds;
  auto id = [&](int x) { return x == y ? 0 : x; };
  for (int i = 0; i < m; i++) {
    int mask, s;
    cin >> mask >> s;
    for (int x = 0; x < N; x++)
      if ((x & mask) == s || (x & mask) == (s ^ mask)) {
        int u = id(x), v = id(norm(x ^ mask));
        if (u != v)
          a.g[u].push_back(v);
      }
  }
  for (auto &row : a.g)
    assert(row.size() <= 64);
  for (int i = 0; i < n; i++) {
    vector<int> terms = {0};
    for (int j = 0; j < 16; j++) {
      int x;
      cin >> x;
      if (id(x))
        terms.push_back(x);
    }
    int best = 0, win = 0;
    std::mt19937 rng(1001);
    int key = -1;
    if (!rounds)
      cin >> key;
    for (int h = 0; h < (rounds ? rounds : 1 + key / 32) && best < goal; h++) {
      if (h)
        for (int j = 1; j < int(terms.size()); j++)
          std::swap(terms[j], terms[rng() % (j + 1)]);
      if (!rounds) {
        if (h == key / 32) {
          a.verify(terms, key % 32, goal);
          best = goal;
          win = key;
        }
        continue;
      }
      for (int r = 0; r < int(terms.size()) && best < goal; r++) {
        int v = a.bound(terms, r, goal);
        if (v > best) {
          best = v;
          win = 32 * h + r;
        }
      }
    }
    cout << best << " " << win << "\n";
  }
}
#endif
