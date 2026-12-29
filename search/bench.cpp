// Experiment 008, speed. bench <articles.tsv> <queries.txt>
#include <chrono>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>

#include "engine.hpp"

template <class F>
static double ms(F work, int repeats = 5) {  // best of 5
    double best = 1e18;
    for (int i = 0; i < repeats; i++) {
        auto start = std::chrono::steady_clock::now();
        work();
        std::chrono::duration<double, std::milli> took = std::chrono::steady_clock::now() - start;
        best = std::min(best, took.count());
    }
    return best;
}

static Ids originalAnd(const Ids& a, const Ids& b) {  // copied from the original program
    Ids result;
    for (int id : a)
        if (std::find(b.begin(), b.end(), id) != b.end()) result.push_back(id);
    return result;
}

static const char* same(bool yes) { return yes ? ", same answer: yes\n" : ", same answer: NO\n"; }

int main(int argc, char** argv) {
    if (argc < 3) return 1;
    std::mt19937 random(1);
    Ids a, b, x, y;
    for (int i = 0; i < 40000; i++) {
        if (random() % 2) a.push_back(i);
        if (random() % 2) b.push_back(i);
    }
    double slow = ms([&] { x = originalAnd(a, b); }), fast = ms([&] { y = both(a, b); });
    std::cout << "AND, lists of " << a.size() << " and " << b.size() << ": original " << slow << " ms, two pointers "
              << fast << " ms, " << slow / fast << " times faster" << same(x == y);

    std::vector<Hit> hits, h1, h2;
    for (int i = 0; i < 100000; i++) hits.push_back({double(random()), i});
    double sorting = ms([&] { h1 = hits; std::sort(h1.begin(), h1.end(), better); h1.resize(10); });
    double heaping = ms([&] { TopK t(10); for (auto& h : hits) t.add(h); h2 = t.sorted(); });
    bool equal = h1.size() == h2.size();
    for (size_t i = 0; equal && i < h1.size(); i++) equal = h1[i].id == h2[i].id;
    std::cout << "best 10 of 100000: sort " << sorting << " ms, heap " << heaping << " ms" << same(equal);

    struct Row { std::string date, title, excerpt; };
    std::vector<Row> rows;
    std::ifstream file(argv[1]);
    for (std::string line; std::getline(file, line);) {
        std::istringstream in(line);
        Row r;
        std::getline(in, r.date, '\t');
        std::getline(in, r.title, '\t');
        std::getline(in, r.excerpt);
        rows.push_back(r);
    }
    if (rows.empty()) return 1;
    Engine e;
    std::vector<std::string> dates;
    double build = ms([&] {
        for (size_t i = 0; i < 100000; i++) {
            const Row& r = rows[i % rows.size()];
            e.add(r.date, r.title, r.excerpt);
            dates.push_back(r.date);
        }
    }, 1);
    std::cout << "index of " << e.size() << " articles built in " << build << " ms, date tree height " << e.treeHeight() << "\n";

    DateTree tree;
    for (size_t i = 0; i < dates.size(); i++) if (!dates[i].empty()) tree.add(dates[i], int(i));
    Ids r1, r2;
    const std::string from = "2026-12-20T06:00", to = "2026-12-20T07:00";
    double scan = ms([&] {
        r1.clear();
        for (size_t i = 0; i < dates.size(); i++)
            if (!dates[i].empty() && dates[i] >= from && dates[i] <= to) r1.push_back(int(i));
    });
    double walk = ms([&] { r2 = tree.range(from, to); });
    std::cout << "one hour of dates, " << r1.size() << " articles: check all " << scan << " ms, tree " << walk << " ms" << same(r1 == r2);

    std::vector<double> times;
    std::ifstream queries(argv[2]);
    for (std::string q; std::getline(queries, q);) times.push_back(ms([&] { e.search(q); }, 1));
    if (times.empty()) return 1;
    std::sort(times.begin(), times.end());
    std::cout << times.size() << " queries on " << e.size() << " articles: median " << times[times.size() / 2]
              << " ms, 95% under " << times[times.size() * 95 / 100] << " ms, slowest " << times.back() << " ms\n";
}
