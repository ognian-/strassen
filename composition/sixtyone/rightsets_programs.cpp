#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;

// Ordered programs. Orient every intermediate variable positively.
// A subtraction uses the larger positive value as the minuend.
long long nodes = 0;
int len, floor_value;
int val[12] = {1}, source[12], partner[12], signum[12];

bool target(int v) {
  if (len == 10)
    return v == 317 || v == 383;
  return v == 563 || v == 569 || v == 571 || v == 577 || v == 641 || v == 643 ||
         v == 769;
}

void emit(int p) {
  int pulse[12] = {};
  pulse[len] = 1;
  for (int j = len; j >= 1; --j) {
    if (!pulse[j] || !(val[j - 1] % p))
      return;
    pulse[source[j]] += pulse[j];
    pulse[partner[j]] += signum[j] * pulse[j];
  }
  assert(pulse[0] == p);
  cout << len << " " << p;
  for (int j = 1; j <= len; ++j)
    cout << " " << source[j] << " " << (partner[j] + 1) * signum[j];
  cout << "\n";
}

void visit(int k, int maximum) {
  ++nodes;
  for (int u = 0; u < k; ++u)
    for (int v = 0; v <= u; ++v) {
      for (int d : {1, -1}) {
        int x = val[u] + d * val[v];
        if (!x)
          continue;
        int a = u, b = v;
        if (x < 0) {
          swap(a, b);
          x = -x;
        }
        int peak = max(maximum, x);
        if ((peak << (len - k)) < floor_value)
          continue;
        val[k] = x;
        source[k] = a;
        partner[k] = b;
        signum[k] = d;
        if (k == len) {
          if (target(x))
            emit(x);
        } else
          visit(k + 1, peak);
      }
    }
}
int main() {
  for (len = 10; len <= 11; ++len) {
    floor_value = len == 10 ? 317 : 563;
    nodes = 0;
    visit(1, 1);
    cout << 0 << " " << len << " " << nodes << "\n";
  }
}
