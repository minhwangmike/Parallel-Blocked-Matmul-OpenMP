#pragma once
#include <cstdint>
#include <stdexcept>
#include <string>
namespace parallel {
inline constexpr const char* csv_header = "algorithm,n,seed,requested_threads,actual_threads,init_s,compute_s,io_s,total_s,result,reference,abs_error,valid";
inline std::uint64_t parse_unsigned(const std::string& text) {
    if (text.empty() || text.find_first_not_of("0123456789") != std::string::npos)
        throw std::invalid_argument("Expected unsigned integer: " + text);
    std::size_t end = 0;
    auto value = std::stoull(text, &end);
    if (end != text.size()) throw std::invalid_argument("Invalid integer");
    return value;
}
}
