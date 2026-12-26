set -eu
case "$1" in
qemux86-64) arch=x86_64; cc=gcc; pkg=qemu-system-x86; machine="-machine q35 -cpu IvyBridge"; kernel=bzImage; console=ttyS0; disk="-drive file=root.img,format=raw,if=ide"; root=sda;;
qemuarm64) arch=aarch64; cc=aarch64-linux-gnu-gcc; pkg="qemu-system-arm gcc-aarch64-linux-gnu libc6-dev-arm64-cross"; machine="-machine virt -cpu cortex-a57"; kernel=Image; console=ttyAMA0; disk="-drive file=root.img,format=raw,if=none,id=d -device virtio-blk-pci,drive=d"; root=vda;;
qemuriscv64) arch=riscv64; cc=riscv64-linux-gnu-gcc; pkg="qemu-system-misc gcc-riscv64-linux-gnu libc6-dev-riscv64-cross opensbi"; machine="-machine virt"; kernel=Image; console=ttyS0; disk="-drive file=root.img,format=raw,if=none,id=d -device virtio-blk-device,drive=d"; root=vda;;
esac
sudo apt-get -o Acquire::Retries=2 update -qq
sudo apt-get install -y --no-install-recommends $pkg
unzip -p guest.zip '*.rootfs.ext4' > root.img
unzip guest.zip "$kernel"
unzip -j candidate.zip '*/copilot.c' '*/copilot.h' '*/copilot_types.h'
$cc --version
for mode in fast off; do
  $cc -static -O2 -ffp-contract=$mode probe.c copilot.c -lm -o probe-$mode
  $cc -O2 -ffp-contract=$mode -shared -Wl,-Bsymbolic -fPIC probe.c copilot.c binding.c -lm -o $mode.so
done
$cc -O2 -DEXPLICIT -shared -Wl,-Bsymbolic -fPIC probe.c copilot.c binding.c -lm -o explicit.so
$cc -O2 -shared -fPIC probe.c copilot.c binding.c -lm -o default.so
python3 oracle.py
chmod +x guest.sh
for f in guest.sh probe-fast probe-off fast.so off.so default.so explicit.so replay.py cases.txt; do
  debugfs -w -R "write $f /$f" root.img
done
timeout 150 qemu-system-$arch $machine $disk -m 1024 -nic none -display none -serial stdio -no-reboot -kernel "$kernel" -append "root=/dev/$root rw console=$console init=/guest.sh panic=1 loglevel=5" > serial.log 2>&1 || true
tail -110 serial.log
grep -q '^ROS_PASS' serial.log
test "$(grep -c '^COUNT 116 ' serial.log)" = 2
! grep -q PROBE_FAILED serial.log
! grep -q CYCLONE_FAILED serial.log
