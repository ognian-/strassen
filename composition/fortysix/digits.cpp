// Append one arbitrary Boolean label at a fixed date. Each collision
// forbids a conjunction of two labels. Propagate its forced complement.
#include <algorithm>
#include <bit>
#include <iostream>
using namespace std;
int n, word[20], seq[20], cut;
long long visits, tests;
unsigned e[20][2];
int deficit(unsigned a, unsigned b, int len) {
  unsigned r = 0;
  for (int i = 0; i < len; i++, a >>= 1) {
    unsigned x = r | ((a & 1) ? b : ~b);
    r = x & ~(x - ((r << 1) | 1));
  }
  return len - popcount(r & ((1u << len) - 1));
}
unsigned forbid[40][2], choice;
bool assign(unsigned a, unsigned b) {
  if (a & b)
    return false;
  unsigned open = (1 << 20) - 1 - (a | b);
  if (!open) {
    for (int i = 0; i < 20; i++) {
      int j = 2 * i + (b >> i & 1);
      if ((forbid[j][0] & b) || (forbid[j][1] & a))
        return false;
    }
    choice = b;
    return true;
  }
  int j = countr_zero(open);
  for (int v : {0, 1}) {
    unsigned x = a, y = b;
    (v ? y : x) |= 1u << j;
    for (int k = 0; k < 20; k++) {
      if (x >> k & 1) {
        x |= forbid[2 * k][0];
        y |= forbid[2 * k][1];
      }
      if (y >> k & 1) {
        x |= forbid[2 * k + 1][0];
        y |= forbid[2 * k + 1][1];
      }
    }
    if (assign(x, y))
      return true;
  }
  return false;
}
bool visit(int d, int u) {
  if (u + n - d < 5)
    return false;
  if (d < n) {
    for (int i = 0; i < min(u + 1, 6); i++) {
      seq[d] = i;
      if (visit(d + 1, max(i + 1, u)))
        return true;
    }
    return false;
  }
  visits++;
  int l = 0;
  for (unsigned t = 0; t < 64; t++)
    if (popcount(t) == 3) {
      int w = 0;
      for (int k = 0; k < n; k++)
        w |= (t >> seq[k] & 1) << k;
      for (int j = 0; j < l; j++)
        if (deficit(word[j], w, n) < 2)
          return false;
      word[l++] = w;
    }
  for (cut = 0; cut <= n / 2; cut++) {
    tests++;
    for (auto &row : forbid)
      row[0] = row[1] = 0;
    for (int i = 0; i < 20; i++) {
      for (int a : {0, 1})
        e[i][a] = (word[i] & ((1 << cut) - 1)) | (a << cut) |
                  ((word[i] >> cut) << (cut + 1));
      for (int j = 0; j < i; j++) {
        int count = 0;
        for (int a : {0, 1})
          for (int b : {0, 1})
            if (deficit(e[i][a], e[j][b], n + 1) < 3) {
              forbid[2 * i + a][!b] |= 1u << j;
              forbid[2 * j + b][!a] |= 1u << i;
              count++;
            }
        if (count == 4)
          goto next;
      }
    }
    if (assign(0, 0))
      return true;
  next:;
  }
  return false;
}
int main() {
  for (n = 6; n <= 13; n++) {
    visits = tests = 0;
    bool ok = visit(0, 0);
    cout << n << " " << visits << " " << tests;
    if (ok) {
      cout << " " << cut << " " << choice;
      for (int i = 0; i < n; i++)
        cout << " " << seq[i];
    }
    cout << endl;
    if (ok)
      break;
  }
}
