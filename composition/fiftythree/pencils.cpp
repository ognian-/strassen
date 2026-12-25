// Joint consistency of subsets of the fifteen row combinations.
// Column m of each of the 4 row maps is the corresponding nibble
// of the m-th basis matrix.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>

using namespace std;
constexpr int N = 1 << 15;
struct Basis {
  unsigned v[16]{};
  bool insert(unsigned r) {
    while (r >= 2) {
      unsigned j = 30 - countl_zero(r);
      if (!v[j]) {
        v[j] = r;
        return true;
      }
      r ^= v[j];
    }
    return !r;
  }
};
struct Query {
  Basis p[15]{};
  void build(array<int, 4> X) {
    for (int w = 1; w <= 15; w++) {
      int y[4]{};
      for (int j = 0; j < 4; j++)
        for (int k = 0; k < 4; k++)
          if (w >> k & 1)
            y[j] ^= X[j] >> (4 * k) & 15;
      for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
          unsigned eq = y[j] >> i & 1;
          for (int b = 0; b < 4; b++)
            if (y[b] >> i & 1)
              eq |= y[j] << (1 + 4 * b);
          bool ok = p[w - 1].insert(eq);
          assert(ok);
        }
    }
  }
  bool extend(Basis &b, int z) {
    for (auto v : p[z].v)
      if (v && !b.insert(v))
        return false;
    return true;
  }
};
int valid[N], witness[N];
int countByMin[16], example[16], minWitness[16];
unsigned long long visits[16];

void survey(Query &q, const Basis &b, int mask, int next, int level, int row,
            int &best, int &arg) {
  valid[mask]++;
  if (row < witness[mask] || !witness[mask])
    witness[mask] = row;
  for (int z = next; z < 15; z++) {
    visits[level + 1]++;
    Basis c = b;
    int nextmask = mask | (1 << z);
    if (!q.extend(c, z)) {
      if (level + 1 < best) {
        best = level + 1;
        arg = nextmask;
      }
    } else
      survey(q, c, nextmask, z + 1, level + 1, row, best, arg);
  }
}
int main() {
  array<int, 4> X;
  int n = 0;
  while (cin >> X[0] >> X[1] >> X[2] >> X[3]) {
    ++n;
    Query q;
    q.build(X);
    int best = 16, arg = -1;
    survey(q, Basis{}, 0, 0, 0, n, best, arg);
    assert(best >= 2 && best <= 10);
    if (!countByMin[best]) {
      example[best] = n;
      minWitness[best] = arg;
    }
    ++countByMin[best];
  }
  for (int i = 0; i < 16; i++)
    cout << i << " " << countByMin[i] << " " << example[i] << " "
         << minWitness[i] << " " << visits[i] << "\n";
  for (unsigned i = 0; i < N; i++)
    cout << i << " " << valid[i] << " " << witness[i] << "\n";
}
