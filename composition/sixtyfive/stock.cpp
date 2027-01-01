// Sweep the last two settings after starts deliberately outside the LXIV
// shortlist.
#include "repair.hpp"
#include <random>
#include <tuple>

int main() {
  for (int i = 0; i < N; i++)
    for (int k = 0; k < M; k++) {
      int a = getchar();
      if (a == 0)
        no[i][k / 64] |= 1ull << (k % 64);
      else if (a == 1)
        hits[k][i / 64] |= 1ull << (i % 64);
      else
        return 1;
    }
  mt19937 gen(761065);
  set<array<int, 3>> triples;
  set<array<int, 4>> fours;
  auto permitted = [](int a, int b, int c) {
    return left_over(combine(no[a], b), c) > 214;
  };
  auto greedy = [&](int a, int b, int c, int d, Mask left) {
    vector<int> L{a, b, c};
    if (d >= 0)
      L.push_back(d);
    for (int k = L.size(); k < 6; ++k) {
      pair<int, int> pick = {M, -1};
      for (int i = 0; i < N; i++)
        pick = min(pick, make_pair(left_over(left, i), i));
      L.push_back(pick.second);
      left = combine(left, pick.second);
      printf("path %d %d", k + 1, pick.first);
      for (int j : L)
        printf(" %d", j);
      puts("");
      if (!pick.first)
        break;
    }
  };
  // Each position of the alphabet can start a search. The second is selected
  // from the six best continuations or sampled without regard to price.
  for (int i = 0; i < N; ++i) {
    vector<pair<int, int>> pairs;
    for (int j = 0; j < N; j++)
      pairs.emplace_back(left_over(no[i], j), j);
    sort(pairs.begin(), pairs.end());
    for (int j : {pairs[gen() % 6].second, int(gen() % N)}) {
      if (i == j)
        continue;
      auto m = combine(no[i], j);
      vector<pair<int, int>> next;
      for (int k = 0; k < N; k++) {
        int f = left_over(m, k);
        if (k != i && k != j && f > 214)
          next.emplace_back(f, k);
      }
      sort(next.begin(), next.end());
      int k = next[gen() % 4].second;
      array<int, 3> t = {i, j, k};
      sort(t.begin(), t.end());
      if (!triples.insert(t).second)
        continue;
      auto r = combine(m, k);
      test(r, t.data(), 3);
      greedy(i, j, k, -1, r);
      int l = -1, least = M;
      for (int a = 0; a < N; a++) {
        int score = left_over(r, a);
        if (score >= least || !permitted(i, j, a) || !permitted(i, k, a) ||
            !permitted(j, k, a))
          continue;
        if (a != i && a != j && a != k) {
          least = score;
          l = a;
        }
      }
      if (l < 0)
        continue;
      array<int, 4> f = {i, j, k, l};
      sort(f.begin(), f.end());
      if (!fours.insert(f).second)
        continue;
      test(combine(r, l), f.data(), 4);
      greedy(i, j, k, l, combine(r, l));
    }
  }
  printf("counts %zu %zu %d %d\n", triples.size(), fours.size(), best[0],
         best[1]);
}
