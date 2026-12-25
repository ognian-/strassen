// Enumerate five-reading supplements and test integral service price.
// Addresses are distinct modulo complements. Branch on the first lost
// reading without an odd coefficient and partition by its first supplier.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>

using namespace std;

namespace {
constexpr int N = 1716, D = 429;
struct Set {
  array<uint64_t, 27> bits{};
  void add(int k) { bits[k / 64] |= 1ull << (k % 64); }
  void erase(int k) { bits[k / 64] &= ~(1ull << (k % 64)); }
  int first() const {
    for (int i = 0; i < 27; i++)
      if (bits[i])
        return 64 * i + countr_zero(bits[i]);
    return -1;
  }
};
using Tasks = array<uint64_t, 7>;
int table[N][D];
Set service[D];
Tasks odd[N];
bool unit = false;
array<int, 5> plan;
map<int, long long> totals;
long long any, visits[7];
int best = D + 1;
array<int, 5> answer;
void price() {
  any++;
  int fee = 0;
  for (int j = 0; j < D; j++) {
    int g = 0;
    bool single = false;
    for (int i : plan) {
      int a = table[i][j];
      if (a == 1) {
        single = true;
        g = 1;
        break;
      }
      g = gcd(g, a);
    }
    if (g != 1)
      return;
    fee += !single;
  }
  cout << "service " << fee;
  for (int x : plan)
    cout << " " << x;
  cout << "\n";
  totals[fee]++;
  if (fee < best) {
    best = fee;
    answer = plan;
  }
}
void solve(int t, const Tasks &gaps, Set allowed) {
  visits[t]++;
  int x = 0;
  while (x < 7 && !gaps[x])
    x++;
  // An early return would already contradict the strict lower bound.
  assert(x < 7);
  int j = x * 64 + countr_zero(gaps[x]);
  if (t == 1) {
    for (int q = 0; q < 27; q++) {
      uint64_t a = allowed.bits[q] & service[j].bits[q];
      if (!a)
        continue;
      for (int i = x; i < 7 && a; i++)
        for (auto z = gaps[i]; z && a; z &= z - 1)
          a &= service[i * 64 + countr_zero(z)].bits[q];
      for (; a; a &= a - 1) {
        assert(!unit);
        plan[0] = q * 64 + countr_zero(a);
        price();
      }
    }
    return;
  }
  for (int q = 0; q < 27; q++) {
    for (auto b = allowed.bits[q] & service[j].bits[q]; b; b &= b - 1) {
      int k = q * 64 + countr_zero(b);
      allowed.erase(k);
      if (!unit)
        plan.at(t - 1) = k;
      Tasks left;
      for (int r = 0; r < 7; r++)
        left[r] = gaps[r] & ~odd[k][r];
      solve(t - 1, left, allowed);
    }
  }
}
} // namespace
int main(int argc, char **) {
  unit = argc > 1;
  Set allowed;
  Tasks missing{};
  for (int j = 0; j < D; j++)
    missing[j / 64] |= 1ull << (j % 64);
  for (int i = 0; i < N; i++) {
    allowed.add(i);
    for (int j = 0; j < D; j++) {
      int a;
      cin >> a;
      table[i][j] = abs(a);
      if (unit ? abs(a) == 1 : a % 2) {
        service[j].add(i);
        odd[i][j / 64] |= 1ull << (j % 64);
      }
    }
  }
  assert(cin);
  if (unit) {
    solve(6, missing, allowed);
    for (int k = 1; k <= 6; k++)
      cout << visits[k] << " ";
    cout << "\n";
    return 0;
  }
  solve(5, missing, allowed);
  cout << any;
  for (int i = 1; i <= 5; i++)
    cout << " " << visits[i];
  cout << "\n";
  for (int i : answer)
    cout << i << " ";
  cout << "\n";
  for (auto [k, t] : totals)
    cout << k << " " << t << "\n";
}
