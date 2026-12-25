// Independent check. Build partitions as sets of positions, use LCS instead
// of deletion tables, then branch on a maximum-degree vertex to compute alpha.
#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <stdexcept>
using namespace std;

namespace {
constexpr unsigned ALL = (1u << 20) - 1;
array<unsigned, 6> blocks;
array<int, 11> labels;
array<unsigned, 20> graph;
int alpha_count[21], ternary[21];
bool share[2048][2048];

void lcs_table() {
  for (int x = 0; x < 2048; x++)
    for (int y = 0; y <= x; y++) {
      int d[12][12] = {};
      for (int i = 1; i <= 11; i++)
        for (int j = 1; j <= 11; j++)
          d[i][j] = (((x >> (i - 1)) ^ (y >> (j - 1))) & 1)
                        ? max(d[i - 1][j], d[i][j - 1])
                        : d[i - 1][j - 1] + 1;
      share[x][y] = share[y][x] = d[11][11] >= 9;
    }
}

int alpha(unsigned available) {
  int degree = 0;
  unsigned branch = 0;
  for (unsigned s = available; s; s &= s - 1) {
    const int v = countr_zero(s);
    int d = popcount(available & graph[v]);
    if (d > degree) {
      degree = d;
      branch = v;
    }
  }
  if (!degree)
    return popcount(available);
  available ^= 1u << branch;
  int with = 1 + alpha(available & ~graph[branch]);
  if (degree == 1)
    return with; // disjoint edges and isolates
  return max(with, alpha(available));
}

bool three(unsigned left, array<unsigned, 3> colour) {
  if (!left)
    return true;
  int best = -1, next = -1;
  for (unsigned s = left; s; s &= s - 1) {
    int i = countr_zero(s), d = 0;
    for (auto line : colour)
      d += bool(line & graph[i]);
    if (d == 3)
      return false;
    int score = 32 * d + popcount(left & graph[i]);
    if (score > best) {
      best = score;
      next = i;
    }
  }
  for (int j = 0; j < 3; j++)
    if (!(graph[next] & colour[j])) {
      auto c = colour;
      c[j] |= 1u << next;
      if (three(left ^ (1u << next), c))
        return true;
    }
  return false;
}

bool independent(unsigned s) {
  while (s) {
    auto adj = graph[countr_zero(s)];
    s &= s - 1;
    if (s & adj)
      return false;
  }
  return true;
}

void check() {
  unsigned words[20];
  int rank = 0;
  // Lexicographic subsets, not the numerical order of masks.
  for (int a = 0; a < 6; a++)
    for (int b = a + 1; b < 6; b++)
      for (int c = b + 1; c < 6; c++)
        words[rank++] = blocks[a] | blocks[b] | blocks[c];
  for (int i = 0; i < 20; i++) {
    graph[i] = 0;
    for (int j = 0; j < 20; j++)
      if (i != j && share[words[i]][words[j]])
        graph[i] |= 1u << j;
  }
  bool has_triangle = false, can_three = false;
  for (int i = 0; i < 20 && !has_triangle; i++)
    for (int j = 0; j < i; j++)
      if ((graph[i] >> j & 1) && (graph[i] & graph[j])) {
        has_triangle = true;
        unsigned k = countr_zero(graph[i] & graph[j]);
        can_three = three(ALL ^ (1u << i) ^ (1u << j) ^ (1u << k),
                          {1u << i, 1u << j, 1u << k});
        break;
      }
  if (!has_triangle)
    throw logic_error("no triangle");
  int a = alpha(ALL);
  alpha_count[a]++;
  if (can_three)
    ternary[a]++;
  // In this small exceptional family, check both possible long colours by
  // literal subset enumeration. This verifies completeness of the 56 winners.
  if (a == 10 && can_three) {
    std::cout << "candidate ";
    for (int i : labels)
      std::cout << i;
    std::cout << '\n';
    for (unsigned s = 0; s <= ALL; s++)
      if (popcount(s) == 10 && independent(s)) {
        unsigned other = ALL ^ s;
        for (unsigned t = other; t; t = (t - 1) & other)
          if (independent(t) && independent(other ^ t)) {
            for (int i : labels)
              cout << i;
            cout << '\n';
            break;
          }
      }
  }
}

void partition(unsigned remaining, int k) {
  if (!remaining) {
    check();
    return;
  }
  if (k == 6)
    return;
  unsigned rest = remaining & (remaining - 1);
  // Start the next block at the first unassigned position.
  for (unsigned skip = rest;; skip = (skip - 1) & rest) {
    blocks[k] = remaining ^ skip;
    for (unsigned s = blocks[k]; s; s &= s - 1)
      labels[countr_zero(s)] = k;
    partition(skip, k + 1);
    if (!skip)
      break;
  }
  blocks[k] = 0;
}
} // namespace

int main() {
  lcs_table();
  partition(2047, 0);
  for (int a = 0; a <= 20; a++)
    if (alpha_count[a])
      cout << a << ' ' << alpha_count[a] << ' ' << ternary[a] << '\n';
}
