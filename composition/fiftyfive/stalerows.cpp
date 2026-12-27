#define main liv_single
#include "../fiftyfour/askdates.cpp"
#undef main

using G = Game<3>;
int main() {
  int n, l, r;
  while (cin >> n >> l >> r) {
    G game(n, l, 12);
    game.once = false;
    vector<int> groups(n);
    for (auto &x : groups)
      cin >> x;
    for (int i = 0; i < r; i++) {
      unsigned x, u;
      cin >> x >> u;
      G::State s{};
      for (int j = 0; j < n; j++) {
        if (x >> groups[j] & 1)
          s.x.set(j);
        if (u >> groups[j] & 1)
          s.u.set(j);
      }
      assert(s.x.any() && !(s.u - s.x).any());
      int upper = l == 2 ? 11 : 5, lower = -1;
      while (upper - lower > 1) {
        int b = (lower + upper) / 2;
        if (game.ok(s, b))
          upper = b;
        else
          lower = b;
      }
      assert(game.ok(s, upper));
      game.tree.clear();
      game.emit(s, upper);
      int checked = 0, maxdepth = 0;
      for (int j = 0; j < n; j++)
        if (x >> groups[j] & 1) {
          int h = 0;
          for (int error = -1; error < h; error++) {
            int t = 0, d = 0;
            while (game.tree[t][0] >= 0) {
              auto [k, a, b] = game.tree[t];
              bool bit = (game.E[k].a[j / 64] >> (j % 64)) & 1;
              t = (bit ^ (d == error)) ? b : a;
              d++;
            }
            assert(game.answer[j] >> game.tree[t][1] & 1);
            checked++;
            assert(d <= upper);
            maxdepth = max(maxdepth, d);
            if (error == -1 && (u >> groups[j] & 1))
              h = d;
          }
        }
      assert(maxdepth == upper);
      cout << x << " " << u << " " << upper << " " << checked << endl;
    }
  }
}
