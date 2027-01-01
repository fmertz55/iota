#!/bin/sh
set -eu
cd "$(dirname "$0")"
${CXX:-g++} -std=c++17 -O3 -fPIC -march=native -fcx-limited-range -fopenmp -shared shard.cpp -o shard.so
