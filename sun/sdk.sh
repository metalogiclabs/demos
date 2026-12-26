set -eu
cd ../b
git apply ../sun/Sun.patch
d=src/fswAlgorithms/attGuidance/sunSafePoint
cmp <(sed -e '${/^$/d;}' "$d/sunSafePoint.c") <(sed -e '${/^$/d;}' ../sun/repaired/sunSafePoint.c)
git add -N docs/source/Support/bsk*Snippets/sunSafePoint-minimum.rst
git diff --check
cd ../sun
cmake -S sdk -B sdkbuild -DCMAKE_BUILD_TYPE=Release
cmake --build sdkbuild -j3
ls sdkbuild/pkg
sed 's/from Basilisk.fswAlgorithms import sunSafePoint/import sunSafePoint/' ../b/$d/_UnitTest/test_sunSafePoint.py > test_sdk.py
echo 'import pytest
@pytest.fixture
def show_plots():
    return False' > conftest.py
PYTHONPATH=sdkbuild/pkg python -m pytest -q test_sdk.py
