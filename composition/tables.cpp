// Exhaust the labeled operations on three symbols independently of the Python solver.
// Build with g++ -std=c++17 -O3 composition/tables.cpp -o /tmp/tables
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <stdexcept>
#include <string_view>
#include <unordered_map>
#include <vector>

using Word = uint32_t;
using Tensor = std::array<Word, 3>; // three cyclic unfoldings
using Key = std::array<int, 2>;
enum Rule { Weight, Gram, Mass, Moments };
const char *names[] = {"weight", "weight,-gram", "mass", "mass,squares"};

Tensor add(Tensor x, Tensor y) { return {x[0] ^ y[0], x[1] ^ y[1], x[2] ^ y[2]}; }

Tensor term(int a, int b, int c) {
    Tensor t{};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            for (int k = 0; k < 3; k++)
                if ((a >> i) & (b >> j) & (c >> k) & 1) {
                    t[0] |= 1u << (9 * i + 3 * j + k);
                    t[1] |= 1u << (9 * j + 3 * k + i);
                    t[2] |= 1u << (9 * k + 3 * i + j);
                }
    return t;
}

int rank3(Word z, int width) {
    Word rows[3]{};
    int rank = 0;
    for (int i = 0; i < 3; i++, z >>= width) {
        Word x = z & ((1u << width) - 1);
        for (int j = 0; j < rank; j++)
            x = std::min(x, x ^ rows[j]);
        if (x)
            rows[rank++] = x;
    }
    return rank;
}

// Build the exact shells of distances 0..3, then test 1+3 and 2+3.
// Stop loudly if any target lies beyond this independently checked range.
struct Distance {
    std::vector<unsigned char> dist;
    std::vector<Word> terms, pairs;
    explicit Distance(const std::vector<Tensor> &atoms) : dist(1u << 27, 4) {
        dist[0] = 0;
        for (auto g : atoms) {
            dist[g[0]] = 1;
            terms.push_back(g[0]);
        }
        for (auto a : terms)
            for (auto b : terms)
                if (a < b && dist[a ^ b] > 2) {
                    dist[a ^ b] = 2;
                    pairs.push_back(a ^ b);
                }
        for (auto a : pairs)
            for (auto b : terms)
                if (dist[a ^ b] > 3)
                    dist[a ^ b] = 3;
    }
    int operator()(Word t) const {
        if (dist[t] < 4)
            return dist[t];
        for (auto a : terms)
            if (dist[t ^ a] == 3)
                return 4;
        for (auto a : pairs)
            if (dist[t ^ a] == 3)
                return 5;
        throw std::runtime_error("unclassified target");
    }
};

struct Outcome {
    bool first, every;
    int pick = -1;
};

struct Greedy {
    const std::vector<Tensor> &atoms;
    Rule rule;
    std::unordered_map<Word, Outcome> cache;
    int ranks[512];
    Greedy(const std::vector<Tensor> &atoms, Rule rule) : atoms(atoms), rule(rule) {
        for (int i = 0; i < 512; i++)
            ranks[i] = rank3(i, 3);
    }

    Key score(Tensor t) const {
        Key key{};
        if (rule == Weight || rule == Gram)
            key[0] = __builtin_popcount(t[0]);
        if (rule == Weight)
            return key;
        for (Word z : t) {
            Word sums[8]{};
            for (int i = 0; i < 3; i++, z >>= 9) {
                Word v = z & 511;
                if (rule == Gram) {
                    sums[1 << i] = v;
                    for (int j = 0; j <= i; j++) {
                        int overlap = __builtin_popcount(v & sums[1 << j]);
                        key[1] -= (i == j ? 1 : 2) * overlap * overlap;
                    }
                } else {
                    for (int j = 0; j < (1 << i); j++) {
                        sums[j + (1 << i)] = v ^ sums[j];
                        int r = ranks[sums[j + (1 << i)]];
                        key[0] += r;
                        if (rule == Moments)
                            key[1] += r * r;
                    }
                }
            }
        }
        return key;
    }

    Outcome run(Tensor t, int budget) {
        if (!budget || !t[0])
            return {!t[0], !t[0]};
        Word id = (t[0] << 3) | budget;
        auto found = cache.find(id);
        if (found != cache.end())
            return found->second;
        Key best{1000, 0};
        std::vector<Tensor> tied;
        int pick = -1;
        for (size_t j = 0; j < atoms.size(); ++j) {
            auto child = add(t, atoms[j]);
            if (budget <= 3 && std::any_of(child.begin(), child.end(), [budget](Word z) {
                    return rank3(z, 9) >= budget;
                }))
                continue;
            Key current = score(child);
            if (current < best) {
                tied.clear();
                best = current;
                pick = static_cast<int>(j);
            }
            if (current == best)
                tied.push_back(child);
        }
        Outcome result{false, !tied.empty(), pick};
        for (size_t i = 0; i < tied.size(); i++) {
            auto child = run(tied[i], budget - 1);
            if (!i)
                result.first = child.first;
            result.every &= child.every;
            if (!result.every)
                break;
        }
        return cache[id] = result;
    }
};

int main(int argc, char **argv) {
    std::vector<Tensor> atoms, targets;
    for (int a = 1; a < 8; a++)
        for (int b = 1; b < 8; b++)
            for (int c = 1; c < 8; c++)
                atoms.push_back(term(a, b, c));
    std::vector<int> budgets;
    int histogram[6]{};
    Distance distance(atoms);
    for (int u = 0; u < 19683; u++) {
        Tensor t{};
        int f = u;
        for (int i = 0; i < 3; i++)
            for (int j = 0; j < 3; j++, f /= 3)
                t = add(t, term(1 << i, 1 << j, 1 << (f % 3)));
        targets.push_back(t);
        int k = distance(t[0]);
        budgets.push_back(k);
        histogram[k]++;
    }
    if (argc == 2 && std::string_view(argv[1]) == "--mass-paths") {
        Greedy search(atoms, Mass);
        for (size_t i = 0; i < targets.size(); ++i) {
            Tensor t = targets[i];
            std::printf("%u", t[0]);
            for (int k = budgets[i]; k > 0; --k) {
                auto result = search.run(t, k);
                if (!result.first || result.pick < 0)
                    throw std::runtime_error("missing minimum path");
                std::printf(" %d", result.pick);
                t = add(t, atoms[result.pick]);
            }
            if (t[0])
                throw std::runtime_error("nonzero residual");
            std::puts("");
        }
        return 0;
    }
    if (argc != 1)
        throw std::invalid_argument("expected no arguments or --mass-paths");
    for (int i = 1; i <= 5; i++)
        std::printf("rank %d  %d\n", i, histogram[i]);
    for (Rule rule : {Weight, Gram, Mass, Moments}) {
        Greedy search(atoms, rule);
        int first = 0, every = 0;
        for (size_t i = 0; i < targets.size(); i++) {
            auto result = search.run(targets[i], budgets[i]);
            first += result.first;
            every += result.every;
        }
        std::printf("%s  first %d  every %d\n", names[rule], first, every);
    }
}
