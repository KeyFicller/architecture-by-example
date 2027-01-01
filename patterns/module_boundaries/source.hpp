#pragma once
#include <functional>
#include <string>
#include <vector>

namespace driver {
// Supply the native driver here. Chunks arrive in order.
using Fetch = std::function<std::vector<std::string>(const std::string&)>;
}
