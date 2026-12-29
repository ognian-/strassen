// Positive coordinates of a one-dimensional rational sum system. Search
// bases of equations in increasing order of result, with all labels sorted.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
constexpr int MAX = 12;
struct Rule {
  int a, b, k;
};
struct Frame {
  // Coefficients on the remaining *actual* free variables, in order.
  // All entries have the same positive denominator den.
  int dim, den;
  int F[MAX][MAX];
};
static int n;
using Vec = array<int, MAX>;
static vector<Rule> rows;
static long long visited, limit;
static set<Vec> families;
static map<pair<int, int>, Vec> found;
static bool extend(Frame &out, const Frame &u, int a, int b, int k) {
  int D[MAX];
  int p = -1;
  for (int h = 0; h < u.dim; h++) {
    D[h] = u.F[a][h] + u.F[b][h] - u.F[k][h];
    if (D[h])
      p = h;
  }
  if (p < 0)
    return false;
  int m = D[p];
  out.dim = u.dim - 1;
  out.den = abs(m);
  int sign = m > 0 ? 1 : -1;
  for (int i = 0; i < n; ++i) {
    int r = 0, sum = 0;
    bool pos = false;
    for (int h = u.dim - 1; h >= 0; --h)
      if (h != p) {
        // A bordered minor divided by the last pivot.
        long long v = (1LL * u.F[i][h] * m - 1LL * u.F[i][p] * D[h]) * sign;
        assert(v % u.den == 0);
        v /= u.den;
        assert(abs(v) < (1 << 19));
        int j = out.dim - 1 - r++;
        out.F[i][j] = int(v);
        if (i <= k) {
          sum += out.F[i][j] - (i ? out.F[i - 1][j] : 0);
          pos |= sum > 0;
        }
      }
    if (i <= k && !pos)
      return false;
  }
  return true;
}
static void finish(const Frame &u) {
  Vec w = {};
  int d = 0;
  for (int i = 0; i < n; ++i) {
    d = gcd(d, u.F[i][0]);
    if (u.F[i][0] <= (i ? u.F[i - 1][0] : 0))
      return;
  }
  for (int i = 0; i < n; ++i)
    w[i] = u.F[i][0] / d;
  assert(w[n - 1] <= (1 << (n - 1)));
  if (!families.insert(w).second)
    return;
  for (int j = 0; j < n; ++j)
    for (int i = 0; i < j; ++i) {
      d = gcd(w[i], w[j]);
      auto key = make_pair(w[j] / d, w[i] / d);
      auto v = found.find(key);
      if (v == found.end() || v->second[0] > w[0])
        found[key] = w;
    }
}
static void search(const Frame &u, const int *begin, int count) {
  if (++visited > limit) {
    printf("limit %lld\n", limit);
    fflush(stdout);
    exit(23);
  }
  if (u.dim == 1) {
    finish(u);
    return;
  }
  int rem = u.dim - 1;
  if (count < rem)
    return;
  for (int i = 0; i <= count - rem; ++i) {
    auto [a, b, k] = rows[begin[i]];
    if (rem == 1 && k < n - 1)
      continue;
    Frame out;
    if (!extend(out, u, a, b, k))
      continue;
    int J[MAX * MAX * MAX], r = 0;
    if (rem > 1)
      for (int j = i + 1; j < count; ++j) {
        auto [x, y, z] = rows[begin[j]];
        if (z == k ? (a < x && y < b) : (x > a || y > b))
          J[r++] = begin[j];
      }
    search(out, J, r);
  }
}
int main(int argc, char **argv) {
  assert(argc >= 3);
  limit = atoll(argv[1]);
  for (int arg = 2; arg < argc; ++arg) {
    n = atoi(argv[arg]);
    assert(2 <= n && n <= MAX);
    families.clear();
    rows.clear();
    found.clear();
    visited = 0;
    for (int k = 1; k < n; ++k)
      for (int i = 0; i < k; ++i)
        for (int j = i; j < k; ++j)
          rows.push_back({i, j, k});
    Frame u;
    u.dim = n;
    u.den = 1;
    for (int i = 0; i < n; ++i)
      for (int j = 0; j < n; ++j)
        u.F[i][j] = (i == j);
    vector<int> all(rows.size());
    iota(all.begin(), all.end(), 0);
    search(u, all.data(), int(all.size()));
    printf("size %d %lld %zu %zu\n", n, visited, families.size(), found.size());
    for (auto &[p, w] : found) {
      printf("pair %d %d", p.first, p.second);
      for (int i = 0; i < n; ++i)
        printf(" %d", w[i]);
      puts("");
    }
    fflush(stdout);
  }
}
