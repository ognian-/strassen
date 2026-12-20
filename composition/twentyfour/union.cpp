// Exact continuation counts on the 14 independent insertion addresses.
// Source and observation alias are independently resettable controls.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Z = int64_t;
using Bits = __uint128_t;
constexpr int N = 1 << 14, P = 12;
constexpr int A = 1 << 12, B = 1 << 13;
using Value = array<Z, 2>;
using Row = array<Value, 2 * P>;
using Grid = vector<Row>;
int weights[P];
long long pairs_checked = 0;

void count(const Grid &f) {
  // Elementary equalities on the source axis (both alias values) and
  // alias axis (every source). Prefix AND gives exact suffix equality.
  vector<Bits> eq(N);
  vector<int> live(N);
  for (int m = N - 1; m >= 0; m--) {
    int k = 0;
    Bits same = 0;
    bool alias = true;
    for (int i = 0; i < P; i++) {
      alias &= f[m][i * 2] == f[m][i * 2 + 1];
      for (int j = 0; j < i; j++) {
        if (f[m][i * 2] == f[m][j * 2] && f[m][i * 2 + 1] == f[m][j * 2 + 1])
          same |= Bits(1) << k;
        ++k;
      }
    }
    if (alias)
      same |= Bits(1) << k;
    for (int t = 1; t < N; t *= 2)
      if (!(m & t)) {
        int j = m | t;
        same &= eq[j];
        live[m] |= live[j];
        if (f[m] != f[j])
          live[m] |= t;
        pairs_checked++;
      }
    eq[m] = same;
  }
  vector<int> seen(N, -1);
  long long total = 0, clear = 0, maskcount = 0;
  for (int m = 0; m < N; m++) {
    int &rep = seen[live[m]];
    if (rep >= 0) {
      assert(eq[rep] == eq[m]);
      continue;
    }
    ++maskcount;
    rep = m;
    int rows = 0, k = 0;
    for (int i = 0; i < P; i++) {
      bool distinct = true;
      for (int j = 0; j < i; j++)
        if (eq[m] >> k++ & 1)
          distinct = false;
      rows += distinct;
    }
    int sources = rows * (2 - int(eq[m] >> k & 1));
    total += sources;
    if (!m)
      clear = Z(sources) << __builtin_popcount(live[0]);
  }
  cout << " " << total << " " << clear << " " << maskcount << " " << live[0];
}

void transform(vector<Z> &a) {
  for (int bit = 1; bit < N; bit *= 2)
    for (int m = 0; m < N; m++)
      if (!(m & bit)) {
        Z x = a[m], y = a[m | bit];
        a[m] = x + y;
        a[m | bit] = x - y;
      }
}
struct Coloring {
  int colors;
  vector<int> blocks;
};
Coloring coloring(const vector<int> &adj) {
  int n = adj.size(), end = 1 << n;
  vector<int> independent(end), colors(end), choice(end);
  independent[0] = 1;
  for (int m = 1; m < end; m++) {
    int t = __builtin_ctz(m);
    independent[m] = independent[m & (m - 1)] && !(m & adj[t]);
    colors[m] = n + 1;
    for (int q = m; q; q = (q - 1) & m)
      if ((q >> t & 1) && independent[q] && colors[m] > 1 + colors[m ^ q]) {
        colors[m] = 1 + colors[m ^ q];
        choice[m] = q;
      }
  }
  vector<int> blocks;
  for (int s = end - 1; s; s ^= choice[s])
    blocks.push_back(choice[s]);
  return {colors.back(), blocks};
}

void policy(const Grid &f, const vector<Z> &valid) {
  int best = N * P + 1, visible = 0, source_colors = 0;
  vector<int> partition, full_graph;
  int mandatory = 0;
  for (int bit = 1; bit < N; bit *= 2)
    if (valid[bit])
      mandatory |= bit;
  for (int s = 0; s < N; s++)
    if (!valid[(N - 1) ^ s]) {
      Grid masks(N);
      vector<int> adj(P);
      for (auto &row : masks)
        for (auto &col : row)
          col = {3, 3};
      for (int m = 0; m < N; m++)
        for (int j = 0; j < P; j++)
          for (int d = 0; d < 2; d++) {
            assert(f[m][2 * j + 1][d] == 3);
            masks[m & s][j][d] &= f[m][2 * j][d];
          }
      for (int m = s;; m = (m - 1) & s) {
        for (int d = 0; d < 2; d++) {
          int one = 0, two = 0;
          for (int i = 0; i < P; i++) {
            auto c = masks[m][i][d];
            assert(c);
            if (c == 1)
              one |= 1 << i;
            if (c == 2)
              two |= 1 << i;
          }
          for (int i = 0; i < P; i++) {
            if (one >> i & 1)
              adj[i] |= two;
            if (two >> i & 1)
              adj[i] |= one;
          }
        }
        if (!m)
          break;
      }
      auto solution = coloring(adj);
      for (int m = s;; m = (m - 1) & s) {
        for (int b : solution.blocks)
          for (int d = 0; d < 2; d++) {
            int shared = 3;
            for (int i = 0; i < P; i++)
              if (b >> i & 1)
                shared &= masks[m][i][d];
            assert(shared != 0);
          }
        if (!m)
          break;
      }
      int states = solution.colors << __builtin_popcount(s);
      if (states < best) {
        best = states;
        partition = solution.blocks;
        visible = s;
      }
      if (s == N - 1) {
        source_colors = solution.colors;
        full_graph = adj;
      }
    }
  // Find a clique of pairwise incompatible masks on the remaining bits.
  // Any assignment to all compulsory bits can be combined with the clique.
  vector<int> free;
  for (int m = 0; m < N; m++)
    if (!(m & mandatory))
      free.push_back(m);
  assert(free.size() <= 16);
  vector<unsigned> edges(free.size());
  for (int i = 0; i < (int)free.size(); i++)
    for (int j = 0; j < i; j++) {
      int a = free[i], b = free[j], diff = a ^ b;
      bool conflict = false;
      // The equal overwritten bits may also be ones. Enumerate retained
      // submasks and every setting of the remaining coordinates directly.
      for (int s = diff; s && !conflict; s = (s - 1) & diff) {
        for (int x = 0; x < N && !conflict; x++)
          if (!(x & s)) {
            for (int k = 0; k < 2 * P && !conflict; k += 2)
              for (int d = 0; d < 2; d++)
                if (!(f[x | (s & a)][k][d] & f[x | (s & b)][k][d]))
                  conflict = true;
          }
      }
      if (conflict) {
        edges[i] |= 1 << j;
        edges[j] |= 1 << i;
      }
    }
  vector<int> clique;
  for (int m = 1; m < 1 << (int)free.size(); m++)
    if (__builtin_popcount(m) > clique.size()) {
      bool ok = true;
      for (int j = 0; j < (int)free.size(); j++)
        if (m >> j & 1)
          if ((m & edges[j]) != (m ^ (1 << j)))
            ok = false;
      if (ok) {
        clique.clear();
        for (int j = 0; j < (int)free.size(); j++)
          if (m >> j & 1)
            clique.push_back(free[j]);
      }
    }
  int lower = (clique.size() * source_colors) << __builtin_popcount(mandatory);
  assert(lower <= best);
  cout << " " << lower << " " << best << " " << mandatory << " " << visible
       << " " << source_colors;
  cout << " " << partition.size();
  for (int v : partition)
    cout << " " << v;
  cout << " " << clique.size();
  for (int v : clique)
    cout << " " << v;
  for (int v : full_graph)
    cout << " " << v;
}

void fixed(const Grid &f) {
  // Every unequal decision pair contributes an XOR difference.
  vector<Z> common(N), ties(N);
  for (int j = 0; j < 2 * P; j++)
    for (int d = 0; d < 2; d++) {
      vector<Z> a(N), b(N), c(N);
      for (int m = 0; m < N; m++) {
        int r = f[m][j][d];
        a[m] = (r == 1);
        b[m] = (r == 2);
        c[m] = (r == 3);
      }
      transform(a);
      transform(b);
      transform(c);
      for (int m = 0; m < N; m++) {
        common[m] += a[m] * b[m];
        ties[m] += a[m] * b[m] + c[m] * (a[m] + b[m]);
      }
    }
  for (auto &v : {&common, &ties}) {
    transform(*v);
    for (int m = 0; m < N; m++)
      assert((*v)[m] >= 0 && (*v)[m] % N == 0);
    for (int bit = 1; bit < N; bit *= 2)
      for (int m = 0; m < N; m++)
        if (m & bit)
          (*v)[m] += (*v)[m ^ bit];
    int best = 99, num = 0, code = 0;
    for (int s = 0; s < N; s++)
      if (!(*v)[(N - 1) ^ s]) {
        int k = __builtin_popcount(s);
        if (k < best) {
          best = k;
          num = 0;
          code = s;
        }
        if (k == best)
          ++num;
      }
    cout << " " << best << " " << num << " " << code;
    for (int j = 0; j < 2 * P; j++) {
      vector<Value> allowed(N, {3, 3});
      for (int m = 0; m < N; m++)
        for (int d = 0; d < 2; d++) {
          auto &x = allowed[m & code][d];
          x &= f[m][j][d];
          assert(x);
        }
    }
  }
  policy(f, common);
}

void witness(const Grid &h, bool collapse) {
  int live = 0;
  long long labels = 0;

  for (int j = 0; j < 2 * P; j++) {
    int end = collapse && (j & 1) ? B : N;
    for (int m = 0; m < end; m++)
      for (Z x : h[m][j])
        if (x) {
          live |= m;
          Z ways = N >> __builtin_popcount(m);
          if (end == B && (m & A))
            ways = ways / 2 * 3;
          labels += ways * weights[j / 2];
        }
  }
  // Under both available aliases full masks expose the status classes.
  vector<int> rows;
  bool distinct = false;
  for (int i = 0; i < P; i++) {
    bool seen = false;
    for (int other : rows) {
      bool equal = true;
      for (int m = 0; m < N && equal; m++)
        for (int j = 0; j < 2; j++)
          if (!(collapse && j && m >= B) &&
              h[m][2 * i + j] != h[m][2 * other + j])
            equal = false;
      if (equal) {
        seen = true;
        break;
      }
    }
    if (!seen)
      rows.push_back(i);
    for (int m = 0; m < N && !distinct; m++) {
      auto y = collapse && m >= B ? Value{0, 0} : h[m][2 * i + 1];
      if (h[m][2 * i] != y)
        distinct = true;
    }
  }
  // If alias outputs agree at full, a collapse may still change the
  // response to inserting just the other alias.
  bool extra = collapse && !distinct && (live & A);
  int n = __builtin_popcount(live);
  if (extra)
    live |= B;
  int clear = (rows.size() * (1 + int(distinct || extra)))
              << __builtin_popcount(live);
  int insert = clear;
  if (extra) {
    // A selected collapses B and the alias status. Otherwise B and
    // the two alias statuses have all four possibilities.
    insert = 5 * rows.size() * (1 << (n - 1));
  }
  cout << " " << insert << " " << clear << " " << labels << " " << live;
}
int main() {
  int clients;
  cin >> clients;
  for (int &w : weights)
    cin >> w;
  vector<int> width(P);
  vector<vector<array<unsigned char, 4>>> tables(
      P, vector<array<unsigned char, 4>>(65536));
  for (int i = 0; i < P; i++) {
    cin >> width[i];
    for (auto &row : tables[i])
      for (auto &u : row) {
        int x;
        cin >> x;
        u = x;
      }
  }
  while (clients--) {
    int axes[14];
    for (int &x : axes)
      cin >> x;
    int active[2 * P][2];
    for (auto &row : active)
      for (int &x : row)
        cin >> x;
    Grid h(N), error(N), actual(N), tie(N), cost(N), canonical(N), retained(N);
    for (int alias = 0; alias < 2; alias++) {
      vector<int> index(N);
      for (int m = 1; m < N; m++) {
        int j = __builtin_ctz(m);
        index[m] =
            index[m & (m - 1)] | (1 << axes[(alias && j == 13) ? 12 : j]);
      }
      for (int i = 0; i < P; i++)
        for (int d = 0; d < 2; d++) {
          int id = 2 * i + alias;
          for (int m = 0; m < N; m++) {
            auto r = tables[i][index[m]];
            Z a = Z(1) << (width[i] - r[d]), b = Z(1) << (width[i] - r[d + 2]);
            int sign = __builtin_parity(m) ? -1 : 1;
            h[m][id][d] = error[m][id][d] = sign * (a - b);
            actual[m][id][d] = sign * a;
          }
          for (int bit = 1; bit < N; bit *= 2)
            for (int m = 0; m < N; m++)
              if (m & bit) {
                error[m][id][d] += error[m ^ bit][id][d];
                actual[m][id][d] += actual[m ^ bit][id][d];
              }
          for (int m = 0; m < N; m++) {
            actual[m][id][d] = (Z(1) << width[i]) - actual[m][id][d];
            auto x = abs(error[m | A][id][d]), y = abs(error[m | B][id][d]);
            tie[m][id][d] = int(x <= y) + 2 * int(y <= x);
            canonical[m][id][d] = x <= y ? 1 : 2;
            int first = 4369 & ~m, second = 8465 & ~m;
            if (alias) {
              if (second & B)
                second ^= A | B;
            }
            cost[m][id][d] = !first && !second                      ? 1
                             : !first || !second || first == second ? 2
                                                                    : 4;
            if (!(active[id][d] & 1))
              first = 0;
            if (!(active[id][d] & 2))
              second = 0;
            retained[m][id][d] = !first && !second                      ? 1
                                 : !first || !second || first == second ? 2
                                                                        : 4;
          }
        }
    }
    cout << "menu";
    count(error);
    count(actual);
    count(tie);
    count(canonical);
    count(cost);
    count(retained);
    witness(h, false);
    witness(h, true);
    fixed(tie);
    bool found = false;
    for (int i = 0; i < 2 * P && !found; i++)
      for (int d = 0; d < 2 && !found; d++) {
        int tab[5][3] = {};
        for (int m = 0; m < N; m++) {
          int t = tie[m][i][d], b = cost[m][i][d];
          if (t == 3)
            continue;
          if (tab[b][3 - t]) {
            int y = tab[b][3 - t] - 1;
            cout << " " << i << " " << d + 2 << " " << b;
            for (auto k : {y, m})
              cout << " " << k << " " << error[k | A][i][d] << " "
                   << error[k | B][i][d];
            found = true;
            break;
          }
          tab[b][t] = m + 1;
        }
      }
    cout << "\n";
  }
  cout << "work " << pairs_checked << "\n";
}
