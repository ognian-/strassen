// Three anonymous fee games. The input DAGs are in reverse dependency order.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>

using Cell = std::pair<int, int>;
using Price = std::array<Cell, 3>;
using Menu = std::vector<Cell>;
using Cut = std::array<Menu, 3>;
using namespace std;

struct Move {
  int question;
  vector<Cell> children;
};

struct Node {
  int balance, truth;
  vector<Move> moves;
};

struct Game {
  vector<Node> nodes;
  array<int, 3> root;
  Game() {
    int n;
    cin >> n;
    assert(0 < n && n < 100000);
    for (auto &v : root)
      cin >> v;
    nodes.resize(n);
    for (int j = 0; j < n; ++j) {
      auto &state = nodes[j];
      int choices;
      cin >> state.balance >> state.truth >> choices;
      state.moves.resize(choices);
      for (auto &m : state.moves) {
        int length;
        cin >> m.question >> length;
        m.children.resize(length);
        for (auto &[k, r] : m.children) {
          cin >> k >> r;
          assert(0 <= k && k < j);
        }
      }
    }
    assert(cin);
  }
};

void insert(Menu &M, int a, int b) {
  for (size_t j = 0; j < M.size();) {
    auto [x, y] = M[j];
    if (x <= a && y <= b)
      return;
    if (x >= a && y >= b) {
      M[j] = M.back();
      M.pop_back();
    } else {
      ++j;
    }
  }
  M.emplace_back(a, b);
}

int read(Cell xy, int i) { return i ? xy.second : xy.first; }

struct Cost {
  array<int, 3> ordinary, flag;
  int fee;

  int pay(const Node &s, int a, int r) const {
    return ordinary[a] + ((s.balance == 2 && r == -2) ? flag[a] : 0);
  }

  Cut layer(const Game &G, const Price &T) const {
    vector<Menu> V;
    V.reserve(G.nodes.size());
    for (const auto &s : G.nodes) {
      Menu options;
      if (s.truth >= 0) {
        int w = read(T[s.balance], s.truth);
        options.emplace_back(w, w);
      }
      for (const auto &m : s.moves) {
        Menu current{{0, 0}};
        for (auto [k, r] : m.children) {
          Menu next;
          int p = pay(s, m.question, r);
          for (auto [a, b] : current)
            for (auto [x, y] : V[k])
              insert(next, max(a, p + x + (r == 0 ? fee : 0)),
                     max(b, p + y + (r == 1 ? fee : 0)));
          current.swap(next);
        }
        for (auto [a, b] : current)
          insert(options, a, b);
      }
      assert(!options.empty());
      V.push_back(move(options));
    }
    return {V[G.root[0]], V[G.root[1]], V[G.root[2]]};
  }

  int first(const Game &G, const Price &T) const {
    vector<int> V;
    V.reserve(G.nodes.size());
    for (const auto &s : G.nodes) {
      int best = s.truth >= 0 ? read(T[s.balance], s.truth) : 1000000000;
      for (const auto &m : s.moves) {
        int worst = 0;
        for (auto [k, r] : m.children)
          worst = max(worst, V[k] + pay(s, m.question, r) + (r == 0 ? fee : 0));
        best = min(best, worst);
      }
      V.push_back(best);
    }
    return V[G.root[2]];
  }
};

// The terminal menu is public to the earlier game. Without disclosure
// choose one entire continuation before taking the earlier maximum.
vector<Price> offers(const Cut &C, bool disclose, bool reset) {
  assert(C[0].size() == 1 && C[1].size() == 1);
  Menu pairs = C[2];
  if (disclose) {
    Cell v = pairs[0];
    for (auto [x, y] : pairs) {
      v.first = min(v.first, x);
      v.second = min(v.second, y);
    }
    pairs = {v};
  }
  vector<Price> out;
  for (auto pair : pairs)
    out.push_back(reset ? Price{pair, pair, pair} : Price{C[0][0], C[1][0], pair});
  return out;
}

int main() {
  int n;
  cin >> n;
  vector<Game> G(n);
  int p, u, v, d, w;
  while (cin >> p >> u >> v >> d >> w) {
    Cost C{{9 * w, 8 * w, p}, {u, v, 4 * w}, d};
    Cut last = C.layer(G[0], Price{});
    for (int reset : {0, 1}) {
      for (int b : {0, 1}) {
        vector<Cut> middle;
        for (auto &z : offers(last, b, reset))
          middle.push_back(C.layer(G[0], z));
        for (int a : {0, 1}) {
          vector<int> best(n, 1000000000);
          for (auto &M : middle)
            for (auto &Y : offers(M, a, reset))
              for (int k = 0; k < n; ++k)
                best[k] = min(best[k], C.first(G[k], Y));
          for (int t : best)
            cout << t << " ";
        }
      }
    }
    cout << "\n";
  }
}
