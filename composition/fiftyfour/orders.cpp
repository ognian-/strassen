// Exhaust small schedules at the swap lower bound. Passing all d binary
// pivots is necessary for an integral inverse. With one erased answer
// every deletion must pass, in particular the deletion of the last row.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using namespace std;
namespace {
using I = long long;
constexpr int N = 14;
using Order = array<int, 8>;
struct Batch {
  Order perm;
  int roots;
  string word;
  I ways = 0;
};
map<Order, Batch> by_end;
vector<Batch> choices[5];
int p, d, full, masks[256], rows[16], pivots[N];
bool frozen, compulsory, erased;
I timings = 0;
string itinerary;
map<int, I> dets;
struct Tally {
  I compressed = 0, actual = 0, coherent = 0, orient = 0;
  string first;
};
map<int, Tally> counts;

void produce(Order s, int roots, string word) {
  if (roots) {
    auto &b = by_end[s];
    if (!b.ways) {
      b.perm = s;
      b.word = word;
      b.roots = roots;
    }
    assert(b.roots == roots);
    b.ways++;
  }
  for (int i = 0; i < 2 * p - 1; i++) {
    int t = 1 << (i % p);
    if ((roots & t) || (frozen && i == p - 1))
      continue;
    swap(s[i], s[i + 1]);
    produce(s, roots | t, word + char('0' + i));
    swap(s[i], s[i + 1]);
  }
}

// Fraction-free Gauss-Jordan. All intermediate entries are minors, up to
// sign. For order at most 14 even 2*(14^7)^2 fits a signed 64-bit integer.
I inverse(I A[N][2 * N]) {
  I w = 1;
  for (int k = 0; k < d; k++) {
    int i = k;
    while (i < d && !A[i][k])
      i++;
    assert(i < d);
    swap(A[i], A[k]);
    I pivot = A[k][k];
    for (i = 0; i < d; i++)
      if (i != k) {
        for (int j = k + 1; j < 2 * d; j++) {
          I v = pivot * A[i][j] - A[i][k] * A[k][j];
          assert(v % w == 0);
          A[i][j] = v / w;
        }
        A[i][k] = 0;
      }
    w = pivot;
  }
  return w;
}

int phase(int r) { return (popcount(unsigned(r & 0xaa)) % 2) ? -1 : 1; }

void price(I ways) {
  I M[N][2 * N]{};
  for (int i = 0; i < d; i++) {
    int m = masks[rows[i]];
    for (int j = 0; j < d; j++)
      M[i][j] = (m >> j) & 1;
    M[i][d + i] = 1;
  }
  I w = inverse(M);
  assert(w % 2);
  dets[abs(w)] += ways;
  if (abs(w) != 1)
    return;
  int weight = 0;
  bool coherent = true, ok = true;
  int signs[N][N]{};
  for (int r = 0; r <= full; r++) {
    int q = masks[r];
    if (!q || r > (r ^ full))
      continue;
    int a[N]{};
    for (int v = q; v; v &= v - 1) {
      int i = countr_zero(unsigned(v));
      for (int j = 0; j < d; j++)
        a[j] += M[i][d + j];
    }
    int t = 0, k = -1;
    for (int j = 0; j < d; j++) {
      if (erased && q == masks[rows[d]] && abs(a[j]) != 1)
        return;
      t += abs(a[j]);
      if (!a[j])
        continue;
      if (k == -1)
        k = j;
      int s = (a[k] < 0) == (a[j] < 0) ? 1 : -1;
      if (s != phase(rows[k]) * phase(rows[j]))
        coherent = false;
      if (signs[k][j] && signs[k][j] != s)
        ok = false;
      signs[k][j] = signs[j][k] = s;
    }
    weight = max(weight, t);
  }
  for (int k = 0; k < d && ok; k++)
    for (int i = 0; i < d; i++)
      if (signs[i][k])
        for (int j = 0; j < d; j++)
          if (signs[k][j]) {
            int s = signs[i][k] * signs[k][j];
            if (signs[i][j] && signs[i][j] != s)
              ok = false;
            signs[i][j] = s;
          }
  assert(!coherent || ok);
  auto &r = counts[weight];
  if (!r.actual)
    r.first = itinerary;
  r.actual += ways;
  r.compressed++;
  if (coherent)
    r.coherent += ways;
  if (ok)
    r.orient += ways;
}

int pivot(int x) {
  int v = masks[x];
  while (v) {
    int j = countr_zero(unsigned(v));
    if (!pivots[j]) {
      pivots[j] = v;
      return j;
    }
    v ^= pivots[j];
  }
  return -1;
}

void walk(const Order &s, int k, int more, int sum, I ways) {
  int left = d + erased - k;
  if (!more) {
    assert(!left);
    if (!erased || sum == 0)
      price(ways);
    return;
  }
  int cap = p - frozen;
  for (int h = max(1, left - cap * (more - 1)); h <= min(cap, left - more + 1);
       h++) {
    if (compulsory && k == p && h != 1)
      continue;
    for (const auto &b : choices[h]) {
      timings++;
      Order u{};
      for (int i = 0; i < 2 * p; i++)
        u[i] = s[b.perm[i]];
      int used[4], n = 0, t = k, x = sum;
      bool valid = true;
      for (int r = 0; r < p; r++)
        if (b.roots >> r & 1) {
          int a = 0;
          for (int j = r + 1; j <= r + p; j++)
            a |= 1 << u[j];
          if (t < d) {
            int y = pivot(a);
            if (y < 0) {
              valid = false;
              break;
            }
            used[n++] = y;
          }
          rows[t++] = a;
          x ^= masks[a];
        }
      if (valid) {
        auto size = itinerary.size();
        if (size)
          itinerary += ".";
        itinerary += b.word;
        walk(u, t, more - 1, x, ways * b.ways);
        itinerary.resize(size);
      }
      while (n)
        pivots[used[--n]] = 0;
    }
  }
}
} // namespace
int main() {
  int checkpoints;
  cin >> p >> d >> checkpoints >> frozen >> compulsory >> erased;
  assert(cin && p >= 2 && p <= 4 && d <= N);
  full = (1 << (2 * p)) - 1;
  for (int i = 0; i <= full; i++)
    cin >> masks[i];
  assert(cin);
  Order s{};
  for (int i = 0; i < 2 * p; i++)
    s[i] = i;
  produce(s, 0, "");
  for (auto &[u, b] : by_end)
    choices[b.word.size()].push_back(b);
  int z = 0;
  for (int r = 0; r < p; r++) {
    rows[r] = ((1 << p) - 1) << (r + 1);
    int q = pivot(rows[r]);
    assert(q >= 0);
    z ^= masks[rows[r]];
  }
  walk(s, p, checkpoints - 1, z, 1);
  cout << "trials " << timings << "\n";
  for (auto [d0, c] : dets)
    cout << "det " << d0 << " " << c << "\n";
  for (auto &[w, r] : counts)
    cout << "hit " << w << " " << r.compressed << " " << r.actual << " "
         << r.coherent << " " << r.orient << " " << r.first << "\n";
}
