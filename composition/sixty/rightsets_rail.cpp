// Fixed 32-block board. Track two distinguished blocks and a ball in the
// weak order on the remaining thirty. Unlimited repetitions inside each ball.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using B = uint64_t;
struct Ball {
  using Row = array<int, 30>;
  vector<Row> list;
  vector<array<int, 29>> next;
  int lim[3]{};
  Ball() {
    Row r;
    for (int j = 0; j < 30; j++)
      r[j] = j;
    map<Row, int> index;
    index[r] = 0;
    list.push_back(r);
    lim[0] = 1;
    for (int k = 1; k <= 2; k++) {
      for (int i = 0; i < lim[k - 1]; i++)
        for (int j = 0; j < 29; j++) {
          Row x = list[i];
          swap(x[j], x[j + 1]);
          if (index.find(x) == index.end()) {
            index[x] = int(list.size());
            list.push_back(x);
          }
        }
      lim[k] = list.size();
    }
    for (Row x : list) {
      array<int, 29> q;
      for (int j = 0; j < 29; j++) {
        swap(x[j], x[j + 1]);
        q[j] = index.count(x) ? index[x] : -1;
        swap(x[j], x[j + 1]);
      }
      next.push_back(q);
    }
  }
} graph;
B stars[32], moveset[32][4];
int order_[32], counts[32];
bool legal(B s, int x, int y, int h) {
  h -= 32 + 2 * ((x < 16) + (y < 16));
  for (int j = 0; j < counts[x]; j++)
    for (int k = 0; k < counts[y]; k++)
      if (popcount(s ^ moveset[x][j] ^ moveset[y][k]) <= h)
        return true;
  return false;
}
bool reach(int a, int b, int h, int k) {
  int back[30], m = 0, cap = graph.lim[k];
  for (int i = 0; i < 32; i++)
    if (i != a && i != b)
      back[m++] = order_[i];
  int src = 32 * a + b, dst = 32 * b + a;
  vector<int> pred(1024 * cap, -1), todo{src};
  pred[src] = src;
  for (size_t t = 0; t < todo.size() && pred[dst] == -1; t++) {
    int w = todo[t], u = w / 32 % 32, v = w % 32, r = w / 1024;
    int P[32];
    int e = 0;
    for (int i = 0; i < 32; i++)
      P[i] = i == u ? order_[a] : i == v ? order_[b] : back[graph.list[r][e++]];
    B s = 0;
    for (int j = 0; j < 31; s ^= stars[P[j++]]) {
      int zu = u + (j == u) - (j + 1 == u);
      int zv = v + (j == v) - (j + 1 == v);
      int nr = r;
      if (zu == u && zv == v) {
        nr = graph.next[r][j - (j > u) - (j > v)];
        if (nr < 0 || nr >= cap)
          continue;
      }
      int d = 1024 * nr + 32 * zu + zv;
      if (pred[d] == -1 && legal(s, P[j], P[j + 1], h)) {
        pred[d] = 32 * w + j;
        todo.push_back(d);
      }
    }
  }
  cout << a << ' ' << b << ' ' << h << ' ' << k << ' ' << todo.size();
  bool ok = pred[dst] != -1;
  vector<int> W;
  if (ok)
    for (int w = dst; w != src; w = pred[w] / 32)
      W.push_back(pred[w] % 32);
  reverse(W.begin(), W.end());
  for (int z : W)
    cout << ' ' << z;
  cout << endl;
  return ok;
}
int main() {
  for (int &i : order_)
    cin >> i;
  for (int i = 0; i < 32; i++) {
    cin >> stars[i] >> counts[i];
    assert(counts[i] == 2 || counts[i] == 4);
    for (int j = 0; j < counts[i]; j++)
      cin >> moveset[i][j];
  }
  int a, b, H, L;
  while (cin >> a >> b >> H >> L)
    for (int h = L; h < H; h++)
      for (int k = 0; k <= 2; k++)
        if (reach(a, b, h, k)) {
          H = h;
          break;
        }
}
