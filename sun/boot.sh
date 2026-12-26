set -eu
case "$1" in
qemux86-64) arch=x86_64; cc=gcc; pkg=qemu-system-x86; machine="-machine q35 -cpu IvyBridge"; kernel=bzImage; console=ttyS0; disk="-drive file=root.img,format=raw,if=ide"; root=sda;;
qemuarm64) arch=aarch64; cc=aarch64-linux-gnu-gcc; pkg="qemu-system-arm g++-aarch64-linux-gnu libc6-dev-arm64-cross"; machine="-machine virt -cpu cortex-a57"; kernel=Image; console=ttyAMA0; disk="-drive file=root.img,format=raw,if=none,id=d -device virtio-blk-pci,drive=d"; root=vda;;
qemuriscv64) arch=riscv64; cc=riscv64-linux-gnu-gcc; pkg="qemu-system-misc g++-riscv64-linux-gnu libc6-dev-riscv64-cross opensbi"; machine="-machine virt"; kernel=Image; console=ttyS0; disk="-drive file=root.img,format=raw,if=none,id=d -device virtio-blk-device,drive=d"; root=vda;;
esac
sudo apt-get -o Acquire::Retries=2 update -qq
sudo apt-get install -y --no-install-recommends $pkg
unzip -p guest.zip '*.rootfs.ext4' > root.img
unzip guest.zip "$kernel"
python3 prepare.py
cmp original/sunSafePoint.c ../b/src/fswAlgorithms/attGuidance/sunSafePoint/sunSafePoint.c
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER="$cc" -DCMAKE_CXX_COMPILER="${cc%gcc}g++"
cmake --build build --parallel 3 --verbose
python3 corpus.py > inputs
chmod +x guest.sh
for f in guest.sh inputs build/original build/repaired; do
  debugfs -w -R "write $f /${f##*/}" root.img
done
timeout 150 qemu-system-$arch $machine $disk -m 1024 -nic none -display none -serial stdio -no-reboot -kernel "$kernel" -append "root=/dev/$root rw console=$console init=/guest.sh panic=1 loglevel=1" > serial.log 2>&1 || true
tail -4 serial.log
python3 analyze.py
