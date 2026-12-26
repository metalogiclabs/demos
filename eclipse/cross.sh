set -euxo pipefail
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends g++-riscv64-linux-gnu libc6-dev-riscv64-cross qemu-user
cd b
pip install -q -r requirements_dev.txt -r requirements.txt
conan profile detect
cat > ../rv <<'END'
include(default)
[settings]
arch=riscv64
compiler.version=13
[conf]
tools.build:compiler_executables={"c":"riscv64-linux-gnu-gcc","cpp":"riscv64-linux-gnu-g++"}
[buildenv]
CC=riscv64-linux-gnu-gcc
CXX=riscv64-linux-gnu-g++
AR=riscv64-linux-gnu-ar
RANLIB=riscv64-linux-gnu-ranlib
END
conan build . -pr:h ../rv -pr:b default --build=missing -o '&:opNav=False' -o '&:vizInterface=False' -o '&:buildProject=False' -o '&:generator=Ninja'
cmake --build dist3 --target help | head -100 || true
