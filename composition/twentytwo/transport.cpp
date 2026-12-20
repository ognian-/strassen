// Flat section feasibility in the quotient of all fibre bases by edge
// relations. Each ambient vector is supplied in local coordinates by the Python
// driver.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using U = unsigned;
using L = unsigned long long;
constexpr int n = 9, d = 18;
struct Basis {
  U v[d] = {};
  U reduce(U x) const {
    while (x) {
      int i = __builtin_ctz(x);
      if (!v[i])
        break;
      x ^= v[i];
    }
    return x;
  }
  bool add(U x) {
    x = reduce(x);
    if (x)
      v[__builtin_ctz(x)] = x;
    return x;
  }
};
using Vec = bitset<n * d>;
Vec at(int i, U v) { return Vec(v) << (i * d); }
struct Quotient {
  Vec piv[n * d];
  void add(Vec x) {
    while (x.any()) {
      auto k = x._Find_first();
      if (!piv[k].any()) {
        piv[k] = x;
        return;
      }
      x ^= piv[k];
    }
  }
};
struct Edge {
  int i, j;
  U a[15], b[15], map[d];
  Vec link[15];
  U apply(U x) const {
    U y = 0;
    for (; x; x &= x - 1)
      y ^= map[__builtin_ctz(x)];
    return y;
  }
};
U reading[n], opt[n][16], count_opt[n], allow[18][2][16];
Edge edge[18];
U nodes, mask;
vector<int> active;
Quotient base;

int check(L packed) {
  Quotient q = base;
  auto point = [&](int i) { return opt[i][(packed >> (4 * i)) & 15]; };
  int root = active.front();
  Vec first = at(root, point(root));
  for (int i : active)
    q.add(first ^ at(i, point(i)));
  L image[d * n] = {};
  int free = 0;
  L section = 0;
  for (int i = n * d - 1; i >= 0; i--)
    if (nodes >> (i / d) & 1) {
      auto &v = q.piv[i];
      if (!v.any())
        image[i] = 1ULL << (free++);
      else
        for (size_t j = v._Find_next(i); j < n * d; j = v._Find_next(j))
          image[i] ^= image[j];
      if (first[i])
        section ^= image[i];
    }
  assert(free <= 42 && section);
  for (int i : active) {
    L piv[42] = {};
    for (int j = 0; j < d; j++) {
      L v = image[i * d + j];
      while (v && piv[__builtin_ctzll(v)])
        v ^= piv[__builtin_ctzll(v)];
      if (!v)
        return -1;
      piv[__builtin_ctzll(v)] = v;
    }
  }
  mt19937_64 rng((packed << 18) | mask);
  // Keep the prescribed reading. Other rows kill the common section.
  for (int attempt = 0; attempt < 32; attempt++) {
    Basis b[n];
    for (int i : active)
      assert(b[i].add(reading[i]));
    int k = 1;
    for (; k < d; k++) {
      bool ok = false;
      for (int rep = 0; rep < 512 && !ok; rep++) {
        L row = rng();
        if (__builtin_parityll(row & section))
          row ^= section & -section;
        U r[n];
        ok = true;
        for (int i : active) {
          U l = 0;
          for (int j = 0; j < d; j++)
            l |= __builtin_parityll(row & image[i * d + j]) << j;
          if (!(r[i] = b[i].reduce(l))) {
            ok = false;
            break;
          }
        }
        if (ok)
          for (int i : active)
            b[i].add(r[i]);
      }
      if (!ok)
        break;
    }
    if (k == d)
      return 1;
  }
  return 0;
}
using Domains = array<U, n>;
void enumerate(Domains dom, U remaining, L packed) {
  if (!remaining) {
    int code = check(packed);
    if (!code)
      throw runtime_error("undecided projection");
    cout << " " << code * static_cast<long long>(packed + 1);
    return;
  }
  int i = -1;
  for (int j : active)
    if ((remaining >> j & 1) &&
        (i < 0 || __builtin_popcount(dom[j]) < __builtin_popcount(dom[i])))
      i = j;
  for (U m = dom[i]; m; m &= m - 1) {
    U a = __builtin_ctz(m);
    auto next = dom;
    bool ok = true;
    for (U bits = mask; bits; bits &= bits - 1) {
      int h = __builtin_ctz(bits);
      auto &e = edge[h];
      if (i != e.i && i != e.j)
        continue;
      int j = e.i + e.j - i;
      if ((remaining >> j & 1) && !(next[j] &= allow[h][i == e.j][a])) {
        ok = false;
        break;
      }
    }
    if (ok)
      enumerate(next, remaining ^ (1u << i), packed | (L(a) << (4 * i)));
  }
}
int main() {
  for (int i = 0; i < n; i++) {
    cin >> reading[i] >> count_opt[i];
    assert(count_opt[i] <= 16);
    for (U h = 0; h < count_opt[i]; h++)
      cin >> opt[i][h];
  }
  for (int k = 0; k < 18; k++) {
    auto &e = edge[k];
    cin >> e.i >> e.j;
    Basis a, b;
    for (int i = 0; i < 15; i++) {
      cin >> e.a[i] >> e.b[i];
      a.add(e.a[i]);
      b.add(e.b[i]);
      e.link[i] = at(e.i, e.a[i]) ^ at(e.j, e.b[i]);
    }
    for (U &v : e.map)
      cin >> v;
    for (U i = 0; i < count_opt[e.i]; i++)
      for (U j = 0; j < count_opt[e.j]; j++) {
        U x = opt[e.i][i], y = opt[e.j][j];
        if ((a.reduce(x) && b.reduce(y)) || (!a.reduce(x) && e.apply(x) == y)) {
          allow[k][0][i] |= 1u << j;
          allow[k][1][j] |= 1u << i;
        }
      }
  }
  while (cin >> nodes >> mask) {
    active.clear();
    for (int i = 0; i < n; i++)
      if (nodes >> i & 1)
        active.push_back(i);
    Basis spans[n];
    base = Quotient{};
    Quotient pair;
    for (int j = 0; j < 18; j++)
      if (mask >> j & 1) {
        auto &e = edge[j];
        for (int k = 0; k < 15; k++) {
          spans[e.i].add(e.a[k]);
          spans[e.j].add(e.b[k]);
          base.add(e.link[k]);
        }
        for (int k = 0; k < d; k++)
          pair.add(at(e.i, 1u << k) ^ at(e.j, e.map[k]));
      }
    int dim = active.size() * d;
    for (auto &x : pair.piv)
      if (x.any())
        dim--;
    assert(0 <= dim && dim <= d);
    Domains dom = {};
    for (int i : active) {
      bool extra = false;
      for (U k = 0; k < count_opt[i]; k++) {
        bool out = spans[i].reduce(opt[i][k]);
        if (!out || !extra)
          dom[i] |= 1u << k;
        extra |= out;
      }
    }
    cout << nodes << " " << mask << " " << dim;
    enumerate(dom, nodes, 0);
    cout << "\n";
  }
}
