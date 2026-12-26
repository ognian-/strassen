// An integral basis is feasible precisely when every chosen output column
// admits a dual input row. A separate pass checks the same test modulo four.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <unordered_set>
#include <vector>
using namespace std;

using Vec = array<int, 4>;
using Mask = uint64_t;

int dot(const Vec &a, const Vec &b) {
  int t = 0;
  for (int i = 0; i < 4; i++)
    t += a[i] * b[i];
  return t;
}

int bits(const Vec &t) {
  int k = 0;
  for (int j = 0; j < 4; j++)
    k |= (t[j] & 1) << j;
  return k;
}

int first(const Vec &v) {
  for (int x : v)
    if (x & 1)
      return x;
  return 0;
}

vector<Vec> read(int k) {
  int n;
  cin >> n;
  vector<Vec> A(n);
  for (Vec &v : A)
    for (int j = 0; j < k; j++)
      cin >> v[j];
  return A;
}

// A two-column mask in each of two disjoint pieces supplies an odd
// 2-by-2 minor with entries of size at most one. Hence every integer
// coefficient has magnitude at most two. The wrapper checks the minor.
vector<Vec> columns(const vector<Vec> &A, int n, bool mod) {
  vector<Vec> L;
  for (int r = 0; r < (n == 4 ? 625 : 25); r++) {
    int y = r;
    Vec v{};
    bool ok = true;
    for (int j = 0; j < n; j++, y /= 5) {
      v[j] = y % 5 - 2;
      if (mod && v[j] == -2)
        ok = false;
    }
    if (!ok || first(v) != 1)
      continue;
    for (auto w : A) {
      int t = dot(v, w);
      if (mod ? ((t & 3) == 2) : (abs(t) > 1)) {
        ok = false;
        break;
      }
    }
    if (ok)
      L.push_back(v);
  }
  assert(!L.empty() && L.size() <= 40);
  return L;
}

struct Scan {
  int n;
  vector<Vec> A, B;
  vector<Mask> zeros, units;
  vector<int> binary;
  unordered_set<unsigned> vertices;
  set<int> all, linked;
  array<int, 4> old{};
  bool mod;

  void push(int r, int start, Mask z, int key, unsigned code) {
    if (r == n) {
      all.insert(key);
      if (!mod)
        vertices.insert(code);
      return;
    }
    if (!z || r >= 4)
      return;
    for (int i = start; i <= int(A.size()) + r - n; i++) {
      if (!(units[i] & z))
        continue;
      array<Mask, 4> saved{};
      bool ok = true;
      for (int j = 0; j < r; j++) {
        saved[j] = units[old[j]];
        units[old[j]] &= zeros[i];
        if (!units[old[j]])
          ok = false;
      }
      if (ok) {
        old[r] = i;
        auto u = units[i];
        units[i] &= z;
        push(r + 1, i + 1, z & zeros[i], (key << 4) | binary[i],
             (code << 6) | i);
        units[i] = u;
      }
      for (int j = 0; j < r; j++)
        units[old[j]] = saved[j];
    }
  }

  void walk() {
    int m = int(A.size());
    map<Vec, int> lookup;
    for (int i = 0; i < m; i++)
      lookup[A[i]] = i;
    int next[40][40][2];
    for (int i = 0; i < m; i++)
      for (int j = 0; j < m; j++)
        for (int q = 0; q < 2; q++) {
          Vec v = A[i];
          for (int k = 0; k < 4; k++)
            v[k] += (2 * q - 1) * A[j][k];
          if (first(v) < 0)
            for (int &x : v)
              x = -x;
          auto it = lookup.find(v);
          next[i][j][q] = it == lookup.end() ? -1 : it->second;
        }
    unsigned origin = 0;
    for (int i = 0; i < n; i++) {
      Vec e{};
      e[i] = 1;
      origin = (origin << 6) | lookup.at(e);
    }
    assert(vertices.contains(origin));
    vector<unsigned> stack{origin};
    auto todo = vertices;
    todo.erase(origin);
    for (size_t p = 0; p < stack.size(); p++) {
      unsigned k = stack[p];
      array<int, 4> v{};
      for (int j = n - 1; j >= 0; j--, k >>= 6)
        v[j] = k & 63;
      int word = 0;
      for (int j = 0; j < n; j++)
        word = (word << 4) | binary[v[j]];
      linked.insert(word);
      for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
          if (i != j)
            for (int t : next[v[i]][v[j]])
              if (t >= 0) {
                unsigned code = 0;
                bool taken = false;
                for (int l = 0; l < n; l++)
                  if (l != i) {
                    if (!taken && v[l] > t) {
                      code = (code << 6) | t;
                      taken = true;
                    }
                    code = (code << 6) | v[l];
                  }
                if (!taken)
                  code = (code << 6) | t;
                if (todo.erase(code))
                  stack.push_back(code);
              }
    }
    cout << ' ' << vertices.size() << ' ' << stack.size();
  }

  Scan(const vector<Vec> &W, const vector<Vec> &H, int k, bool modular)
      : n(k), A(columns(W, k, modular)), B(columns(H, k, modular)),
        mod(modular) {
    sort(A.begin(), A.end(), [](auto u, auto v) { return bits(u) < bits(v); });
    for (auto v : A) {
      Mask z = 0, u = 0;
      binary.push_back(bits(v));
      for (int j = 0; j < int(B.size()); j++) {
        int t = dot(v, B[j]);
        if (mod ? ((t & 3) == 0) : t == 0)
          z |= Mask(1) << j;
        if (mod ? (t & 1) : abs(t) == 1)
          u |= Mask(1) << j;
      }
      zeros.push_back(z);
      units.push_back(u);
    }
    push(0, 0, ~Mask(0), 0, 0);
    if (!mod)
      walk();
  }
};

int main() {
  int n;
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  while (cin >> n) {
    assert(n == 2 || n == 4);
    auto W = read(n), B = read(n);
    Scan a(W, B, n, false), m(W, B, n, true);
    for (auto p : {&a.all, &a.linked, &m.all}) {
      cout << ' ' << p->size();
      for (auto w : *p)
        cout << ' ' << w;
    }
    cout << '\n';
  }
}
