// Compare every total on four address pairs before choosing orientations.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
using namespace std;
using K = int64_t;
using W = array<int, 8>;
using V = array<K, 8>;
using Four = array<int, 4>;

constexpr int P[4][2] = {{0, 2}, {1, 4}, {3, 6}, {5, 7}};
constexpr Four SIG[6] = {{-1, -1, -1, -1}, {-1, -1, 1, 0}, {-1, 1, 0, 1},
                         {-1, 1, 1, -1},   {-1, 0, -1, 1}, {0, -1, 1, 1}};
int owner[1024], used[200], size_now;
struct Mark {
  int value, code;
};
struct Option {
  int a, b, n = 0;
  Mark demands[24];
  bool add() const {
    for (int k = 0; k < n; ++k) {
      auto [y, z] = demands[k];
      if (!owner[y]) {
        owner[y] = z;
        used[size_now++] = y;
      } else if (owner[y] != z)
        return false;
    }
    return true;
  }
  void put(int v, int code) {
    if (v < 0)
      code = -code;
    demands[n++] = {abs(v), code};
    demands[n++] = {2 * abs(v), code + (code > 0 ? 6 : -6)};
  }
};
inline void reset(int i) {
  while (size_now > i)
    owner[used[--size_now]] = 0;
}

long long totals, cells, four, axis, ties, oriented, tried;
Four T;
int base[6], sizes[4], order0[4], taken[4][2], h;
Option lists[4][192];
W shifts[8];
V records[371];
K key0[8192];
int where0[8192], stamp[8192], current;
int limit;

inline K dot(const V &r, const W &w) {
  K x = 0;
  for (int j = 0; j < 8; ++j)
    x += r[j] * w[j];
  return x;
}

bool full(W w, bool local = false) {
  oriented++;

  for (int j = 1; j < 8 && !local; ++j) {
    W a;
    for (int k = 0; k < 8; ++k)
      a[k] = w[shifts[j][k]];
    if (a < w && a[0] + a[2] == T[0])
      return false;
  }
  tried++;
  current++;
  if (current == 1000000000) {
    fill_n(stamp, 8192, 0);
    current = 1;
  }
  for (int i = 0; i < 371; ++i) {
    K x = dot(records[i], w);
    for (int j = -1; j < 8; ++j) {
      K y = x - (j < 0 ? 0 : records[i][j] * w[j]);
      int k = (uint64_t(y) * 0x9e3779b97f4a7c15ull) >> 51;
      while (stamp[k] == current && key0[k] != y)
        k = (k + 1) % 8192;
      if (stamp[k] == current && where0[k] != i)
        return false;
      stamp[k] = current;
      key0[k] = y;
      where0[k] = i;
    }
  }
  cout << "weight";
  for (int x : w)
    cout << " " << x;
  cout << endl;
  return true;
}
void orient(int k, W &w, bool first) {
  if (k == 4) {
    full(w);
    return;
  }
  int x = taken[k][0], y = taken[k][1];
  auto [i, j] = P[k];
  w[i] = x;
  w[j] = y;
  orient(k + 1, w, first && x == y);
  if (!first && x != y) {
    w[i] = y;
    w[j] = x;
    orient(k + 1, w, false);
  }
}
void search(int depth) {
  if (depth == 4) {
    axis++;
    int tied = 0;
    W w;
    bool seen[361] = {};
    bool forbidden = false;
    int j = 0;
    for (auto &t : taken) {
      tied += t[0] == t[1];
      forbidden |= seen[t[0]] || seen[t[1]];
      seen[t[0]] = seen[t[1]] = true;
      w[P[j][0]] = t[0];
      w[P[j][1]] = t[1];
      j++;
    }
    ties += tied > 0;
    static int offered[5] = {};
    if (!offered[tied]++) {
      cout << "axis " << tied;
      for (int x : w)
        cout << " " << x;
      cout << endl;
    }
    if (forbidden || tied >= 2)
      return;
    orient(0, w, true);
    return;
  }
  int k = order0[depth];
  for (int i = 0; i < sizes[k]; ++i) {
    int t = size_now;
    const auto &q = lists[k][i];
    if (q.add()) {
      taken[k][0] = q.a;
      taken[k][1] = q.b;
      search(depth + 1);
    }
    reset(t);
  }
}

void solve() {
  totals++;
  reset(0);
  Option seeds{};
  for (int i = 0; i < 6; ++i) {
    base[i] = 0;
    for (int j = 0; j < 4; ++j)
      base[i] += T[j] * SIG[i][j];
    if (!base[i])
      return;
    seeds.put(base[i], i + 1);
  }
  if (!seeds.add())
    return;
  cells++;
  int t = size_now;
  for (int j = 0; j < 4; ++j) {
    order0[j] = j;
    sizes[j] = 0;
    for (int a = 1; a <= T[j] / 2; ++a) {
      int b = T[j] - a;
      Option &q = lists[j][sizes[j]];
      q.a = a;
      q.b = b;
      q.n = 0;
      bool ok = true;
      for (int i = 0; i < 6; ++i) {
        if (!SIG[i][j])
          continue;
        int x = base[i] - a * SIG[i][j], y = base[i] - b * SIG[i][j];
        if (!x || !y) {
          ok = false;
          break;
        }
        q.put(x, i + 1);
        if (x != y)
          q.put(y, i + 1);
      }
      if (ok && q.add())
        ++sizes[j];
      reset(t);
    }
    if (!sizes[j])
      return;
  }
  ++four;
  sort(order0, order0 + 4, [](auto x, auto y) {
    return make_pair(sizes[x], x) < make_pair(sizes[y], y);
  });
  search(0);
}

int main(int argc, char **argv) {
  assert(argc >= 2);
  limit = atoi(argv[1]);
  assert(limit >= 8 && limit <= 360);
  int n;
  cin >> n;
  assert(n == 371);
  for (auto &w : shifts)
    for (int &i : w)
      cin >> i;
  for (auto &w : records)
    for (K &i : w)
      cin >> i;
  assert(cin);
  if (argc > 2) {
    W v;
    for (int &x : v)
      cin >> x;
    assert(cin);
    for (int i = 0; i < 8; i++)
      for (int j = i; j < 8; j++) {
        W w = v;
        long long n = 0;
        for (int a = 1; a < v[i] + (i == j ? 0 : v[j]); a++)
          for (int b = 1; b < (i == j ? 2 : v[i] + v[j] - a); b++) {
            if (i != j && (a == v[i] || b == v[j]))
              continue;
            w[j] = b;
            w[i] = a;
            assert(!full(w, true));
            n++;
          }
        cout << "local " << i << " " << j << " " << n << endl;
      }
    return 0;
  }
  for (h = 8; h <= limit; ++h) {
    totals = cells = four = axis = ties = oriented = tried = 0;
    for (int a = 2; 4 * a <= h; ++a)
      for (int b = a; a + b + 2 * a <= h; ++b)
        for (int c = a; a + b + c + a <= h; ++c) {
          T = {a, b, c, h - a - b - c};
          solve();
        }
    cout << "count " << h << " " << totals << " " << cells << " " << four << " "
         << axis << " " << ties << " " << oriented << " " << tried << endl;
  }
}
