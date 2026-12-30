// Read terms.cpp's TSV on stdin. The request file contains tag, TAB, name.
// R and C are individual roots, A and K are the two additional batches.
// P marks a probe for which shortest paths are also requested.
// Use --pick for the separate operation of choosing whole declaration
// records for the independent checker. This is not a term-reach statistic.
// Use --contexts to stop paths at up to six named theorem applications.
// c++ -std=c++20 -O2 reach.cpp -o reach
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

using U = uint32_t;
using Mask = uint64_t;
using View = std::string_view;
using std::string;

static void check(bool b, const char *why) {
    if (!b)
        throw std::runtime_error(why);
}

static U positive(View s) {
    U id = 0;
    auto [end, error] = std::from_chars(s.data(), s.data() + s.size(), id);
    check(error == std::errc{} && end == s.data() + s.size() && id, "bad integer");
    return id;
}

static View pop(View &s, char delim, bool last = false) {
    auto pos = s.find(delim);
    if (pos == s.npos) {
        check(last, "truncated tab-separated row");
        auto chunk = s;
        s = {};
        return chunk;
    }
    auto chunk = s.substr(0, pos);
    s.remove_prefix(pos + 1);
    return chunk;
}

static constexpr Mask bit(U i) { return Mask(1) << i; }

struct Row {
    U raw, tag, begin, middle, end;
    string name;
};

// For each constant keep the roots reaching that constant by following
// ONLY values, ONLY types, or arbitrary edges after a specified first edge.
// The expressions under each edge include their internal binder types.
struct Visit {
    Mask value = 0, type = 0, from_value = 0, from_type = 0;
    bool send(const Visit &src, bool v) {
        Mask &target = v ? value : type;
        Mask edge = v ? src.value : src.type;
        Mask fresh =
            (edge & ~target) | (src.from_value & ~from_value) | (src.from_type & ~from_type);
        target |= edge;
        from_value |= src.from_value;
        from_type |= src.from_type;
        return fresh != 0;
    }
    Mask any() const { return value | type | from_value | from_type; }
};

class Graph {
    std::vector<string> tags, root_names, probe_names;
    std::vector<U> dense{0}, edges, root_ids;
    std::vector<Row> rows{{}};
    std::vector<Visit> vis;
    std::vector<unsigned char> cone, saved;
    std::unordered_map<string, Mask> seeds;
    std::unordered_map<string, U> need;
    uint64_t type_size = 0, forward = 0, self = 0;

    static U small(size_t n) {
        check(n < std::numeric_limits<U>::max(), "graph limit");
        return U(n);
    }
    void references(View s) {
        U last = 0;
        while (!s.empty()) {
            auto id = positive(pop(s, ',', true));
            check(id > last, "references not unique and sorted");
            edges.push_back(id);
            last = id;
        }
    }
    void show(U x) {
        if (saved[x])
            return;
        saved[x] = true;
        auto &r = rows[x];
        std::cout << "D\t" << r.raw << '\t' << tags[r.tag] << '\t' << r.name << '\n';
    }
    void request(const char *file) {
        std::ifstream in(file);
        string line;
        while (std::getline(in, line)) {
            check(line.size() >= 3 && line[1] == '\t', "request format");
            string n = line.substr(2);
            need[n] = 0;
            switch (line[0]) {
            case 'R':
            case 'C':
                check(root_names.size() < 62, "too many individual roots");
                seeds[n] |= bit(small(root_names.size()));
                root_names.push_back(n);
                break;
            case 'A':
            case 'K':
                seeds[n] |= bit(line[0] == 'A' ? 62 : 63);
                break;
            case 'P':
                probe_names.push_back(n);
                break;
            default:
                throw std::runtime_error("unknown request type");
            }
        }
        check(in.eof() && !root_names.empty(), "missing requests");
    }
    void load() {
        string line;
        while (std::getline(std::cin, line)) {
            View s = line;
            U x = positive(pop(s, '\t'));
            auto label = pop(s, '\t');
            auto tag = std::find(tags.begin(), tags.end(), label);
            U k = small(size_t(tag - tags.begin()));
            if (tag == tags.end())
                tags.emplace_back(label);
            string name(pop(s, '\t'));
            if (x >= dense.size())
                dense.resize(size_t(x) + 1);
            check(!dense[x], "duplicate identifier");
            U i = dense[x] = small(rows.size());
            if (auto q = need.find(name); q != need.end()) {
                check(!q->second, "ambiguous display name");
                q->second = i;
            }
            U start = small(edges.size());
            references(pop(s, '\t'));
            U split = small(edges.size());
            references(s);
            type_size += split - start;
            rows.push_back({x, k, start, split, small(edges.size()), std::move(name)});
        }
        check(std::cin.eof() && rows.size() > 1, "input error");
        vis.resize(rows.size());
        saved.resize(rows.size());
        cone.resize(rows.size());
        for (U i = 1; i < rows.size(); ++i) {
            auto &r = rows[i];
            for (U j = r.begin; j < r.end; ++j) {
                U &y = edges[j];
                if (y >= dense.size() || !dense[y]) {
                    std::cerr << "dangling " << r.raw << " -> " << y << '\n';
                    throw std::runtime_error("incomplete export");
                }
                y = dense[y];
                forward += y > i;
                self += y == i;
            }
        }
        dense.clear();
        dense.shrink_to_fit();
        for (auto &n : root_names)
            root_ids.push_back(need.at(n));
        for (auto &n : probe_names)
            if (auto i = need.at(n)) {
                cone[i] = 3;
                show(i);
                std::cout << "P\t" << rows[i].raw << '\n';
            }
        std::vector<string> absent;
        for (auto &[n, i] : need)
            if (!i)
                absent.push_back(n);
        std::sort(absent.begin(), absent.end());
        for (const auto &n : absent)
            std::cout << "X\t" << n << '\n';
        for (auto &[n, mask] : seeds)
            if (U i = need.at(n)) {
                auto &r = rows[i];
                vis[i].value |= mask;
                vis[i].type |= mask;
                for (U j = r.begin; j < r.middle; ++j)
                    vis[edges[j]].from_type |= mask;
                for (U j = r.middle; j < r.end; ++j)
                    vis[edges[j]].from_value |= mask;
            }
    }

    void mark() {
        // The usual order has dependencies first. Iterate to a fixed point
        // even in the presence of forward references and recursive cycles.
        bool changed;
        U rounds = 0;
        do {
            changed = false;
            ++rounds;
            for (U i = small(rows.size()) - 1; i; --i) {
                if (!vis[i].any())
                    continue;
                auto &r = rows[i];
                for (U j = r.begin; j < r.end; ++j) {
                    U y = edges[j];
                    if (vis[y].send(vis[i], j >= r.middle) && y > i)
                        changed = true;
                }
            }
        } while (changed);
        // The path search can ignore all nodes which reach no requested probe.
        U passes = 0;
        do {
            changed = false;
            ++passes;
            for (U i = 1; i < rows.size(); ++i) {
                auto &r = rows[i];
                for (U j = r.begin; j < r.end && cone[i] != 3; ++j) {
                    U y = edges[j];
                    auto a = cone[i];
                    cone[i] |= cone[y] & (j >= r.middle ? 3 : 1);
                    if (a != cone[i] && forward)
                        changed = true;
                }
            }
        } while (changed);
        std::cout << "G\t" << rows.size() - 1 << '\t' << type_size << '\t'
                  << edges.size() - type_size << '\t' << forward << '\t' << self << '\t' << rounds
                  << '\t' << passes << '\n';
    }

    void counts() {
        std::map<string, uint64_t> tag_count;
        std::unordered_map<Mask, U> groups[5];
        for (U i = 1; i < rows.size(); ++i) {
            auto &r = rows[i];
            const auto &v = vis[i];
            ++tag_count[tags[r.tag]];
            if (tags[r.tag] == "axiom") {
                show(i);
                std::cout << "Z\t" << r.raw << '\n';
            }
            ++groups[0][v.value];
            ++groups[1][v.type];
            ++groups[2][v.from_value];
            ++groups[3][v.from_type];
            ++groups[4][v.any()];
        }
        for (auto &[name, n] : tag_count)
            std::cout << "C\t" << name << '\t' << n << '\n';
        for (U k = 0; k < 5; ++k)
            for (auto [mask, count] : std::map<Mask, U>(groups[k].begin(), groups[k].end()))
                std::cout << "F\t" << k << '\t' << mask << '\t' << count << '\n';
        for (U k = 0; k < root_ids.size(); ++k)
            if (U i = root_ids[k]) {
                show(i);
                auto &r = rows[i];
                std::cout << "R\t" << k << '\t' << r.raw << '\t' << r.middle - r.begin << '\t'
                          << r.end - r.middle << '\n';
                for (U j = r.begin; j < r.end; ++j) {
                    U y = edges[j];
                    show(y);
                    std::cout << "I\t" << k << '\t' << (j < r.middle ? 't' : 'v') << '\t'
                              << rows[y].raw << '\n';
                }
            }
    }

    void paths() {
        std::vector<U> parent(rows.size()), Q, chain;
        std::vector<char> via(rows.size());
        for (U k = 0; k < root_ids.size(); ++k)
            if (U root = root_ids[k])
                for (char mode : {'v', 'a', 't'}) {
                    bool body = mode == 'v';
                    // A virtual initial node allows a cycle to return to the
                    // root after the first-edge restriction has been satisfied.
                    constexpr U initial = std::numeric_limits<U>::max();
                    Q.push_back(initial);
                    for (size_t z = 0; z < Q.size(); ++z) {
                        U i = Q[z];
                        auto &r = rows[i == initial ? root : i];
                        U a = body || (i == initial && mode == 'a') ? r.middle : r.begin;
                        U b = i == initial && mode == 't' ? r.middle : r.end;
                        for (U j = a; j < b; ++j) {
                            U y = edges[j];
                            if (!(cone[y] & (body ? 2 : 1)) || parent[y])
                                continue;
                            parent[y] = i;
                            via[y] = j < r.middle ? 't' : 'v';
                            Q.push_back(y);
                        }
                    }
                    for (const auto &n : probe_names) {
                        U i = need.at(n);
                        if (!i || root == i)
                            continue;
                        const auto &v = vis[i];
                        Mask reached = mode == 'v'   ? v.value
                                       : mode == 'a' ? v.from_value
                                                     : v.from_type;
                        if (!(reached & bit(k)))
                            continue;
                        check(parent[i], "unexplained path");
                        for (U x = i; x != initial; x = parent[x]) {
                            show(x);
                            chain.push_back(x);
                        }
                        std::cout << "W\t" << k << '\t' << mode << '\t' << rows[i].raw;
                        for (auto j = chain.rbegin(); j != chain.rend(); ++j)
                            std::cout << '\t' << via[*j] << rows[*j].raw;
                        std::cout << '\n';
                        chain.clear();
                    }
                    for (U x : Q)
                        if (x != initial)
                            parent[x] = 0;
                    Q.clear();
                }
        for (U i = 1; i < rows.size(); ++i)
            if (saved[i]) {
                const auto &v = vis[i];
                std::cout << "M\t" << rows[i].raw << '\t' << v.value << '\t' << v.type << '\t'
                          << v.from_value << '\t' << v.from_type << '\t' << v.any() << '\n';
            }
    }

  public:
    // The exported mutual inductive record consists of one or more types,
    // zero or more ctors, and one or more recs. Keep each such record and
    // all quotient primitives whole. prune.cpp verifies indivisibility
    // directly against the JSON, including the precise record boundaries.
    std::vector<U> packages() const {
        std::vector<U> group(rows.size());
        U first = 0, q = 0;
        auto classify = [&](U i) -> const string & { return tags[rows[i].tag]; };
        auto join = [&](U a, U b) { std::swap(group[a], group[b]); };
        bool rec = false;
        for (U i = 1; i < rows.size(); ++i) {
            auto &k = classify(i);
            group[i] = i;
            if (k == "types") {
                if (!first || rec)
                    first = i;
                rec = false;
            } else if (k == "ctors" || k == "recs") {
                check(first && (k == "recs" || !rec), "group order");
                rec = k == "recs";
            } else {
                check(!first || rec, "missing recursor");
                first = 0;
            }
            if (first && first != i)
                join(first, i);
            if (k == "quot") {
                if (q)
                    join(q, i);
                q = i;
            }
        }
        check(!first || rec, "truncated inductive");
        return group;
    }

    // Freeze a small set of call sites. Bits 56..61 describe reachability
    // starting at a frozen site and stopping at the next one. Lower bits
    // start at requested roots. Bits 62,63 still denote the two batches.
    // The three columns follow values, arbitrary term edges and whole
    // declaration packages, respectively. All edges have unit capacity here
    // in the sense that their multiplicities are immaterial.
    void contexts(const char *file) {
        request(file);
        check(root_names.size() <= 56 && !probe_names.empty() &&
              probe_names.size() <= 6, "context mask overflow");
        load();
        for (auto &[n, i] : need)
            check(i, "missing context");
        auto group = packages();
        constexpr Mask internal = (bit(62) - 1) ^ (bit(56) - 1);
        using Reach = std::array<Mask, 3>;
        std::vector<Reach> masks(rows.size());
        for (U i = 1; i < rows.size(); ++i)
            masks[i].fill(vis[i].value);
        for (U k = 0; k < probe_names.size(); ++k) {
            U i = need.at(probe_names[k]);
            check(tags[rows[i].tag] == "thm", "only cut at theorems");
            check(!(masks[i][0] & internal), "duplicate context");
            saved[i] = k + 1;
            for (auto &a : masks[i])
                a |= bit(56 + k);
        }
        bool again;
        do {
            again = false;
            for (U i = small(rows.size()) - 1; i; --i) {
                auto src = masks[i];
                if (!src[2])
                    continue;
                if (saved[i])
                    src.fill(bit(55 + saved[i]));
                auto &r = rows[i];
                for (U j = r.begin; j < r.end; ++j) {
                    U y = edges[j];
                    auto &dst = masks[y];
                    auto was = dst;
                    if (j >= r.middle)
                        dst[0] |= src[0];
                    dst[1] |= src[1];
                    dst[2] |= src[2];
                    if (y > i && dst != was)
                        again = true;
                }
                U y = group[i];
                if (y != i) {
                    auto &dst = masks[y][2];
                    if (y > i && (src[2] & ~dst))
                        again = true;
                    dst |= src[2];
                }
            }
        } while (again);
        std::array<std::unordered_map<Mask, U>, 3> other;
        for (U i = 1; i < rows.size(); ++i) {
            auto &r = rows[i];
            auto &a = masks[i];
            check(!(a[0] & ~a[1]) && !(a[1] & ~a[2]), "reach nesting");
            if (a[2] & internal)
                std::cout << "W\t" << r.name << '\t' << tags[r.tag] << '\t'
                          << a[0] << '\t' << a[1] << '\t' << a[2] << '\n';
            else
                for (U j = 0; j < 3; ++j)
                    ++other[j][a[j]];
        }
        for (U j = 0; j < 3; ++j)
            for (auto &[u, n] : std::map<Mask, U>(other[j].begin(), other[j].end()))
                std::cout << "H\t" << j << '\t' << u << '\t' << n << '\n';
    }

    void pick(const char *file) {
        request(file);
        check(probe_names.empty(), "probes in selection");
        load();
        for (auto &[n, i] : need)
            check(i, "missing selection");
        auto group = packages();
        std::vector<U> queue;
        auto include = [&](U i) {
            if (!saved[i]) {
                saved[i] = 1;
                queue.push_back(i);
            }
        };
        for (U i = 1; i < rows.size(); ++i)
            if (vis[i].value || vis[i].type)
                include(i);
        for (size_t z = 0; z < queue.size(); ++z) {
            auto i = queue[z];
            include(group[i]);
            auto &r = rows[i];
            for (U j = r.begin; j < r.end; ++j)
                include(edges[j]);
        }
        for (U i = 1; i < rows.size(); ++i)
            if (saved[i]) {
                auto &r = rows[i];
                std::cout << r.raw << '\t' << tags[r.tag] << '\t' << r.name << '\n';
                if (tags[r.tag] == "axiom")
                    std::cerr << "axiom: " << r.name << '\n';
            }
        std::cerr << queue.size() << " constants selected from " << rows.size() - 1 << '\n';
    }

    // Emit exactly the portion of the value graph on paths from some
    // requested root to some probe. Keep the two endpoint sets even when
    // a particular endpoint is disconnected. No deletion here is a proof
    // transformation.
    void routes(const char *file) {
        request(file);
        load();
        mark();
        for (auto i : root_ids) {
            check(i, "missing root");
            show(i);
            std::cout << "S\t" << rows[i].raw << '\n';
        }
        auto in_scope = [&](U i) { return vis[i].value && (cone[i] & 2); };
        for (U i = 1; i < rows.size(); ++i)
            if (in_scope(i)) {
                show(i);
                auto &r = rows[i];
                std::cout << "V\t" << r.raw;
                for (U j = r.middle; j < r.end; ++j)
                    if (in_scope(edges[j]))
                        std::cout << '\t' << rows[edges[j]].raw;
                std::cout << '\n';
            }
    }

    void run(const char *file) {
        request(file);
        load();
        mark();
        counts();
        paths();
    }
};

int main(int argc, char **argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout.exceptions(std::ios_base::badbit | std::ios_base::failbit);
    try {
        if (argc == 3 && View(argv[1]) == "--pick")
            Graph{}.pick(argv[2]);
        else if (argc == 3 && View(argv[1]) == "--contexts")
            Graph{}.contexts(argv[2]);
        else if (argc == 3 && View(argv[1]) == "--routes")
            Graph{}.routes(argv[2]);
        else {
            check(argc == 2, "usage: reach [--pick|--routes|--contexts] requests.tsv < terms.tsv");
            Graph{}.run(argv[1]);
        }
    } catch (const std::exception &e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
