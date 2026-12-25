// Compare the inverse on Dyck addresses with exact descent sets.
// Build with g++ -O3 -std=c++20. Each column has one nonzero Dyck input.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <utility>
#include <vector>

namespace {
using Value = std::int64_t;
using Entry = std::pair<int, int>;

int descents(int u, int p) {
  int result = 0;
  for (int i = 1; i <= p; ++i)
    if (std::popcount(unsigned(u % (1 << (2 * i - 1)))) < i)
      result |= 1 << (i - 1);
  return result;
}

std::vector<Value> descent_counts(int p) {
  std::vector<Value> counts(1 << p);
  std::vector<int> permutation(p + 1);
  std::iota(permutation.begin(), permutation.end(), 0);
  do {
    int pattern = 0;
    for (int i = 0; i < p; i++)
      if (permutation[i] > permutation[i + 1])
        pattern |= 1 << i;
    ++counts[pattern];
  } while (std::next_permutation(permutation.begin(), permutation.end()));
  return counts;
}

std::vector<Entry> column(int u, int p) {
  std::vector<int> stack;
  std::vector<Entry> chords, terms;
  for (int k = 0; k < 2 * p; ++k) {
    if (u >> k & 1)
      stack.push_back(k);
    else {
      assert(!stack.empty());
      chords.emplace_back(stack.back(), k);
      stack.pop_back();
    }
  }
  assert(stack.empty() && static_cast<int>(chords.size()) == p);
  for (int z = 0; z < (1 << p); ++z) {
    int a = 0;
    for (int k = 0; k < p; ++k)
      a |= 1 << (z >> k & 1 ? chords[k].second : chords[k].first);
    terms.emplace_back(a, std::popcount(unsigned(z)) % 2 ? -1 : 1);
    assert(a >= u && (z == 0) == (a == u));
  }
  return terms;
}

void run(int p) {
  const int limit = 1 << (2 * p);
  std::vector<int> basis, addresses;
  for (int u = 0; u < limit; u++)
    if (std::popcount(unsigned(u)) == p) {
      addresses.push_back(u);
      if (!descents(u, p))
        basis.push_back(u);
    }
  const int d = static_cast<int>(basis.size());
  std::vector<std::vector<Entry>> terms;
  for (int u : basis)
    terms.push_back(column(u, p));

  // Numeric order is triangular since replacing a smaller endpoint by
  // a larger one strictly increases a mask. Solve one right hand side
  // at a time and accumulate row sums, absolute norms and entry maxima.
  std::vector<Value> sum(limit), absolute(limit), f(limit);
  Value largest = 0;
  for (int j = 0; j < d; ++j) {
    for (int x : addresses)
      f[x] = 0;
    for (int i = j; i < d; ++i) {
      const auto v = (j == i) - f[basis[i]];
      if (!v)
        continue;
      // At most 4,862 such updates at a coordinate. This also guarantees
      // room for the absolute row sums below.
      assert(v > -(Value{1} << 34) && v < (Value{1} << 34));
      for (auto [a, s] : terms[i])
        f[a] += s * v;
    }
    for (int i = 0; i < d; ++i)
      assert(f[basis[i]] == (i == j));
    for (int x : addresses) {
      sum[x] += f[x];
      absolute[x] += std::abs(f[x]);
      largest = std::max(largest, std::abs(f[x]));
    }
  }
  auto counts = descent_counts(p);
  for (int u : addresses) {
    int k = descents(u, p);
    assert(sum[u] == (std::popcount(unsigned(k)) % 2 ? -1 : 1) * counts[k]);
    assert(absolute[u] == counts[k]);
  }
  std::cout << p << " " << addresses.size() << " " << d << " " << largest << " "
            << *std::max_element(absolute.begin(), absolute.end()) << "\n";
}
} // namespace

int main() {
  for (int p = 1; p <= 9; ++p)
    run(p);
}
