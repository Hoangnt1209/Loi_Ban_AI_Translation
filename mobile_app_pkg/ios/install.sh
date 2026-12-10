#!/usr/bin/env bash
# Cài Lời Bản lên mọi iPhone đang cắm dây vào máy Mac này (dựng, ký, đăng ký máy, cài).
# Dùng cả cho lần cài đầu và để gia hạn sau 7 ngày.
#
# usage: ./install.sh   (xem README.md, mục "Cài thêm cho iPhone khác")
#   TEAM=ABCDE12345 ./install.sh     chỉ định Team ID (mặc định: tự tìm)
#   BUNDLE_ID=vn.ten.loiban ./install.sh   đổi mã app nếu Xcode báo trùng
#
# Trước đó (một lần trên Mac): ./setup.sh, và đăng nhập Apple ID trong Xcode → Settings → Accounts.
# Trên mỗi iPhone mới, người cầm máy tự làm: Tin cậy máy tính, bật Chế độ nhà phát triển,
# và sau khi cài: Cài đặt → Cài đặt chung → Quản lý VPN & thiết bị → Tin cậy.
set -euo pipefail
cd "$(dirname "$0")"

die() { echo "✗ $*" >&2; exit 1; }
[ -d vendor ] && [ -d models ] || die "Chưa có vendor/ và models/. Chạy ./setup.sh <LoiBan.apk> trước."

# --- Team ID: biến TEAM, hoặc team đã chọn trong Xcode, hoặc tài khoản trong Xcode, hoặc chứng chỉ Apple Development
find_team() {
  local t
  t=$(sed -n 's/.*DEVELOPMENT_TEAM = \([A-Z0-9]\{10\}\);.*/\1/p' LoiBan.xcodeproj/project.pbxproj | head -1)
  [ -n "$t" ] && { echo "$t"; return; }
  t=$(defaults read com.apple.dt.Xcode IDEProvisioningTeamByIdentifier 2>/dev/null | sed -n 's/.*teamID = \([A-Z0-9]\{10\}\);.*/\1/p' | head -1)
  [ -n "$t" ] && { echo "$t"; return; }
  t=$(defaults read com.apple.dt.Xcode IDEProvisioningTeams 2>/dev/null | sed -n 's/.*teamID = \([A-Z0-9]\{10\}\);.*/\1/p' | head -1)
  [ -n "$t" ] && { echo "$t"; return; }
  security find-certificate -a -c "Apple Development" -p 2>/dev/null | openssl x509 -noout -subject 2>/dev/null \
    | sed -n 's/.*OU *= *\([A-Z0-9]\{10\}\).*/\1/p' | head -1 || true
}
TEAM="${TEAM:-$(find_team)}"
[ -n "$TEAM" ] || die "Không tìm thấy Team ID. Mở LoiBan.xcodeproj trong Xcode, đăng nhập Apple ID (Settings → Accounts),
  chọn target LoiBan → Signing & Capabilities → Team: tên mình, rồi chạy lại. Hoặc: TEAM=<mã 10 ký tự> ./install.sh"
echo "Team ID: $TEAM"

# --- iPhone thật đang cắm dây
json=$(mktemp); trap 'rm -f "$json"' EXIT
xcrun devicectl list devices --json-output "$json" >/dev/null 2>&1 || die "Không đọc được danh sách thiết bị (cần Xcode 15 trở lên)."
devices=$(python3 -I - "$json" <<'PY'
import json, sys
for d in json.load(open(sys.argv[1]))["result"]["devices"]:
    hw, cp, dp = d.get("hardwareProperties", {}), d.get("connectionProperties", {}), d.get("deviceProperties", {})
    if hw.get("platform") != "iOS" or hw.get("reality") != "physical" or cp.get("transportType") != "wired":
        continue
    fields = [d["identifier"], hw.get("udid"), cp.get("pairingState"), dp.get("developerModeStatus"), dp.get("name")]
    print("\t".join(str(f or "-").replace("\t", " ") for f in fields))  # "-": bash read collapses empty tab fields
PY
)
[ -n "$devices" ] || die "Không thấy iPhone nào cắm dây. Cắm dây, mở khoá máy và bấm Tin cậy, rồi chạy lại."

extra=()
[ -n "${BUNDLE_ID:-}" ] && extra+=("PRODUCT_BUNDLE_IDENTIFIER=$BUNDLE_ID")
app=build/dd/Build/Products/Release-iphoneos/LoiBan.app
ok=0; fail=0

while IFS=$'\t' read -r id udid pairing devmode name; do
  echo; echo "=== $name ($udid)"
  if [ "$pairing" != "paired" ]; then
    echo "✗ Máy chưa tin cậy máy tính này: mở khoá iPhone, bấm Tin cậy, rồi chạy lại."; fail=$((fail+1)); continue
  fi
  if [ "$devmode" = "disabled" ]; then
    echo "✗ Chưa bật Chế độ nhà phát triển: Cài đặt → Quyền riêng tư & Bảo mật → Chế độ nhà phát triển."; fail=$((fail+1)); continue
  fi

  echo "→ Dựng và ký app (lần đầu mất vài phút)..."
  log=build/install-$udid.log; mkdir -p build
  if ! xcodebuild -project LoiBan.xcodeproj -scheme LoiBan -configuration Release \
        -destination "id=$udid" -derivedDataPath build/dd \
        -allowProvisioningUpdates -allowProvisioningDeviceRegistration \
        DEVELOPMENT_TEAM="$TEAM" CODE_SIGN_STYLE=Automatic ${extra[@]+"${extra[@]}"} build >"$log" 2>&1; then
    grep -E "error:" "$log" | sort -u | head -5
    grep -q "maximum number\|limit" "$log" && echo "  Apple ID miễn phí đã chạm giới hạn trong tuần: chờ vài ngày hoặc dùng Apple ID khác (TEAM=...)."
    grep -q "not available\|cannot be registered\|bundle identifier" "$log" && echo "  Nếu báo trùng mã app: BUNDLE_ID=vn.<tên-bạn>.loiban ./install.sh"
    echo "✗ Dựng app lỗi, xem đầy đủ: $log"; fail=$((fail+1)); continue
  fi

  echo "→ Cài lên máy..."
  if ! xcrun devicectl device install app --device "$id" "$app" >"$log" 2>&1; then
    tail -5 "$log"; echo "✗ Cài lỗi, xem: $log"; fail=$((fail+1)); continue
  fi
  echo "✓ Đã cài. Lần đầu trên máy này: Cài đặt → Cài đặt chung → Quản lý VPN & thiết bị → chọn Apple ID → Tin cậy."
  echo "  App chạy được 7 ngày; hết hạn thì cắm dây và chạy lại ./install.sh."
  ok=$((ok+1))
done <<< "$devices"

echo; echo "Xong: $ok máy cài được, $fail máy lỗi."
[ "$fail" -eq 0 ]
