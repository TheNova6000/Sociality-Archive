// search <articles.tsv>
// File: one article per line: date <tab> title <tab> excerpt.   Article ids are line numbers, from 0.
// Then each input line is one search: how many <tab> from <tab> to <tab> query.   Each answer is one line of JSON.
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>

#include "engine.hpp"

static std::vector<std::string> split(const std::string& line, size_t parts) {
    std::vector<std::string> out;
    size_t start = 0;
    while (out.size() + 1 < parts) {
        size_t tab = line.find('\t', start);
        if (tab == std::string::npos) break;
        out.push_back(line.substr(start, tab - start));
        start = tab + 1;
    }
    out.push_back(line.substr(start));
    if (!out.back().empty() && out.back().back() == '\r') out.back().pop_back();
    out.resize(parts);
    return out;
}

static std::string answer(const Engine& engine, const std::string& line) {
    try {
        auto f = split(line, 4);
        int k = std::stoi(f[0]);
        if (k < 1 || k > 1000) throw std::runtime_error("ask for 1 to 1000 results");
        auto r = engine.search(f[3], static_cast<size_t>(k), f[1], f[2]);
        std::ostringstream out;
        out << "{\"total\":" << r.total << ",\"hits\":[";
        for (size_t i = 0; i < r.best.size(); i++) {
            char score[40];
            std::snprintf(score, sizeof score, "%.9f", r.best[i].score);
            out << (i ? "," : "") << "[" << r.best[i].id << "," << score << "]";
        }
        out << "]}";
        return out.str();
    } catch (const std::logic_error&) {  // stoi could not read the number
        return "{\"error\":\"ask for 1 to 1000 results\"}";
    } catch (const std::runtime_error& e) {  // our own messages: they contain no double quotes or backslashes
        return std::string("{\"error\":\"") + e.what() + "\"}";
    }
}

int main(int argc, char** argv) {
    std::ifstream file(argc > 1 ? argv[1] : "");
    if (!file) {
        std::cerr << "usage: search articles.tsv\n";
        return 1;
    }
    Engine engine;
    std::string line;
    while (std::getline(file, line)) {
        auto f = split(line, 3);
        engine.add(f[0], f[1], f[2]);
    }
    std::cerr << "ready: " << engine.size() << " articles\n";
    while (std::getline(std::cin, line)) std::cout << answer(engine, line) << std::endl;  // endl: send it now
}
