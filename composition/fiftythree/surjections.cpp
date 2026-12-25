// Lowest adjacent-swap cost and exact multiplicity for every prescribed
// nonempty support with at most nine priority labels, in aggregate.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

using namespace std;
using Z = uint64_t;
constexpr int N = 9, T = 24, B = 1 << N;
using Key = array<int, N>;
using Small = array<uint8_t, N>;
Key fee[T];
vector<int> shifts[T];
int binom[34][10];
constexpr int unit = 1 << 20;
vector<int> indexTable;
int dp[N + 1][B];
vector<int> selectMask[N + 1];

void build(int k, int a, int index) {
  if (k == N) {
    indexTable[index] = dp[N][B - 1];
    return;
  }
  // Insert a new labelled column after k previous labelled columns.
  for (int i = a; i < T; i++) {
    for (int m : selectMask[k + 1]) {
      int best = 120, num = 0;
      for (unsigned v = m; v; v &= v - 1) {
        int j = countr_zero(v);
        int val = dp[k][m ^ (1 << j)];
        int cost = val / unit + fee[i][j];
        if (cost <= best) {
          num = (cost == best ? num : 0) + val % unit;
          best = cost;
        }
      }
      assert(best <= 90 && num > 0 && num <= 362880);
      dp[k + 1][m] = best * unit + num;
    }
    build(k + 1, i, index + binom[i + k][k + 1]);
  }
}

struct Expansion {
  Key place;
  int divide;
};
vector<Expansion> extra[N + 1];
void expand(int k, int j, int r, Expansion p) {
  if (j == k) {
    if (r == N)
      extra[k].push_back(p);
    return;
  }
  for (int z = 1; z <= N - r - (k - j - 1); z++) {
    p.place[r + z - 1] = j;
    p.divide *= z;
    expand(k, j + 1, r + z, p);
  }
}

struct Choice {
  Small base;
  int twice, ways, total;
};
vector<Choice> choices[T][N + 1];
void pick(int i) {
  // Choose zero, one or both marks for each raw order in this class.
  // For a single mark the two possible colors have identical prices.
  auto &L = shifts[i];
  sort(L.begin(), L.end());
  assert(1 <= L.size() && L.size() <= 4);
  int cap = 1;
  for (unsigned j = 0; j < L.size(); j++)
    cap *= 3;
  map<pair<Small, int>, int> counts[N + 1];
  for (int mask = 0; mask < cap; mask++) {
    int q = mask, k = 0, d = 0;
    Small b{};
    for (auto r : L) {
      int c = q % 3;
      q /= 3;
      d += c == 2;
      for (int s = 0; s < c; s++)
        b[k++] = r;
    }
    if (k)
      counts[k][{b, d}]++;
  }
  for (int k = 1; k <= N; k++) {
    for (auto &e : counts[k]) {
      auto b = e.first.first;
      int u = accumulate(b.begin(), b.end(), 0);
      choices[i][k].push_back({b, e.first.second, e.second, u});
    }
  }
}

struct Stat {
  Z supports = 0, assignments = 0, unique = 0;
  int most = 0;
  void add(int ways, int num) {
    supports += ways;
    assignments += Z(ways) * num;
    unique += ways * (num == 1);
    most = max(most, num);
  }
};
Stat result[10][5][91];
struct Record {
  int num = 0, cost = 0;
  Key types{};
  Small base{};
};
Record witness[10][5];
struct Trial {
  int cost, num;
  Small more;
};

template <int K> struct Cases {
  vector<Choice> *sources[N];
  int length[N];
  int offsets[N];
  Trial trial[70];
  int size = 0;
  int m = 0;
  Small base{};
  Key types{};
  void registerType() {
    size = 0;
    for (auto &e : extra[K]) {
      int index = 0;
      int last = -1, spare = 0;
      Trial &t = trial[size++];
      for (int i = 0; i < N; i++) {
        int z = e.place[i];
        index += binom[types[z] + i][i + 1];
        if (z == last)
          t.more[spare++] = z;
        last = z;
      }
      int v = indexTable[index];
      t.cost = v / unit;
      int h = v % unit;
      assert(h > 0 && h % e.divide == 0 && spare == N - K);
      t.num = h / e.divide;
    }
  }
  void leaf(int sum, int twice, int ways) {
    int best = 120, num = 0;
    if constexpr (K == N) {
      best = trial[0].cost;
      num = trial[0].num;
    } else {
      for (int i = 0; i < size; i++) {
        auto &t = trial[i];
        int cost = t.cost;
        for (int j = 0; j < N - K; j++)
          cost += base[t.more[j]];
        if (cost <= best) {
          num = (cost == best ? num : 0) + t.num;
          best = cost;
        }
      }
    }
    assert(best + sum <= 90 && num > 0);
    result[K][twice][best + sum].add(ways, num);
    auto &w = witness[K][twice];
    if (num > w.num)
      w = {num, best + sum, types, base};
  }
  void select(int t, int sum, int twice, int ways) {
    // Classes with few choices first. Only the shifts and the number
    // of doubled orders enter the remaining comparison.
    const auto &row = *sources[t];
    int a = offsets[t], n = length[t];
    for (const Choice &c : row) {
      for (int k = 0; k < n; k++)
        base[a + k] = c.base[k];
      if (t == 0)
        leaf(sum + c.total, twice + c.twice, ways * c.ways);
      else
        select(t - 1, sum + c.total, twice + c.twice, ways * c.ways);
    }
  }
  void run(int k = 0, int start = 0) {
    if (k == K) {
      registerType();
      select(m - 1, 0, 0, 1);
      return;
    }
    for (int j = start; j < T; j++) {
      for (int a = 1; a <= K - k && !choices[j][a].empty(); a++) {
        types[k + a - 1] = j;
        sources[m] = &choices[j][a];
        length[m] = a;
        offsets[m] = k;
        ++m;
        run(k + a, j + 1);
        --m;
      }
    }
  }
};
template <int K> void age(int bound) {
  if (K <= bound) {
    Cases<K> c;
    c.run();
    for (int d = 0; d <= K / 2; d++)
      for (int k = 0; k <= 90; k++) {
        auto &v = result[K][d][k];
        if (v.supports)
          cout << K << ' ' << d << ' ' << k << ' ' << v.supports << ' '
               << v.assignments << ' ' << v.unique << ' ' << v.most << '\n';
      }
    for (int d = 0; d <= K / 2; d++) {
      auto &w = witness[K][d];
      cout << "0 " << K << ' ' << d << ' ' << w.cost << ' ' << w.num;
      for (int i = 0; i < K; i++)
        cout << ' ' << w.types[i] << ' ' << int(w.base[i]);
      cout << '\n';
    }
    cout << flush;
  }
  if constexpr (K < N)
    age<K + 1>(bound);
}
int main(int argc, char **argv) {
  for (int i = 0; i <= T + N; i++) {
    binom[i][0] = 1;
    for (int k = 1; k <= min(i, N); k++)
      binom[i][k] = binom[i - 1][k - 1] + binom[i - 1][k];
  }
  for (int m = 0; m < B; m++)
    selectMask[popcount(unsigned(m))].push_back(m);
  for (int i = 0; i < T; i++) {
    for (int &u : fee[i]) {
      cin >> u;
      assert(0 <= u && u <= 10);
    }
    int h;
    cin >> h;
    for (int j = 0; j < h; j++) {
      int d;
      cin >> d;
      assert(0 <= d && d <= 10);
      shifts[i].push_back(d);
    }
    pick(i);
  }
  assert(!cin.fail());
  indexTable.assign(binom[T + N - 1][N], 0);
  dp[0][0] = 1;
  build(0, 0, 0);
  for (int k = 1; k <= N; k++) {
    expand(k, 0, 0, {{}, 1});
    assert(int(extra[k].size()) == binom[N - 1][k - 1]);
  }
  age<1>(argc > 1 ? atoi(argv[1]) : N);
}
