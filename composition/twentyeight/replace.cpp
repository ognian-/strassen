#include "../twentythree/forced.h"
// No plane index, side filtering, cache or early candidate ordering.
// Redo a reported failure from its labelled projections.
bool rejects(const Space &s, int budget) {
  int r = s.rank();
  assert(r >= 7 && r <= 9 && r < budget && r >= budget - 3);
  Cut c;
  Basis b;
  Work w;
  c.cache.resize(1 << r);
  for (int j = 0; j < r; j++) {
    b.add(1u << j);
    c.companion[j] = s.piv[j];
  }
  if (r + 3 == budget) {
    Probe p(c, b);
    return reason(p);
  }
  return test(c, b, w, budget);
}

using namespace std;
using K = array<unsigned long long, 2>;
int main() {
  Term a[23];
  for (auto &t : a)
    for (auto &u : t)
      cin >> u;
  U m, u, v[128];
  int side;
  while (cin >> m >> side >> u) {
    Tensor z;
    for (int i = 0; i < 23; i++)
      if (m >> i & 1)
        z.push_back(a[i]);
    z = project(z, side, u);
    v[0] = 0;
    for (int i = 1; i < 128; i++)
      if (i & (i - 1))
        v[i] = v[i & (i - 1)] ^ v[i & -i];
      else
        cin >> v[i];
    map<K, int> memo;
    int count[5] = {}, bad[5] = {}, tested[5] = {};
    auto test = [&](array<int, 4> row, int n) {
      int l[16] = {};
      K key{};
      for (int i = 0; i < n; ++i)
        for (int j = 0; j < (1 << i); j++) {
          int x = l[j + (1 << i)] = l[j] ^ row[i];
          assert(x);
          key[x / 64] |= 1ull << (x % 64);
        }
      auto [it, novel] = memo.emplace(key, 0);
      if (!novel)
        return it->second;
      ++tested[n];
      Tensor w = z;
      U y[4];
      for (int i = 0; i < n; i++)
        y[i] = v[row[i]];
      for (int i = 0; i < n; i++) {
        w = project(w, side, y[i]);
        for (int j = i + 1; j < n; j++)
          if (y[j] & (y[i] & -y[i]))
            y[j] ^= y[i];
      }
      int r = 0;
      if (n == 1) {
        InnerSpan probe;
        if (probe.fails(w))
          r = 1 + probe.side;
      } else if (n == 2) {
        Lower probe;
        if (probe.fails(w, 1))
          r = 1 + probe.leg;
      } else if (cover(w) > 13 - n)
        for (int k = 0; k < 3; k++) {
          Space s(w, k);
          if (s.rank() >= 7 && s.rank() + 3 >= 13 - n && rejects(s, 13 - n)) {
            r = k + 1;
            break;
          }
        }
      if (r)
        ++bad[n];
      return it->second = r;
    };
    vector<int> out;
    for (int a = 1; a < 128; a *= 2)
      for (int b = a * 2; b < 128; b *= 2) {
        int rem = a + b;
        vector<int> keep;
        for (int i = 1; i < 128; i *= 2)
          if (!(i & rem))
            keep.push_back(i);
        array<vector<array<int, 4>>, 5> constraints;
        for (int m = 1; m < 128; m++) {
          int n = __builtin_popcount(m);
          if (n > 4)
            continue;
          array<int, 4> c{};
          int p = 0;
          for (int i = 0; i < 5; i++)
            if (m >> i & 1)
              c[p++] = keep[i];
          if (m & 32)
            c[p++] = -1;
          if (m & 64)
            c[p++] = -2;
          constraints[n].push_back(c);
        }
        for (int x = 1; x < 128; x++)
          if ((x & (x - 1)) && (x & rem))
            for (int y = 1; y < x; y++)
              if ((y & (y - 1)) && (y & rem) && ((x ^ y) & rem)) {
                count[0]++;
                bool ok = true;
                for (int n = 1; n <= 4; n++) {
                  for (auto r : constraints[n]) {
                    for (int &j : r)
                      if (j < 0)
                        j = j == -1 ? x : y;
                    if (test(r, n)) {
                      ok = false;
                      break;
                    }
                  }
                  if (!ok)
                    break;
                  count[n]++;
                }
                if (ok)
                  out.insert(out.end(), {rem, x, y});
              }
      }
    cout << m;
    for (auto n : count)
      cout << " " << n;
    for (int i = 1; i <= 4; i++)
      cout << " " << tested[i] << " " << bad[i];
    for (auto n : out)
      cout << " " << n;
    cout << endl;
  }
}
