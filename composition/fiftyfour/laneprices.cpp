// Robust whole reservations with a single loss of a physical lane.
// Bit 0 is the newest job. A set bit assigns a job to a dedicated lane.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;

using Mix = array<int, 3>;
using Scores = vector<vector<int>>;
const int INF = 100000;
struct Layer {
  int w, mask, red;
  bool ok(int x, const Mix &stock) const {
    return popcount(unsigned(red & x)) <= stock[0] &&
           popcount(unsigned((mask ^ red) & x)) <= stock[1] &&
           w - popcount(unsigned(x)) <= stock[2] + 1;
  }
};

// Minimum Hamming cost, with arbitrary terminal fees, on every incoming mask.
void transform(vector<int> &D) {
  for (int j = 1; j < int(D.size()); j *= 2)
    for (int i = 0; i < int(D.size()); i += j * 2)
      for (int s = i; s < i + j; s++) {
        int a = D[s], b = D[s + j];
        D[s] = min(a, b + 1);
        D[s + j] = min(b, a + 1);
      }
}

Scores tails(const vector<Layer> &stages, Mix stock, bool moves) {
  int n = int(stages.size());
  Scores Q(n);
  vector<int> tail;
  for (int t = n - 1; t >= 0; t--) {
    auto S = stages[t];
    vector<int> before(S.mask + 1, INF);
    for (int k = 0; k <= S.mask; k++)
      if (S.ok(k, stock)) {
        if (t == n - 1)
          before[k] = 0;
        else {
          int z = (k << 1) & stages[t + 1].mask;
          auto &future = moves ? Q[t + 1] : tail;
          before[k] = min(future[z], future[z + 1]);
        }
      }
    Q[t] = before;
    transform(Q[t]);
    tail = move(before);
  }
  return Q;
}

using Cell = pair<int, uint64_t>;
Cell pay(int h, const vector<Layer> &stages, Mix stock, bool moves) {
  int n = int(stages.size()), bound = (1 << h) - 1;
  array<Scores, 3> fee;
  for (int v = 0; v < 3; v++)
    if (stock[v]) {
      Mix q = stock;
      q[v]--;
      fee[v] = tails(stages, q, moves);
      if (fee[v][0][0] >= INF)
        return {INF, 0};
    }
  // age h means that the protected wait is unused.
  vector<Cell> last(h + 1, {INF, 0});
  last[h] = {0, 0};
  for (int t = 0; t < n; t++) {
    auto [w, mask, red] = stages[t];
    vector<Cell> next((mask + 1) * (h + 1), {INF, 0});
    for (int k = 0; k <= mask; k++) {
      if (!stages[t].ok(k, stock))
        continue;
      int base = 0, unsafe = 0;
      array<int, 3> clients = {k & red, k & (red ^ mask), k ^ mask};
      for (int v = 0; v < 3; v++)
        if (stock[v]) {
          auto &M = fee[v][t];
          int x = M[k], bill = 0;
          for (int r = clients[v]; r; r &= r - 1) {
            int j = r & -r;
            if (M[k ^ j] >= x)
              bill |= j;
          }
          if (v < 2)
            base = max(base, x + int(bill != 0));
          else {
            base = max(base, x);
            unsafe = bill;
          }
        }
      // Predecessors differ only in the expired job, if any.
      for (int old = k >> 1; old < int(last.size()) / (h + 1);
           old += (bound + 1) / 2) {
        for (int age = 0; age <= h; age++) {
          auto [prev, word] = last[old * (h + 1) + age];
          if (prev >= INF)
            continue;
          int who = min(age + 1, h);
          auto attempt = [&](int owner, int tag) {
            if (owner == h && popcount(unsigned(mask ^ k)) > stock[2])
              return;
            int s = base;
            if (unsafe & ~(1 << owner))
              s = max(s, fee[2][t][k] + 1);
            Cell offer = {max(prev, s), (word << 2) + tag};
            auto &L = next[k * (h + 1) + owner];
            L = min(L, offer);
          };
          attempt(who, (k & 1) ? 0 : 1);
          if (who == h && !(k & 1))
            attempt(0, 2);
        }
      }
    }
    last.swap(next);
  }
  return *min_element(last.begin(), last.end());
}
int main() {
  ios::sync_with_stdio(false);
  string word;
  int h;
  Mix stock;
  while (cin >> h >> word >> stock[0] >> stock[1] >> stock[2]) {
    assert(word.size() <= 32 && h <= 14);
    vector<Layer> stages;
    int red = 0;
    for (char letter : word) {
      int w = min(h, 1 + int(stages.size())), mask = (1 << w) - 1;
      red = ((red << 1) + (letter == 'A')) & mask;
      stages.push_back({w, mask, red});
    }
    for (bool move : {false, true}) {
      auto [k, s] = pay(h, stages, stock, move);
      if (k >= INF)
        cout << "-1 0 ";
      else
        cout << k << " " << s << " ";
    }
    cout << "\n";
  }
}
