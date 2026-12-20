// Exact deletion families in the 21-coordinate quotient.
#include <array>
#include <stdexcept>
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_main
#include "../twentyfive/digits.cpp"
#undef main
#pragma GCC diagnostic pop

using State = array<Module<3>, 7>;
struct Term {
  Row q;
  vector<int> addresses;
};
vector<Term> directions;
using Count = __uint128_t;
unsigned long long pruned, visits, forced, branches, closures;
int longest = -1;
vector<int> maximum_;
vector<vector<int>> maxima;
array<Count, 100> counts;
Count choose[100][100];

bool admits(State &s, Row v) {
  ++visits;
  for (int i = 0; i < 7; i++) {
    s[i].add(v);
    if (s[i].has(target, i == 0 ? 1 : 2))
      return false;
  }
  return true;
}
void print(Count t) {
  if (t > 9)
    print(t / 10);
  cout << int(t % 10);
}
void terminal(vector<int> take, int unrestricted) {
  array<Count, 100> poly{};
  for (int i = 0; i <= unrestricted; i++)
    poly[i] = choose[unrestricted][i];
  for (int j : take) {
    int w = directions[j].addresses.size();
    for (int m = 99; m >= 0; m--) {
      Count y = 0;
      for (int i = 1; i <= w && i <= m; i++)
        y += choose[w][i] * poly[m - i];
      poly[m] = y;
    }
  }
  for (int i = 0; i < 100; i++)
    counts[i] += poly[i];
}
void solve(const State &s, const vector<int> &options, vector<int> take,
           vector<int> unmarked) {
  ++branches;
  if (branches > 1000000) {
    cerr << longest << " " << visits << " " << pruned << " " << closures
         << "\n";
    throw runtime_error("prefix limit");
  }
  vector<int> pool;
  for (int j : options) {
    State y = s;
    if (!admits(y, directions[j].q))
      continue;
    bool same = true;
    for (int i = 0; i < 7; i++)
      same &= s[i].rank == y[i].rank;
    if (same) {
      ++forced;
      unmarked.push_back(j);
    } else
      pool.push_back(j);
  }
  int upper = 0;
  for (auto &set : {pool, take, unmarked})
    for (int j : set)
      upper += directions[j].addresses.size();
  if (upper < longest) {
    pruned++;
    return;
  }
  // Pack disjoint forbidden subsets greedily, charging at least
  // the lightest member of each failed subword.
  State approx = s;
  int low = 0;
  for (int j : pool) {
    if (!admits(approx, directions[j].q)) {
      low += directions[j].addresses.size();
      approx = s;
      if (upper - low < longest) {
        pruned++;
        return;
      }
    }
  }
  bool all = true;
  State x = s;
  for (int j : pool)
    if (!admits(x, directions[j].q)) {
      all = false;
      break;
    }
  if (all) {
    ++closures;
    unmarked.insert(unmarked.end(), pool.begin(), pool.end());
    vector<int> best;
    for (int j : unmarked)
      best.insert(best.end(), directions[j].addresses.begin(),
                  directions[j].addresses.end());
    terminal(take, best.size());
    for (int j : take)
      best.insert(best.end(), directions[j].addresses.begin(),
                  directions[j].addresses.end());
    sort(best.begin(), best.end());
    if (int(best.size()) > longest)
      maxima.clear();
    if (int(best.size()) >= longest)
      maxima.push_back(best);
    if (int(best.size()) > longest ||
        (int(best.size()) == longest && best < maximum_)) {
      maximum_ = best;
      longest = best.size();
    }
    return;
  }
  int j = pool.front();
  pool.erase(pool.begin());
  x = s;
  if (!admits(x, directions[j].q))
    throw runtime_error("repeat");

  take.push_back(j);
  solve(x, pool, take, unmarked);
  take.pop_back();
  solve(s, pool, take, unmarked);
}
int value(State &s, int k) {
  for (int i = 0; i < 3; i++)
    if (s[k].has(target, i))
      return i + 1;
  return 4;
}
int main() {
  for (int i = 0; i < 100; i++) {
    choose[i][0] = 1;
    for (int j = 1; j <= i; j++)
      choose[i][j] = choose[i - 1][j - 1] + choose[i - 1][j];
  }
  int n, w, words;
  cin >> target >> n >> w >> words;
  vector<int> options;
  for (int i = 0; i < n; i++) {
    int k;
    cin >> k;
    vector<int> indices(k);
    for (int &x : indices)
      cin >> x;
    directions.push_back({read(), indices});
    options.push_back(i);
  }
  Row kernel = read();
  vector<vector<Row>> groups(w);
  for (auto &g : groups) {
    int k;
    cin >> k;
    while (k--)
      g.push_back(read());
  }
  for (int i = 0; i < words; i++) {
    State s{};
    for (auto &v : s)
      v.add(kernel);
    int a[6];
    for (int &x : a)
      cin >> x;
    for (int j = 0; j < 7; j++)
      for (int k = 0; k < 6; k++)
        if (j == 0 || 6 - j != k)
          for (Row y : groups[a[k]])
            s[j].add(y);
    for (int k = 0; k < 7; k++)
      if (value(s, k) != (k ? 4 : 3))
        throw runtime_error("start");
    for (int d : options) {
      State x = s;
      for (auto &v : x)
        v.add(directions[d].q);
      for (int k = 0; k < 7; k++)
        cout << value(x, k);
      cout << " ";
    }
    cout << "\n";
    if (!i) {
      auto ordered = options;
      stable_sort(ordered.begin(), ordered.end(), [](int j, int k) {
        return directions[j].addresses.size() > directions[k].addresses.size();
      });
      solve(s, ordered, {}, {});
    }
  }
  sort(maxima.begin(), maxima.end());
  assert(maxima.front() == maximum_ && maxima.size() == counts[longest]);
  for (auto &path : maxima)
    for (int j : path)
      cout << j << " ";
  cout << "\n";
  cout << visits << " " << branches << " " << closures << " " << pruned << " "
       << forced << "\n";
  for (int i = longest; i <= longest; i++) {
    print(counts[i]);
    cout << " ";
  }
  cout << "\n";
  for (int i : maximum_)
    cout << i << " ";
  cout << "\n";
}
