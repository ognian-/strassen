// Joint source obligations. Export the candidate graphs, keeping all
// twelve labelled sources even where many have identical neighborhoods.
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_main
#include "../twentyfive/union.cpp"
#undef main
#pragma GCC diagnostic pop
#include <set>

namespace {
int cells(Graph g) {
  static map<Graph, int> cache;
  if (cache.count(g))
    return cache.at(g);
  int bad[P] = {};
  for (int i = 0; i < P; ++i)
    for (int j = 0; j < P; ++j)
      if (i != j && (g & pair_bit(i, j)))
        bad[i] |= 1 << j;
  vector<int> groups{0};
  for (int i = 0; i < P; ++i) {
    int n = groups.size();
    for (int k = 0; k < n; ++k)
      if (!(groups[k] & bad[i]))
        groups.push_back(groups[k] | (1 << i));
  }
  vector<int> maximal;
  for (auto it = groups.rbegin(); it != groups.rend(); ++it)
    if (none_of(maximal.begin(), maximal.end(),
                [&](int x) { return !(*it & ~x); }))
      maximal.push_back(*it);
  return cache[g] = maximal.size();
}
void quotients(const Rules &a) {
  int best = INT32_MAX;
  vector<int> winner;
  for (int seed = 0; seed < 128; ++seed) {
    Quotient q(a, seed);
    vector<Graph> needed(N);
    int floor = 0, n = 0;
    for (auto it = q.maxima.begin(); it != q.maxima.end(); ++it) {
      int r = *it;
      Graph g = graph(q.a[r]);
      for (int b = 1; b < N; b *= 2)
        g |= needed[q.top[r | b]];
      needed[r] = g;
      floor += color(g).size();
      n += cells(g);
    }
    cout << n << " " << floor << " " << q.maxima.size() << "\n";
    if (n < best) {
      best = n;
      winner = q.top;
    }
  }
  for (int m : winner)
    cout << m << " ";
  cout << "\n";
}
struct Blocks {
  using Field = array<int, 4>;
  using Matrix = array<int, P>;
  vector<Rows> conflict;
  vector<vector<int>> blocks;
  map<int, Matrix> cache;
  vector<Field> data;
  bool bad(int x, int y) const { return conflict[x][y / 64] >> (y % 64) & 1; }
  Matrix edges(int x, int y) {
    int id = x * N + y;
    if (cache.count(id))
      return cache.at(id);
    Matrix row{};
    if (bad(x, y))
      row.fill((1 << P) - 1);
    else {
      int free = (N - 1) ^ (x & y);
      for (int z = free;; z = (z - 1) & free) {
        auto &l = data[x | z], &r = data[y | z];
        for (int i = 0; i < 4; i++)
          if (r[i ^ 1])
            for (int b = l[i]; b; b &= b - 1)
              row[__builtin_ctz(b)] |= r[i ^ 1];
        if (!z)
          break;
      }
    }
    return cache[id] = row;
  }
  void output(const Rules &a) {
    conflict = incompatible(a);
    data.resize(N);
    for (int x = 0; x < N; x++) {
      for (int k = 0; k < 4; k++)
        for (int i = 0; i < P; ++i)
          if ((k & 1 ? a[x].two : a[x].one) >> (2 * i + k / 2) & 1)
            data[x][k] |= 1 << i;
      cout << a[x].one << " " << a[x].two << "\n";
    }
    int n;
    cin >> n;
    for (int i = 0; i < n; ++i) {
      int m, b, z;
      cin >> m >> b >> z;
      blocks.push_back({m});
      if (z >= 0)
        blocks.back().push_back(z);
    }
    vector<int> tested;
    for (int x = 0; x < N; ++x) {
      vector<int> owners;
      for (auto &b : blocks) {
        if (!bad(x, b[0]) || (b.size() == 2 && !bad(x, b[1])))
          owners.insert(owners.end(), b.begin(), b.end());
        if (owners.size() > 4)
          break;
      }
      if (owners.size() > 4)
        continue;
      int count = owners.size();
      assert(count > 0);
      bool old = find(owners.begin(), owners.end(), x) != owners.end();
      cout << x << " " << count;
      for (int i : owners)
        cout << " " << i;
      if (!old)
        owners.push_back(x);
      for (int y : owners) {
        array<U, P> adj{};
        for (int j = 0; j < int(owners.size()); j++) {
          auto m = edges(y, owners[j]);
          for (int i = 0; i < P; ++i)
            adj[i] |= U(m[i]) << (P * j);
        }
        for (auto t : adj)
          cout << " " << t;
      }
      cout << "\n";
      if (!old)
        tested.push_back(x);
    }
    cout << "-1\n";
    for (int x : tested) {
      cout << x;
      for (auto u : conflict[x])
        cout << " " << u;
      cout << "\n";
    }
    cout << "-1\n";
  }
};
} // namespace
int main() {
  Charts charts;
  int trials;
  cin >> trials;
  while (trials--) {
    int j;
    cin >> j;
    auto g = charts.read(j);
    Rules a(N);
    for (int m = 0; m < N; ++m)
      for (int i = 0; i < P; ++i)
        for (int d = 0; d < 2; ++d) {
          auto x = abs(g[m | A][2 * i][d]), y = abs(g[m | B][2 * i][d]);
          if (x < y)
            a[m].one |= 1 << (2 * i + d);
          if (x > y)
            a[m].two |= 1 << (2 * i + d);
        }
    assert(cin);
    cout << j << "\n";
    quotients(a);
    Blocks().output(a);
  }
}
