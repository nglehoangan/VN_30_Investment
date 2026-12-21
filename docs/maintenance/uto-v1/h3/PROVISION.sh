#!/bin/sh
# Run as UID 501 from the repository only after explicit H3-Q1 approval.
# Use the independently authenticated command bytes. Never run this script as root.
set -eu
PATH=/usr/bin:/bin:/usr/sbin:/sbin
export PATH
test "$(id -u)" = 501
test "$(sw_vers -buildVersion)" = 26B131
test "$(uname -m)" = arm64
test "$(ioreg -rd1 -c IOPlatformExpertDevice | grep IOPlatformUUID | cut -d'"' -f4 | tr -d '\n' | shasum -a 256 | cut -d' ' -f1)" = 24d4e794dfbeab7268c417b00e0e2ffd63a6c0985424c903d592ed9d209c58a4
D='/Library/Application Support/VN30/H3-Q1'
for p in /Library '/Library/Application Support' '/Library/Application Support/VN30'
do
    test "$(stat -f '%u:%Lp' "$p")" = 0:755
    test -d "$p" && test ! -L "$p" || exit 1
    test "$(ls -lde "$p" | wc -l | tr -d ' ')" = 1
done
test ! -e "$D"
test ! -L "$D"
sudo /bin/mkdir -m 700 "$D"
sudo /usr/sbin/chown root:wheel "$D"
for file in launcher probe
do
    case "$file" in
        launcher) hash=d794bc0d8f45669ffc474d12e4e3d91c2db74571165238e660fff8a67db1f0fc ;;
        probe) hash=142d3f4c38bdea84f2f92d076dd95d9da86dac2da3056b820740d37e80fc39ba ;;
    esac
    # Open the source as the operator. Only raw bytes enter the new root directory.
    sudo /usr/bin/tee "$D/$file" < "outputs/h3-q1/$file" > /dev/null
    sudo /usr/sbin/chown root:wheel "$D/$file"
    sudo /bin/chmod 400 "$D/$file"
    test "$(sudo /usr/bin/shasum -a 256 "$D/$file" | cut -d' ' -f1)" = "$hash"
    sudo /bin/chmod 555 "$D/$file"
done
sudo /bin/chmod 555 "$D"
for p in "$D" "$D/launcher" "$D/probe"
do
    test "$(stat -f '%u:%g:%Lp' "$p")" = 0:0:555
    test "$(ls -lde "$p" | wc -l | tr -d ' ')" = 1
done
/usr/bin/codesign --verify --strict "$D/probe"
/usr/bin/codesign --verify --strict "$D/launcher"
/usr/bin/env -i PATH=/usr/bin:/bin LC_ALL=C "$D/launcher"
