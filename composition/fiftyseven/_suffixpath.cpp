// Constructor only. The reader verifies signed products on every actual list.
#include <algorithm>
#include <bitset>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <utility>
#include <vector>
using namespace std;
struct Edge {
  int a, b;
};
struct Query {
  vector<Edge> chosen;
  bool path = true;
};
constexpr int M = 300;
using DP = bitset<2 * M + 3>;
int k, head[M], nextpos[M * 2], dest[M * 2], parent[M], root[M], charge[M],
    seq[M], narc;
void arc(int a, int b) {
  dest[narc] = b;
  nextpos[narc] = head[a];
  head[a] = narc++;
}
bool valid(const Query &q, Edge e) {
  if (e.b == e.a + 1 && q.path)
    return true;
  fill(head, head + k + 1, -1);
  fill(root, root + k + 1, -1);
  narc = 0;
  for (auto [a, b] : q.chosen) {
    arc(a, b);
    arc(b, a);
  }
  arc(e.a, e.b);
  arc(e.b, e.a);
  int tail = 0;
  int free[M], nfree = 0, L = 0, H = 0;
  for (int pos = 0; pos <= k; ++pos) {
    int i = pos == 1 ? k : pos == 0 ? 0 : pos - 1;
    if (root[i] >= 0)
      continue;
    parent[i] = -1;
    root[i] = i;
    int start = tail;
    seq[tail++] = i;
    for (int j = start; j < tail; j++) {
      int u = seq[j];
      charge[u] = u % 2 ? -1 : 1;
      for (int a = head[u]; a != -1; a = nextpos[a]) {
        int v = dest[a];
        if (v == parent[u])
          continue;
        if (root[v] >= 0)
          return false;
        root[v] = i;
        parent[v] = u;
        seq[tail++] = v;
      }
    }
    for (int j = tail - 1; j > start; --j)
      charge[parent[seq[j]]] += charge[seq[j]];
    if (i && i != k && charge[i]) {
      free[nfree++] = i;
      if (charge[i] == 1)
        ++H;
      if (charge[i] == -1)
        --L;
    }
  }
  if (root[k] == 0) {
    int length = 0;
    for (int i = k; i != 0; i = parent[i])
      ++length;
    return length == (int)q.chosen.size() + 1;
  }
  bool done[M] = {};
  DP reach[M];
  auto possible = [&](int a, int omit) {
    if (omit == k)
      omit = 0;
    if (a + L + (omit && charge[omit] == -1) <= 1 &&
        a + H - (omit && charge[omit] == 1) >= 0)
      return true;
    if (!done[omit]) {
      done[omit] = true;
      DP cur;
      cur[M] = 1;
      for (int j = 0; j < nfree; ++j)
        if (free[j] != omit) {
          int z = charge[free[j]];
          if (z < 0)
            cur |= cur >> (-z);
          else
            cur |= cur << z;
        }
      reach[omit] = cur;
    }
    return reach[omit][M - a] || reach[omit][M + 1 - a];
  };
  for (int u = 0; u <= k; ++u)
    if (parent[u] >= 0) {
      int g = root[u], a = charge[0], z = charge[u];
      if (g == 0) {
        if (!possible(a - z, 0))
          return false;
      } else if (g == k) {
        if (!possible(a + z, 0))
          return false;
      } else if (!possible(a + z, g) && !possible(a + charge[g] - z, g))
        return false;
    }
  return true;
}
int main(int argc, char **argv) {
  int lo = argc > 1 ? atoi(argv[1]) : 0,
      attempts = argc > 2 ? atoi(argv[2]) : 1;
  int d, n, m;
  while (scanf("%d%d%d", &d, &n, &m) == 3) {
    k = d + 1;
    assert(k < M && !(k % 2));
    vector<vector<int>> inc(n);
    for (int j = 0; j < m; ++j) {
      int a;
      if (scanf("%d", &a) != 1)
        return 1;
      while (a--) {
        int z;
        if (scanf("%d", &z) != 1)
          return 1;
        assert(z >= 0 && z < n);
        inc[z].push_back(j);
      }
    }
    vector<Edge> Q;
    for (int t = 1; t < k; t += 2)
      for (int a = (t == 1); a + t <= k; ++a)
        Q.push_back({a, a + t});
    for (int seed = lo; seed < lo + attempts; ++seed) {
      mt19937 gen(seed);
      vector<int> order(Q.size());
      iota(order.begin(), order.end(), 0);
      if (seed)
        for (int i = d - 1; i > 0; --i)
          swap(order[i], order[gen() % (i + 1)]);
      vector<int> result;
      vector<Query> chosen(m);
      vector<vector<int>> ids(m);
      for (auto &q : chosen)
        q.chosen.push_back({0, 1});
      vector<int> used(Q.size(), -1);
      int chords = 0, steps = 0;
      for (int i = 0; i < n; ++i) {
        for (int row : inc[i])
          for (int j : ids[row])
            used[j] = i;
        for (int j : order)
          if (used[j] != i) {
            bool ok = true;
            for (int row : inc[i]) {
              steps++;
              if (!valid(chosen[row], Q[j])) {
                ok = false;
                break;
              }
            }
            if (!ok)
              continue;
            result.push_back(j);
            chords += (j >= d);
            for (int row : inc[i]) {
              chosen[row].chosen.push_back(Q[j]);
              chosen[row].path = chosen[row].path && j < d;
              ids[row].push_back(j);
            }
            break;
          }
        if (int(result.size()) == i)
          break;
      }
      printf("s %d %d %d %d %d\n", seed, int(result.size()), n, chords, steps);
      if (int(result.size()) == n) {
        printf("w");
        for (int a : result)
          printf(" %d", a);
        printf("\n");
        fflush(stdout);
        break;
      }
      fflush(stdout);
    }
  }
}
