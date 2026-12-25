// Each pair uses one random-access primary read, plus an optional side read.
// Optimize all positive uniform block lengths within each stream.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;

struct Format {
  int desc, side, asym, fee;
};
struct Option {
  int a, b;
  vector<int> prefix;
};
struct Result {
  long long price = 1LL << 60;
  int esc = 0, bits = 0, length = 0;
};
int lengths[25][9];
int payload(int w, int n) {
  return lengths[w][8] * (n / 8) + lengths[w][n % 8];
}

int main() {
  for (int w = 1; w <= 24; w++)
    for (int i = 1; i <= 8; i++)
      lengths[w][i] = lengths[w][i - 1] + ((w * (i - 1)) % 8 + w + 7) / 8;
  int n, f;
  while (cin >> n >> f) {
    vector<Format> formats(f);
    for (auto &t : formats)
      cin >> t.desc >> t.side >> t.asym >> t.fee;
    vector<int> x(n), y(n);
    for (int i = 0; i < n; i++)
      cin >> x[i] >> y[i];
    vector<Option> choices;
    for (int a = 1; a <= 12; a++)
      for (int b = 1; b <= 12; b++) {
        if (a > 10 && a != b)
          continue;
        int u = 1 << (a - 1), v = 1 << (b - 1);
        vector<int> s(n + 1);
        for (int i = 0; i < n; i++)
          s[i + 1] =
              s[i] + int(x[i] <= -u || x[i] >= u || y[i] < -v || y[i] >= v);
        choices.push_back({a, b, move(s)});
      }
    vector<Result> total(f);
    for (int size = 1; size <= n; size++) {
      vector<Result> R(f);
      for (auto &t : R)
        t.price = 0;
      vector<Result> block(f);
      for (int j = 0; j < n; j += size) {
        int k = min(n, j + size), l = k - j;
        for (auto &p : block)
          p.price = 1LL << 60;
        for (auto &c : choices) {
          int count = c.prefix[k] - c.prefix[j];
          if (count > (1 << c.b))
            continue;
          int w = c.a + c.b;
          int body = ((l * w + 7) / 8) * 8;
          int scan = payload(w, l);
          for (int i = 0; i < f; i++) {
            auto &t = formats[i];
            if (!t.asym && c.a != c.b)
              continue;
            int bits = 8 * t.desc + body + t.side * count;
            // fee in eighths of a byte per additional 8-byte word.
            int gas = l * (14 + t.desc) + scan + count * (7 + t.side / 8);
            long long price = 8LL * bits + t.fee * gas;
            auto &p = block[i];
            if (price < p.price || (price == p.price && count < p.esc))
              p = {price, count, bits, size};
          }
        }
        for (int i = 0; i < f; i++) {
          const auto &p = block[i];
          assert(p.price < (1LL << 60));
          R[i].price += p.price;
          R[i].bits += p.bits;
          R[i].esc += p.esc;
        }
      }
      for (int i = 0; i < f; i++) {
        auto &t = total[i], &q = R[i];
        // Round a packed side stream to bytes once.
        q.price += 8 * ((8 - q.bits % 8) % 8);
        if (q.price < t.price) {
          t = q;
          t.length = size;
        }
      }
    }
    for (auto &p : total)
      cout << p.length << ' ' << p.price << ' ' << p.esc << ' ' << p.bits
           << '\n';
  }
}
