// Overlap bounds. A common ancestor can only use edges legal in both graphs.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row = array<int, 14>;
const int N = 32768;
int masks[65536], k, z, p, q;
struct Base {
  Row v;
  int m;
  int near[2][2][4]; // extra, rule, corner
  vector<array<int, 3>> edges;
};
vector<Base> bases;
void hit(Base &a, const Row &b, int m, int d, int extra) {
  int mask = 0;
  for (int j = 0; j <= k; j++)
    if (binary_search(b.begin(), b.begin() + k + 1 + extra, a.v[j]))
      mask |= 1 << j;
  int diff = k + 1 + extra - __builtin_popcount(mask);
  if (diff > d)
    return;
  for (int i = 0; i < 4; i++)
    if (a.m >> i & 1) {
      for (int j = 0; j < 4; j++)
        if (m >> j & 1) {
          int cut = (1 << i) | (1 << j);
          int w = 1, old;
          do {
            old = w;
            for (auto [u, v, c] : a.edges)
              if ((c & cut) == cut && ((u | v) & w))
                w |= (u | v) & mask;
          } while (w != old);
          auto &r = a.near[extra];
          r[0][j] = min(r[0][j], diff);
          r[1][j] = min(r[1][j], k + 1 + extra - __builtin_popcount(w));
        }
    }
}
using H = uint64_t;
struct Link {
  H h;
  int a, next;
};
constexpr int S = 1 << 20;
int table[S];
vector<Link> links;
H salts[N];
void visit(Row v, int m, int base) {
  // Store all but two non-terminal vertices of each minimum.
  H h = 0, keys[11];
  int n = 0;
  for (int i = 1; i <= k + (base < 0); i++) {
    int x = v[i];
    if (x != p && x != q && x != z) {
      keys[n++] = salts[x];
      h ^= salts[x];
    }
  }
  for (int i = 0; i < n; i++)
    for (int j = 0; j < i; j++) {
      H t = h ^ keys[i] ^ keys[j];
      if (base >= 0) {
        int &a = table[t & (S - 1)];
        links.push_back({t, base, a});
        a = links.size();
      } else
        for (int r = 0; r < j; r++) {
          H l = t ^ keys[r];
          for (int s = table[l & (S - 1)]; s; s = links[s - 1].next) {
            auto &b = links[s - 1];
            if (l == b.h)
              hit(bases[b.a], v, m, 3, 1);
          }
        }
    }
}
int main(int argc, char **argv) {
  ios::sync_with_stdio(false);
  int t[16];
  cin >> p >> q;
  for (auto &u : t)
    cin >> u;
  for (int i = 0; i < 4; i++) {
    int n, m;
    cin >> n;
    while (n--) {
      cin >> m;
      masks[m] |= 1 << i;
    }
  }
  H u = 541;
  for (auto &s : salts) {
    u ^= u << 13;
    u ^= u >> 7;
    u ^= u << 17;
    s = u;
  }
  for (int face = 0; face < 16; face++) {
    z = t[face];
    k = face < 12 && (face % 6 != 3 && face % 6 != 5) ? 11 : 12;
    fill(table, table + S, 0);
    links.clear();
    bases.clear();
    int n, m;
    cin >> n;
    for (int i = 0; i < n; i++) {
      Base a{};
      cin >> a.m;
      for (int j = 0; j <= k; j++)
        cin >> a.v[j];
      for (int j = 0; j <= k; j++)
        for (int r = 0; r < j; r++) {
          int x = a.v[j] ^ a.v[r], c = masks[x] | masks[65535 ^ x];
          if (c)
            a.edges.push_back({1 << r, 1 << j, c});
        }
      for (int e = 0; e < 2; e++)
        for (auto &r : a.near[e])
          for (int &x : r)
            x = e ? 4 : 6;
      bases.push_back(a);
      visit(a.v, a.m, i);
    }
    for (auto &a : bases)
      for (auto &b : bases) {
        int diff = 0, i = 0;
        for (int j = 0; j <= k; j++) {
          while (i <= k && a.v[i] < b.v[j])
            i++;
          if (i > k || a.v[i] != b.v[j])
            if (++diff > 5)
              break;
        }
        if (diff <= 5)
          hit(a, b.v, b.m, 5, 0);
      }
    long long cnt[16] = {};
    if (argc > 1) {
      ifstream file(string(argv[1]) + to_string(face), ios::binary);
      unsigned short v[15];
      while (file.read((char *)v, 2 * (k + 3))) {
        Row row{};
        copy(v + 1, v + k + 3, row.begin());
        cnt[*v]++;
        visit(row, *v, -1);
      }
    }
    cout << face << " " << bases.size();
    for (int i = 1; i < 16; i++)
      cout << " " << cnt[i];
    cout << "\n";
    for (auto &a : bases) {
      cout << a.m;
      for (auto &b : a.near)
        for (auto &c : b)
          for (auto x : c)
            cout << " " << x;
      cout << "\n";
    }
    cout.flush();
  }
}
