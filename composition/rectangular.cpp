// Independent subset search for the 4-by-m-by-n cuts with m,n <= 3.
// Read dimensions and a row-major tensor word, return binary rank and count.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

struct Space {
    std::array<unsigned, 9> rows{};
    int rank = 0;

    bool insert(unsigned v) {
        while (v) {
            unsigned k = __builtin_ctz(v);
            if (!rows[k]) {
                rows[k] = v;
                ++rank;
                return true;
            }
            v ^= rows[k];
        }
        return false;
    }
};

struct Search {
    std::vector<unsigned> points;
    int budget;

    // A selected independent subset V can still work only if dim(V+W)
    // fits in the final budget. At a leaf this condition is W <= V.
    uint64_t count(size_t start, Space chosen, Space joint) const {
        if (chosen.rank == budget)
            return 1;
        uint64_t total = 0;
        size_t left = budget - chosen.rank;
        for (size_t j = start; j + left <= points.size(); ++j) {
            Space larger = joint;
            larger.insert(points[j]);
            if (larger.rank > budget)
                continue;
            Space next = chosen;
            if (next.insert(points[j]))
                total += count(j + 1, next, larger);
        }
        return total;
    }
};

int main() {
    std::array<unsigned, 3> dims;
    uint64_t t;
    while (std::cin >> dims[0] >> dims[1] >> dims[2] >> t) {
        int axis = dims[1] == 4 ? 1 : 2;
        unsigned m = dims[(axis + 1) % 3], n = dims[(axis + 2) % 3];
        if (dims[axis] != 4 || m < 1 || m > 3 || n < 1 || n > 3 || t >> (4*m*n))
            throw std::invalid_argument("unsupported tensor");
        std::array<unsigned, 4> slices{};
        for (unsigned i = 0; i < dims[0]; ++i)
            for (unsigned j = 0; j < dims[1]; ++j)
                for (unsigned k = 0; k < dims[2]; ++k, t >>= 1)
                    if (t & 1) {
                        if (axis == 1)
                            slices[j] |= 1U << (k*n+i);
                        else
                            slices[k] |= 1U << (i*n+j);
                    }
        Space target;
        for (unsigned row : slices)
            target.insert(row);
        Search test;
        for (unsigned u = 1; u < (1U << m); ++u)
            for (unsigned v = 1; v < (1U << n); ++v) {
                unsigned point = 0;
                for (unsigned i = 0; i < m; ++i)
                    if ((u >> i) & 1)
                        point |= v << (i*n);
                test.points.push_back(point);
            }
        for (test.budget = target.rank; test.budget <= int(m*n); ++test.budget) {
            uint64_t answer = test.count(0, {}, target);
            if (answer) {
                std::cout << test.budget << " " << answer << '\n';
                break;
            }
        }
    }
}
