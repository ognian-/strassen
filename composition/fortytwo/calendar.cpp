// Compare words up to their shorter stop. Deletion dates are public.
#include <algorithm>
#include <bit>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U = unsigned long long;
struct Word {
  int price;
  string s;
};
vector<Word> words;
vector<vector<U>> adj;
vector<int> chosen, witness;
int q, cap, common, best = 999;
long long visits = 0;
void generate(string s, int price, int last) {
  if (s.size() >= 5)
    words.push_back({price + last, s});
  for (int j = 0; j < q; j++) {
    int c = price + 1 + j + abs(j - last);
    if (c + j <= cap)
      generate(s + char('0' + j), c, j);
  }
}
void search(const vector<U> &available, int sum) {
  visits++;
  if (chosen.size() == 9) {
    best = sum;
    witness = chosen;
    return;
  }
  int need = 9 - int(chosen.size());
  vector<U> uncolored = available;
  int n = uncolored.size();
  // If fewer than 'need' independent classes cover this node, prune.
  for (int c = 1; c < need; c++) {
    auto open = uncolored;
    bool any = false;
    for (int i = 0; i < n; i++)
      while (open[i]) {
        int j = 64 * i + countr_zero(open[i]);
        uncolored[i] &= ~(1ULL << (j % 64));
        open[i] &= open[i] - 1;
        for (int k = i; k < n; k++)
          open[k] &= ~adj[j][k];
        any = true;
      }
    if (!any)
      return;
  }
  for (int i = 0; i < n; i++) {
    for (U x = available[i]; x; x &= x - 1) {
      int j = 64 * i + countr_zero(x);
      int fee = words[j].price;
      if (sum + need * fee >= best)
        return;
      // Ascending address removes duplicate cliques.
      vector<U> next(n);
      int count = 0;
      for (int k = i; k < n; k++) {
        next[k] = available[k] & adj[j][k];
        if (k == i)
          next[k] &= x & (x - 1);
        count += popcount(next[k]);
      }
      if (count + 1 < need)
        continue;
      chosen.push_back(j);
      search(next, sum + fee);
      chosen.pop_back();
    }
  }
}
int main() {
  cin >> q >> cap >> common;
  generate("", 0, 0);
  sort(words.begin(), words.end(), [](auto &a, auto &b) {
    return pair(a.price, a.s) < pair(b.price, b.s);
  });
  int n = words.size(), w = (n + 63) / 64;
  adj.assign(n, vector<U>(w));
  for (int i = 0; i < n; i++)
    for (int j = 0; j < i; j++) {
      auto &a = words[i].s, &b = words[j].s;
      if (common && a.size() != b.size())
        continue;
      int d = 0;
      for (int k = 0; k < int(min(a.size(), b.size())); k++)
        d += a[k] != b[k];
      if (d >= 5) {
        adj[i][j / 64] |= 1ULL << (j % 64);
        adj[j][i / 64] |= 1ULL << (i % 64);
      }
    }
  vector<U> full(w, ~0ULL);
  if (n % 64)
    full.back() = (1ULL << (n % 64)) - 1;
  search(full, 0);
  cout << n << " " << visits << " " << best << "\n";
  for (int i : witness)
    cout << words[i].price << " " << words[i].s << "\n";
}
