set -eu
python3 prepare.py
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 3 --verbose
python3 corpus.py > inputs
for mode in original repaired; do
  echo "BEGIN $mode"
  build/$mode < inputs
  echo "END $mode"
done > serial.log
python3 analyze.py
