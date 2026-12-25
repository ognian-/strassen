// Census for reliable, sender-only, globally prefix-free words. The graph
// includes schedules with arbitrary list size and noninjective transmissions.
// Build with g++ -O3 -std=c++20. No dependencies beyond the standard library.
#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
constexpr int n = 11, vertices = 20;
constexpr unsigned all = (1u << vertices) - 1;
using Graph = std::array<unsigned, vertices>;

bool conflict[1 << n][1 << n];
std::array<unsigned, vertices> messages;
std::array<int, n> order;
std::array<unsigned, 6> occupied;
int schedules = 0, independent_tens = 0, schedules_with_ten = 0;

void prepare() {
  int j = 0;
  for (unsigned u = 0; u < 64; ++u)
    if (std::popcount(u) == 3)
      messages.at(j++) = u;

  // A fixed width is implicit, so equal integers retain the same leading
  // zeroes.
  std::array<std::vector<unsigned>, 1 << (n - 2)> sources;
  for (unsigned w = 0; w < 1u << n; ++w)
    for (int a = 0; a < n; ++a)
      for (int b = 0; b < a; ++b) {
        unsigned v = 0;
        for (int i = n - 1; i >= 0; --i)
          if (i != a && i != b)
            v = 2 * v + ((w >> i) & 1);
        sources[v].push_back(w);
      }
  for (const auto &row : sources)
    for (auto u : row)
      for (auto v : row)
        conflict[u][v] = true;
}

bool bipartite(const Graph &g, unsigned remaining) {
  while (remaining) {
    unsigned queue = remaining & -remaining;
    std::array<unsigned, 2> colour = {queue, 0};
    while (queue) {
      auto u = std::countr_zero(queue);
      queue &= queue - 1;
      int c = (colour[1] >> u) & 1;
      unsigned adj = g[u] & remaining;
      if (adj & colour[c])
        return false;
      queue |= adj & ~(colour[0] | colour[1]);
      colour[1 - c] |= adj;
    }
    remaining &= ~(colour[0] | colour[1]);
  }
  return true;
}

// Enumerate every independent ten-set once. Every eleven-set has a prefix
// of size ten with an additional larger compatible index.
void inspect(const Graph &g, unsigned remaining, unsigned picked, int need) {
  if (!need) {
    if (remaining)
      throw std::logic_error("independent eleven");
    ++independent_tens;
    if (bipartite(g, all ^ picked)) {
      for (int i : order)
        std::cout << i;
      std::cout << ' ' << picked << '\n';
    }
    return;
  }
  while (std::popcount(remaining) >= need) {
    int u = std::countr_zero(remaining);
    remaining &= remaining - 1;
    inspect(g, remaining & ~g[u], picked | (1u << u), need - 1);
  }
}

void score() {
  ++schedules;
  std::array<unsigned, vertices> sent{};
  Graph g{};
  bool triangle = false;
  for (int i = 0; i < vertices; ++i) {
    for (unsigned u = messages[i]; u; u &= u - 1)
      sent[i] |= occupied[std::countr_zero(u)];
    for (int j = 0; j < i; ++j)
      if (conflict[sent[i]][sent[j]]) {
        // An earlier common neighbour completes a triangle.
        triangle |= (g[i] & g[j]) != 0;
        g[i] |= 1u << j;
        g[j] |= 1u << i;
      }
  }
  if (!triangle)
    throw std::logic_error("triangle-free schedule");
  int old_count = independent_tens;
  inspect(g, all, 0, 10);
  schedules_with_ten += independent_tens > old_count;
}

// Restricted growth strings, ordered by first occurrence.
void visit(int i, int used) {
  if (i == n)
    return score();
  for (int j = 0; j < std::min(6, used + 1); ++j) {
    order[i] = j;
    unsigned bit = 1u << (n - i - 1);
    occupied[j] |= bit;
    visit(i + 1, std::max(used, j + 1));
    occupied[j] ^= bit;
  }
}
} // namespace

int main() {
  prepare();
  visit(0, 0);
  std::cout << schedules << ' ' << schedules_with_ten << ' ' << independent_tens
            << '\n';
}
