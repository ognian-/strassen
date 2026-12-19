// A wire label is a colour. The columns in each colour must be
// independent on the evaluation rows of cost at most b.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
struct Span {
  vector<vector<int>> piv;
  explicit Span(int d) : piv(d) {}
  bool add(vector<int> a) {
    static const int inv[] = {0, 1, 4, 5, 2, 3, 6};
    for (size_t i = 0; i < a.size(); i++)
      if (a[i]) {
        auto &p = piv[i];
        if (p.empty()) {
          int c = inv[a[i]];
          for (auto &x : a)
            x = x * c % 7;
          p = move(a);
          return true;
        }
        int c = 7 - a[i];
        for (size_t j = i; j < a.size(); j++)
          a[j] = (a[j] + c * p[j]) % 7;
      }
    return false;
  }
};
int main() {
  int m[36][36];
  for (auto &row : m)
    for (int &x : row)
      if (!(cin >> x))
        return 1;
  int n, b, s;
  while (cin >> n >> b >> s) {
    int size = n == 1 ? 36 : 1296;
    auto d = [](int i) { return (i / 6 + i % 6 + 5) / 6; };
    vector<vector<int>> columns(size);
    for (int k = 0; k < size; k++)
      for (int i = 0; i < size; i++)
        if (d(i / 36) + d(i % 36) <= b)
          columns[k].push_back(m[k / 36][i / 36] * m[k % 36][i % 36] % 7);
    int width = columns[0].size();
    assert((s - 1) * width < size && s * width >= size);
    vector<int> order(size), label(size);
    for (int k = 0; k < size; k++)
      order[k] = k;
    mt19937 gen(14150);
    for (int trial = 1; trial <= 500; trial++) {
      // Fisher-Yates with a specified generator for reproducibility.
      for (int i = size - 1; i > 0; i--)
        swap(order[i], order[gen() % (i + 1)]);
      vector<Span> bases(s, Span(width));
      int j = 0;
      for (; j < size; j++) {
        int k = order[j], p = 0;
        for (; p < s; p++) {
          int l = (j + p) % s;
          if (bases[l].add(columns[k])) {
            label[k] = l;
            break;
          }
        }
        if (p == s)
          break;
      }
      if (j == size) {
        // Replay the colours independently on ordinary monomials,
        // visiting columns and rows in reverse of the natural order.
        auto monomial = [](int k, int i) {
          int result = 1;
          for (int j = 0; j < i / 6; j++)
            result = result * (1 + k / 6) % 7;
          for (int j = 0; j < i % 6; j++)
            result = result * (1 + k % 6) % 7;
          return result;
        };
        vector<Span> replay(s, Span(width));
        for (int k = size - 1; k >= 0; k--) {
          vector<int> col;
          for (int i = size - 1; i >= 0; i--)
            if (d(i / 36) + d(i % 36) <= b)
              col.push_back(monomial(k / 36, i / 36) *
                            monomial(k % 36, i % 36) % 7);
          if (!replay[label[k]].add(col))
            return 3;
        }
        cout << n << " " << b << " " << s << " " << trial;
        for (auto v : label)
          cout << " " << v;
        cout << endl;
        break;
      }
      if (trial == 500)
        return 2;
    }
  }
}
