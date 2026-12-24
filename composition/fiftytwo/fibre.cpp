// All coordinate schedules up to relabelling. An extra query is issued
// only after the deletion outcome. Emit all legal schedules.
#include <algorithm>
#include <bit>
#include <iostream>
using namespace std;
int n, seq[18], stamp[1 << 16], L[1 << 16], W[20], N;
long long visits;

bool test() {
  ++visits;

  for (int j = 0; j < 20; j++) {
    int w = 0;
    for (int k = 0; k < n; k++)
      w |= ((W[j] >> seq[k]) & 1) << k;
    for (int a = 0; a < n; a++) {
      int h = (w & ((1 << a) - 1)) | ((w >> (a + 1)) << a);
      for (int b = a; b < n - 1; b++) {
        int v = (h & ((1 << b) - 1)) | ((h >> (b + 1)) << b);
        if (stamp[v] != N) {
          stamp[v] = N;
          L[v] = 0;
        }
        auto &r = L[v];
        if (!(r >> j & 1) && r) {
          if (popcount(unsigned(r)) >= 2)
            return false;
        }
        r |= 1 << j;
      }
    }
  }
  return true;
}
bool visit(int d, int h) {
  if (d == n) {
    ++N;
    if (test()) {
      for (int k = 0; k < n; k++)
        cout << seq[k];
      cout << "\n";
    }
    return false;
  }
  for (int i = 0; i < min(h + 1, 6); i++) {
    seq[d] = i;
    visit(d + 1, max(h, i + 1));
  }
  return false;
}

int main() {
  int j = 0;
  for (unsigned i = 0; i < 64; i++)
    if (popcount(i) == 3)
      W[j++] = i;
  n = 11;
  visit(0, 0);
  cout << visits << "\n";
}
