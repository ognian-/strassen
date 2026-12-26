// Independent enumeration of sets with a private clause at every selected
// letter. If a new letter is redundant or wipes out an earlier private test, no
// extension can repair that failure. Recurse only on the surviving letters.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <omp.h>
#include <vector>
using namespace std;
using id = uint16_t;
using wide = unsigned long long;
vector<id> T;
id n, m;
constexpr int MAX = 7;
struct Search {
  vector<id> ready[MAX];
  array<id, 6> word{};
  vector<array<id, 6>> six;
  wide counts[MAX]{}, visits[MAX]{};
  void extend(int d, int u, const id *residual, const id *start,
              const id *end) {
    auto &list = ready[d];
    list.clear();
    ++counts[d];
    if (d == 6)
      six.push_back(word);
    int s = u * m;
    for (auto a = start; a < end; a++) {
      ++visits[d];
      int x = *a;
      int w = T[s + x];
      if (w == u)
        continue;
      int j = 0;
      while (j < d && T[m * residual[j] + x] != w)
        ++j;
      if (j == d)
        list.push_back(x);
    }
    if (d == 6) {
      assert(list.empty());
      return;
    }
    id prev[MAX];
    prev[d] = u;
    for (int i = 0; i < int(list.size()); i++) {
      int x = list[i];
      word[d] = x;
      if (i + 1 == int(list.size()) && d < 5) {
        counts[d + 1]++;
        break;
      }
      for (int j = 0; j < d; j++)
        prev[j] = T[m * residual[j] + x];
      extend(d + 1, T[s + x], prev, list.data() + i + 1,
             list.data() + list.size());
    }
  }
};
int main() {
  assert(fread(&n, 2, 1, stdin) == 1 && fread(&m, 2, 1, stdin) == 1);
  T.resize(m * n);
  assert(fread(T.data(), 2, n * m, stdin) == T.size());
  vector<id> start;
  for (int i = 0; i < m; i++)
    start.push_back(i);
  wide total[MAX]{}, cost[MAX]{};
  vector<array<id, 6>> found;
#pragma omp parallel for schedule(dynamic, 1)                                  \
    reduction(+ : total[ : MAX], cost[ : MAX])
  for (int j = 0; j < m; j++) {
    Search a;
    id z = 0;
    a.word[0] = j;
    a.extend(1, T[j], &z, start.data() + j + 1, start.data() + m);
    for (int k = 1; k < MAX; k++) {
      total[k] += a.counts[k];
      cost[k] += a.visits[k];
    }
#pragma omp critical
    found.insert(found.end(), a.six.begin(), a.six.end());
  }
  assert(total[6] == found.size());
  for (int j = 1; j < MAX; j++)
    printf("%d %llu %llu\n", j, total[j], cost[j]);
  sort(found.begin(), found.end());
  for (auto row : found) {
    for (auto x : row)
      printf("%d ", x);
    puts("");
  }
}
