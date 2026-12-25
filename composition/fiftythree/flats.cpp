// Canonical greedy flags of proper flats over Q.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <gmpxx.h>
#include <iostream>
#include <vector>
using namespace std;

using Bits = uint64_t;
struct Point {
  Bits group;
  array<mpz_class, 8> v;
};
using State = vector<Point>;
long long hist[8][67];
int mult[64];

void accept(Point &p, State &dst, int dim) {
  auto &v = p.v;
  int a = 0;
  while (a < dim && v[a] == 0)
    ++a;
  assert(a < dim);
  mpz_class g = abs(v[a]);
  for (int i = a + 1; i < dim && g != 1; i++)
    mpz_gcd(g.get_mpz_t(), g.get_mpz_t(), v[i].get_mpz_t());
  if (v[a] < 0)
    g = -g;
  if (g != 1)
    for (int i = a; i < dim; i++)
      mpz_divexact(v[i].get_mpz_t(), v[i].get_mpz_t(), g.get_mpz_t());
  for (auto &q : dst)
    if (equal(v.begin(), v.begin() + dim, q.v.begin())) {
      q.group |= p.group;
      return;
    }
  dst.push_back(p);
}

int weight(Bits x) {
  int n = 0;
  for (; x; x &= x - 1)
    n += mult[countr_zero(x)];
  return n;
}

ofstream out;
void visit(const State &g, int last, Bits covered, int rank, int size) {
  hist[rank][size]++;
  int dim = 8 - rank;
  State next;
  Point w;
  if (rank < 6)
    next.reserve(g.size());
  for (auto &p : g) {
    int i = countr_zero(p.group);
    if (i <= last)
      continue;
    Bits members = covered | p.group;
    int n = size + weight(p.group);
    if (rank == 6) {
      hist[7][n]++;
      out.write(reinterpret_cast<const char *>(&members), sizeof(members));
      continue;
    }
    next.clear();
    // Mod out by this direction in the current quotient.
    int a = 0;
    while (p.v[a] == 0)
      ++a;
    for (auto &q : g)
      if (&p != &q) {
        w.group = q.group;
        int k = 0;
        for (int j = 0; j < dim; j++)
          if (j != a) {
            w.v[k] = p.v[a] * q.v[j] - p.v[j] * q.v[a];
            ++k;
          }
        accept(w, next, dim - 1);
      }
    visit(next, i, members, rank + 1, n);
  }
}

int main(int argc, char **argv) {
  int n;
  cin >> n;
  assert(argc == 2 && n <= 64);
  out.open(argv[1], ios::binary);
  State g;
  for (int i = 0; i < n; i++) {
    Point p;
    p.group = Bits(1) << i;
    cin >> mult[i];
    for (auto &x : p.v)
      cin >> x;
    accept(p, g, 8);
  }
  assert(cin);
  visit(g, -1, 0, 0, 0);
  out.close();
  assert(out.good());
  for (auto &a : hist) {
    for (auto b : a)
      cout << b << " ";
    cout << '\n';
  }
}
