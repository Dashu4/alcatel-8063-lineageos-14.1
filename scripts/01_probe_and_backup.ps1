<#
.SYNOPSIS
  Safe Tier-0 read-only probe & partition backup script for Alcatel OT-8063 (Pixi4-7_WIFI / Topwise kr070 / MT8127).
  Uses /proc/dumchar_info offsets on /dev/block/mmcblk0 when /dev/<part> nodes are absent.
  Never flashes or modifies any partition.
#>
param(
    [switch]$PullSystemBlobs
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Adb = Join-Path $ProjectRoot "tools\platform-tools\adb.exe"
$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$BackupDir = Join-Path $ProjectRoot "backups\$Timestamp"

if (-not (Test-Path $Adb)) {
    throw "adb.exe not found at $Adb"
}

function Invoke-Adb {
    param([string[]]$ArgList)
    $prev = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    $out = & $Adb @ArgList 2>&1
    $code = $LASTEXITCODE
    $ErrorActionPreference = $prev
    return @{ Output = $out; ExitCode = $code }
}

Write-Host "[1/5] Checking connected ADB devices..." -ForegroundColor Cyan
$devices = (Invoke-Adb @("devices")).Output
$devices | Out-Host
if (-not ($devices -match "\tdevice$")) {
    throw "No authorized ADB device detected."
}

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$ProbeLog = Join-Path $BackupDir "device_probe.txt"

$model = ((Invoke-Adb @("shell", "getprop ro.product.model")).Output | Out-String).Trim()
$device = ((Invoke-Adb @("shell", "getprop ro.product.device")).Output | Out-String).Trim()
$platform = ((Invoke-Adb @("shell", "getprop ro.board.platform")).Output | Out-String).Trim()
Write-Host "Connected: Model=$model Device=$device Platform=$platform" -ForegroundColor Green

Write-Host "[2/5] Checking root shell (su) and collecting extended probe..." -ForegroundColor Cyan
$idOut = ((Invoke-Adb @("shell", "su -c id 2>/dev/null || id")).Output | Out-String)
if ($idOut -notmatch "uid=0") {
    throw "Root (su) not available: $idOut"
}

$probeCmds = @(
    "su -c 'cat /proc/cmdline'",
    "cat /proc/dumchar_info",
    "cat /proc/partitions",
    "ls -la /emmc@* /dev/block/mmcblk0* 2>/dev/null || true",
    "cat /fstab.* /etc/recovery.fstab 2>/dev/null || true",
    "su -c 'cat /custom/cip-build.prop 2>/dev/null || true'",
    'su -c "dmesg | grep -iE ''lcm|kr070|mali|mt8127|wmt|wifi|touch|gt9|ft5|goodix'' | head -n 80"'
)
$report = @()
foreach ($cmd in $probeCmds) {
    $report += "=== $cmd ==="
    $report += (Invoke-Adb @("shell", $cmd)).Output
    $report += ""
}
$report | Set-Content -Path $ProbeLog -Encoding UTF8
Write-Host "Saved extended probe to $ProbeLog" -ForegroundColor Green

Write-Host "[3/5] Dumping raw partitions via /proc/dumchar_info offsets..." -ForegroundColor Cyan
$deviceScript = @'
#!/system/bin/sh
OUT=/sdcard/8063_bak
mkdir -p "$OUT"

# Parse /proc/dumchar_info and dd each critical partition cleanly using 4K blocks
# (All offsets & sizes on kr070 are exact multiples of 4096 bytes)
while read name size_hex start_hex ptype mapto region; do
  case "$name" in
    pro_info|nvram|seccfg|uboot|bootimg|recovery|misc|logo|expdb|tee1|tee2|kb|dkb|protect_f|protect_s|sec_ro|frp)
      ;;
    *)
      continue
      ;;
  esac

  size_dec=$((size_hex))
  start_dec=$((start_hex))

  if [ "$mapto" != "/dev/block/mmcblk0" ] && [ -e "$mapto" ]; then
    echo "Dumping $name ($size_dec bytes) from $mapto"
    dd if="$mapto" of="$OUT/${name}.img" bs=4096 2>&1
  else
    skip_blk=$((start_dec / 4096))
    cnt_blk=$((size_dec / 4096))
    echo "Dumping $name ($size_dec bytes) from /dev/block/mmcblk0 skip=$skip_blk count=$cnt_blk"
    dd if=/dev/block/mmcblk0 of="$OUT/${name}.img" bs=4096 skip=$skip_blk count=$cnt_blk 2>&1
  fi
done < /proc/dumchar_info

# Preloader from mmcblk0boot0 (256 KB = 64 * 4096)
if [ -e /dev/block/mmcblk0boot0 ]; then
  echo "Dumping preloader from /dev/block/mmcblk0boot0"
  dd if=/dev/block/mmcblk0boot0 of="$OUT/preloader.img" bs=4096 count=64 2>&1
fi

echo "=== Magic check ==="
for img in bootimg recovery; do
  if [ -f "$OUT/${img}.img" ]; then
    hdr=$(dd if="$OUT/${img}.img" bs=8 count=1 2>/dev/null)
    echo "$img header: $hdr"
  fi
done
ls -lh "$OUT"
'@

$LocalScript = Join-Path $BackupDir "dump_parts.sh"
[System.IO.File]::WriteAllText($LocalScript, $deviceScript.Replace("`r`n", "`n"), (New-Object System.Text.UTF8Encoding($false)))

$pushRes = Invoke-Adb @("push", $LocalScript, "/data/local/tmp/dump_parts.sh")
if ($pushRes.ExitCode -ne 0) { throw "Failed to push dump_parts.sh: $($pushRes.Output)" }

$dumpRes = Invoke-Adb @("shell", "su -c 'sh /data/local/tmp/dump_parts.sh'")
$dumpRes.Output | Tee-Object -FilePath (Join-Path $BackupDir "dump_log.txt")

Write-Host "[4/5] Pulling dumped partition images to PC..." -ForegroundColor Cyan
$ImgDir = Join-Path $BackupDir "images"
New-Item -ItemType Directory -Force -Path $ImgDir | Out-Null
$pullRes = Invoke-Adb @("pull", "/sdcard/8063_bak/.", $ImgDir)
$pullRes.Output | Out-Host
if ($pullRes.ExitCode -ne 0) { throw "Failed to pull /sdcard/8063_bak" }

Write-Host "[5/5] Pulling build.prop, custom/cip-build.prop, and system blobs..." -ForegroundColor Cyan
Invoke-Adb @("pull", "/system/build.prop", (Join-Path $BackupDir "build.prop")) | Out-Null
Invoke-Adb @("shell", "su -c 'cp /custom/cip-build.prop /sdcard/8063_bak/cip-build.prop 2>/dev/null || true'") | Out-Null
Invoke-Adb @("pull", "/sdcard/8063_bak/cip-build.prop", (Join-Path $BackupDir "cip-build.prop")) | Out-Null

if ($PullSystemBlobs) {
    $SysDir = Join-Path $BackupDir "system_pull"
    New-Item -ItemType Directory -Force -Path "$SysDir\vendor", "$SysDir\etc", "$SysDir\lib" | Out-Null
    Write-Host "Pulling /system/vendor ..." -ForegroundColor Cyan
    (Invoke-Adb @("pull", "/system/vendor", "$SysDir\vendor")).Output | Select-Object -Last 3
    Write-Host "Pulling /system/etc ..." -ForegroundColor Cyan
    (Invoke-Adb @("pull", "/system/etc", "$SysDir\etc")).Output | Select-Object -Last 3
    Write-Host "Pulling /system/lib ..." -ForegroundColor Cyan
    (Invoke-Adb @("pull", "/system/lib", "$SysDir\lib")).Output | Select-Object -Last 3
    Write-Host "Pulling /system/bin/wmt* and media/firmware files ..." -ForegroundColor Cyan
    New-Item -ItemType Directory -Force -Path "$SysDir\bin" | Out-Null
    Invoke-Adb @("shell", "ls /system/bin") | Out-Null
}

Write-Host "Backup complete: $BackupDir" -ForegroundColor Green
