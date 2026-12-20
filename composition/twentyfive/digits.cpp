// Rank tables on subsets of at most five classes, indexed by colex order.
// The last layer tests every extension with all five-subsets certified.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U = uint64_t;
struct Mask {
  U a = 0, b = 0, c = 0;
  void add(int j) {
    if (j < 64)
      a |= U(1) << j;
    else if (j < 128)
      b |= U(1) << (j - 64);
    else
      c |= U(1) << (j - 128);
  }
  Mask &operator&=(Mask m) {
    a &= m.a;
    b &= m.b;
    c &= m.c;
    return *this;
  }
  bool has(int i) const {
    return i < 64    ? (a >> i) & 1
           : i < 128 ? (b >> (i - 64)) & 1
                     : (c >> (i - 128)) & 1;
  }
  explicit operator bool() const { return a || b || c; }
  int pop() {
    if (a) {
      int j = __builtin_ctzll(a);
      a &= a - 1;
      return j;
    }
    if (b) {
      int j = __builtin_ctzll(b);
      b &= b - 1;
      return j + 64;
    }
    int j = __builtin_ctzll(c);
    c &= c - 1;
    return j + 128;
  }
};
using I = uint32_t;
struct Row {
  I x, y, z;
  template <int D> void plus(Row r) {
    I carry = x & r.x;
    if constexpr (D == 3)
      z ^= r.z ^ (y & r.y) ^ (carry & (y ^ r.y));
    y ^= r.y ^ carry;
    x ^= r.x;
  }
};
Row read() {
  Row r;
  cin >> r.x >> r.y >> r.z;
  return r;
}
template <int D> struct Module {
  Row pivot[D][21] = {};
  int rank = 0;
  template <int level = 0> void add(Row v) {
    while (v.x) {
      int j = __builtin_ctz(v.x);
      auto &a = pivot[level][j];
      if (a.x) {
        v.plus<D>(a);
        continue;
      }
      a = v;
      rank++;
      // At the next level the double of the new pivot becomes available.
      if constexpr (level + 1 < D)
        add<level + 1>(v);
      return;
    }
    if constexpr (level + 1 < D)
      add<level + 1>({v.y, v.z, 0});
  }
  bool has(I v, int level = D - 1) const {
    while (v) {
      I x = pivot[level][__builtin_ctz(v)].x;
      if (!x)
        return false;
      v ^= x;
    }
    return true;
  }
};
struct Group {
  int n;
  Row v[2];
};
int n, depth, trials, choose_[193][6], ids[6];
I target;
Mask all;
Group groups[192];
vector<Mask> extend_[5];
vector<unsigned char> ranks[5];
U tried[7], good[7], wins, last_checks;
template <int k> inline int pos(int omit = -1) {
  int q = 0, r = 1;
  for (int j = 0; j < k; j++)
    if (j != omit)
      q += choose_[ids[j]][r++];
  return q;
}
template <int D> inline void push(Module<D> &s, int i) {
  for (int j = 0; j < groups[i].n; j++)
    s.add(groups[i].v[j]);
}
template <int D, int k, int depth>
void visit(const Module<D> &s, Mask candidates) {
  while (candidates) {
    int i = candidates.pop();
    ids[k] = i;
    if constexpr (k + 1 < depth) {
      if (!extend_[k][pos<k>()].has(i))
        continue;
      Mask z = candidates;
      for (int omit = 0; omit <= k && z; omit++)
        z &= extend_[k][pos<k + 1>(omit)];
      if (!z)
        continue;
      Module<D> x = s;
      push(x, i);
      visit<D, k + 1, depth>(x, z);
    } else {
      tried[depth]++;
      Module<D> x = s;
      push(x, i);
      if (x.rank == s.rank)
        continue;
      if constexpr (depth < 6) {
        if (x.has(target))
          continue;
        int a = 0;
        for (; a < k; a++)
          if (x.rank == ranks[k][pos<k + 1>(a)])
            break;
        if (a < k)
          continue;
        good[depth]++;
        extend_[k][pos<k>()].add(i);
        if constexpr (depth < 5)
          ranks[depth][pos<depth>()] = x.rank;
      } else if (x.has(target)) {
        good[depth]++;
        if (!x.has(target, D - 2)) {
          wins++;
          if (wins == 1)
            last_checks = tried[6];
          for (int j : ids)
            cout << j << " ";
          cout << "\n";
        }
      }
    }
  }
}
template <int D, int k> void stage(Module<D> s) {
  if constexpr (k < 6)
    extend_[k - 1].assign(choose_[n][k - 1], Mask());
  if constexpr (k < 5)
    ranks[k].assign(choose_[n][k], 0);
  visit<D, 0, k>(s, all);
  if constexpr (k < 6)
    stage<D, k + 1>(s);
}
template <int D> void solve(Row q) {
  Module<D> init;
  init.add(q);
  fill(tried, tried + 7, 0);
  fill(good, good + 7, 0);
  wins = last_checks = 0;
  if (!init.has(target))
    stage<D, 1>(init);
  cout << "case " << wins << " " << last_checks;
  for (int i = 1; i <= 6; i++)
    cout << " " << tried[i] << " " << good[i];
  cout << "\n" << flush;
}
int main() {
  cin >> depth >> n >> trials >> target;
  assert(n <= 145);
  for (int i = 0; i < n; i++) {
    all.add(i);
    cin >> groups[i].n;
    assert(groups[i].n >= 1 && groups[i].n <= 2);
    for (int j = 0; j < groups[i].n; j++)
      groups[i].v[j] = read();
  }
  for (int j = 0; j <= n; j++) {
    choose_[j][0] = 1;
    if (j)
      for (int h = 1; h <= 5; h++)
        choose_[j][h] = choose_[j - 1][h] + choose_[j - 1][h - 1];
  }
  for (int i = 0; i < trials; i++) {
    Row q = read();
    if (depth == 2)
      solve<2>(q);
    else
      solve<3>(q);
  }
}
