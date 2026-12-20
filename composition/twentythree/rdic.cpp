// Fresh products of the lifted flags over Z/8, using three binary planes per
// row.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <unordered_map>
#include <vector>
using namespace std;
using U = uint64_t;
struct Row {
  U a, b, c;
  void sub(Row y) {
    U borrow = ~a & y.a;
    c ^= y.c ^ ((~b & y.b) | (borrow & ~(b ^ y.b)));
    b ^= y.b ^ borrow;
    a ^= y.a;
  }
};
struct Flag {
  vector<U> basis;
  int ranks[3];
};
using Rows = vector<Row>;
Flag lifted(Rows rows) {
  Row piv[46];
  U used = 0;
  Flag result;
  for (int d = 0; d < 3; d++) {
    int k = 0;
    for (auto v : rows) {
      while (v.a) {
        int j = __builtin_ctzll(v.a);
        if (!((used >> j) & 1)) {
          piv[j] = v;
          used |= U(1) << j;
          result.basis.push_back(v.a);
          break;
        }
        v.sub(piv[j]);
      }
      if (!v.a && (v.b | v.c))
        rows[k++] = {v.b, v.c, 0};
    }
    result.ranks[d] = result.basis.size();
    rows.resize(k);
  }
  return result;
}
int price(const Flag &a, const Flag &b) {
  // For each left cut, add right cuts incrementally. Binary pivots are
  // triangular, so the existing left basis can be copied without reducing.
  int out = 0;
  U piv[46] = {};
  for (int j = 0; j < 3; j++) {
    out -= (2 * j + 1) * (a.ranks[j] + b.ranks[j]);
    U temp[46];
    for (int h = (j ? a.ranks[j - 1] : 0); h < a.ranks[j]; h++)
      piv[__builtin_ctzll(a.basis[h])] = a.basis[h];
    copy_n(piv, 46, temp);
    int r = a.ranks[j], i = 0;
    for (int k = 0; k < 3; k++) {
      while (i < b.ranks[k]) {
        U x = b.basis[i++];
        while (x) {
          int y = __builtin_ctzll(x);
          if (!temp[y]) {
            temp[y] = x;
            r++;
            break;
          }
          x ^= temp[y];
        }
      }
      out += 2 * r;
    }
  }
  return out;
}
Rows charts[18];
int start[7] = {};
U block[6] = {};
using Cuts = array<Flag, 42>;
unordered_map<U, Cuts> cuts;
unordered_map<U, int> scores;
const Cuts &flags(int i, U mask) {
  U key = mask | (U(i) << 50);
  auto [it, newkey] = cuts.try_emplace(key);
  if (newkey) {
    Rows fixed;
    for (int j = start[i]; j < start[i + 1]; j++)
      if (mask >> j & 1)
        fixed.push_back(charts[i][j - start[i]]);
    for (int a = 0; a < 6; a++) {
      Rows first = fixed;
      first.insert(first.end(), charts[6 + a].begin(), charts[6 + a].end());
      it->second[a] = lifted(first);
      for (int b = 0; b < 6; b++) {
        Rows second = first;
        second.insert(second.end(), charts[12 + b].begin(),
                      charts[12 + b].end());
        it->second[6 + 6 * a + b] = lifted(second);
      }
    }
  }
  return it->second;
}
int cost(int i, int j, U mask) {
  U x = mask & block[i], y = mask & block[j];
  U key = x | y | (U(6 * i + j) << 50);
  auto [it, newkey] = scores.try_emplace(key);
  if (newkey) {
    auto &left = flags(i, x);
    auto &right = flags(j, y);
    int ans = 0;
    for (int c = 0; c < 6; c++)
      for (int b = 0; b < 6; b++)
        ans += int(charts[6 + c].size()) * price(left[c], right[6 + c * 6 + b]);
    it->second = ans;
  }
  return it->second;
}
using Prices = array<int, 30>;
Prices evaluate(U m) {
  Prices p;
  int k = 0;
  for (int i = 0; i < 6; i++)
    for (int j = 0; j < 6; j++)
      if (i != j)
        p[k++] = cost(i, j, m);
  return p;
}
U full;
unsigned winners[48];
void visit(int next, int left, U deleted) {
  Prices p = evaluate(full ^ deleted);
  int low = *min_element(p.begin(), p.end());
  unsigned w = 0;
  for (int i = 0; i < 30; i++)
    if (p[i] == low)
      w |= 1u << i;
  if (left >= 2)
    winners[deleted ? __builtin_ctzll(deleted) + 1 : 0] = w;
  cout << deleted << " " << w;
  for (int x : p)
    cout << " " << x;
  cout << "\n";
  if (left)
    for (int j = next; j < 47; j++)
      visit(j + 1, left - 1, deleted | (U(1) << j));
}
int weight(U x) { return __builtin_popcountll(x); }
int best = 48;
U optimum = 0;
vector<U> options[6];
long long stages[8] = {};
U erase(U m, int t) { return t ? m & ~(U(1) << (t - 1)) : m; }
bool core(U m, int *target) {
  auto check = [&](int t) {
    U r = erase(m, t);
    int a = cost(0, 1, r), b = cost(1, 5, r);
    if (winners[t] == 1u) {
      if (a > b)
        return false;
      target[t] = a;
    } else {
      assert(winners[t] == (1u << 9) || winners[t] == ((1u << 9) | (1u << 26)));
      if (winners[t] & (1u << 26))
        b = min(b, cost(5, 1, r));
      if (b > a)
        return false;
      target[t] = b;
    }
    return true;
  };
  if (!check(0))
    return false;
  for (int j = 1; j <= 47; j++)
    if (winners[j] != 1u && !check(j))
      return false;
  for (int j = 1; j <= 47; j++)
    if (winners[j] == 1u && !check(j))
      return false;
  return true;
}
bool compatible(int i, int j, U m, const int *target) {
  U pair = m & (block[i] | block[j]);
  int p = min(cost(i, j, pair), cost(j, i, pair));
  for (int t = 0; t <= 47; t++) {
    U after = erase(pair, t);
    if (pair == after) {
      if (p < target[t])
        return false;
    } else if (cost(i, j, after) < target[t] || cost(j, i, after) < target[t])
      return false;
  }
  return true;
}
void physical() {
  for (int i = 0; i < 6; i++) {
    U req = 0;
    for (int j = start[i]; j < start[i + 1]; j++)
      if (!(winners[j + 1] & 1))
        req |= U(1) << j;
    U free = block[i] ^ req;
    for (U t = free;; t = (t - 1) & free) {
      options[i].push_back(t | req);
      if (!t)
        break;
    }
    sort(options[i].begin(), options[i].end(), [](U x, U y) {
      return weight(x) != weight(y) ? weight(x) < weight(y) : x < y;
    });
  }
  for (U a : options[0])
    for (U b : options[1])
      for (U c : options[5]) {
        U m = a | b | c;
        if (weight(m) >= best)
          break;
        stages[0]++;
        int target[48];
        if (!core(m, target))
          continue;
        stages[1]++;
        if (!compatible(0, 1, m, target) || !compatible(1, 5, m, target) ||
            !compatible(0, 5, m, target))
          continue;
        stages[2]++;
        vector<U> ok[5];
        int minimum = weight(m);
        for (int i : {4, 2, 3}) {
          for (U v : options[i]) {
            if (minimum + weight(v) >= best)
              break;
            if (compatible(i, 1, m | v, target) &&
                compatible(i, 5, m | v, target) &&
                compatible(i, 0, m | v, target))
              ok[i].push_back(v);
          }
          if (ok[i].empty())
            break;
          minimum += weight(ok[i].front());
        }
        if (ok[3].empty())
          continue;
        stages[3]++;
        for (U d : ok[4])
          for (U e : ok[2]) {
            if (weight(m | d | e) >= best)
              break;
            if (!compatible(2, 4, d | e, target))
              continue;
            stages[4]++;
            for (U f : ok[3]) {
              U t = m | d | e | f;
              if (weight(t) >= best)
                break;
              if (!compatible(3, 4, d | f, target) ||
                  !compatible(2, 3, e | f, target))
                continue;
              optimum = t;
              best = weight(t);
              stages[5]++;
            }
          }
      }
  cout << "physical " << best << " " << optimum;
  for (auto v : stages)
    cout << " " << v;
  cout << " " << cuts.size() << " " << scores.size() << "\n";
}
int main() {
  for (int i = 0; i < 18; i++) {
    int n;
    cin >> n;
    for (int j = 0; j < n; j++) {
      Row v;
      cin >> v.a >> v.b >> v.c;
      charts[i].push_back(v);
    }
    if (i < 6) {
      start[i + 1] = start[i] + n;
      block[i] = ((U(1) << n) - 1) << start[i];
    }
  }
  assert(start[6] == 47);
  full = (U(1) << 47) - 1;
  visit(0, 3, 0);
  assert(winners[0] == 1);
  physical();
}
