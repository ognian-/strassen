#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#define main previous_main
#include "../eight/legal.cpp"
#undef main
#pragma GCC diagnostic pop
#include <map>
int main() {
  int shapes, count;
  std::cin >> shapes >> count;
  std::vector<std::array<int, 8>> targets(count);
  for (auto &t : targets)
    for (auto &u : t)
      std::cin >> u;
  for (int h = 0; h < shapes; h++) {
    int y, n;
    std::cin >> y >> n;
    Graph g;
    for (int k = 0; k < n; k++) {
      int support, sign;
      std::cin >> support >> sign;
      for (int i = 0; i < 128; i++)
        if ((i & support) == sign || (i & support) == (support ^ sign)) {
          int j = norm(i ^ support);
          g.edge(i == y ? 0 : i, j == y ? 0 : j);
        }
    }
    g.distances(y);
    using Signature = std::array<int, 8>;
    // Intern the entire ordered array of distance and legal first hops.
    std::map<std::pair<int, Set>, int> letters;
    int id[128];
    for (int i = 0; i < 128; i++) {
      if (y && i == y)
        continue;
      Set hops = 0;
      for (Set s = g.adj[0]; s; s &= s - 1)
        if (1 + g.d[first(s)][i] == g.d[0][i])
          hops |= bit(first(s));
      id[i] = letters.emplace(std::make_pair(g.d[0][i], hops), letters.size())
                  .first->second;
    }
    id[y] = id[0];
    std::map<Signature, std::vector<int>> groups;
    for (int i = 0; i < count; i++) {
      Signature s;
      for (int j = 0; j < 8; j++)
        s[j] = id[targets[i][j]];
      groups[s].push_back(i);
    }
    for (auto &[key, items] : groups)
      if (items.size() > 1) {
        std::vector<Set> vertices;
        std::vector<int> costs;
        for (int i : items) {
          Set s = 1;
          for (int x : targets[i])
            if (x != y)
              s |= bit(x);
          vertices.push_back(s);
          costs.push_back(g.price(s & ~Set(1)));
        }
        for (int i = 1; i < (int)items.size(); i++)
          for (int j = 0; j < i; j++) {
            Set u = vertices[i] | vertices[j];
            int k = costs[i] + 1 - size(u);
            bool works = costs[i] == costs[j] && k >= 0 && g.connect(u, k);
            std::cout << h << " " << items[j] << " " << items[i] << " "
                      << costs[j] << " " << costs[i] << " " << works << "\n";
          }
      }
  }
}
