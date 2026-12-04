# Reproduction steps: transient-execution project

Use the same steps and the same filename pattern so our results are comparable.
Replace NAME with your first name everywhere. Put all output files in `results/`.

## 1. Record machine info

**Windows (PowerShell)**
```powershell
$PSDefaultParameterValues['Out-File:Encoding'] = 'utf8'
$f = "machine_info_NAME.txt"
"=== CPU ===" | Out-File $f
Get-CimInstance Win32_Processor | Select-Object Name, Manufacturer, Description, NumberOfCores, NumberOfLogicalProcessors | Format-List | Out-File $f -Append
"=== BIOS ===" | Out-File $f -Append
Get-CimInstance Win32_BIOS | Select-Object Manufacturer, SMBIOSBIOSVersion, ReleaseDate | Format-List | Out-File $f -Append
"=== OS ===" | Out-File $f -Append
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber | Format-List | Out-File $f -Append
"=== Microcode ===" | Out-File $f -Append
reg query HKLM\HARDWARE\DESCRIPTION\System\CentralProcessor\0 /v "Update Revision" | Out-File $f -Append
```
The microcode value is little-endian (5E000000 means 0x5E).

**Linux**
```bash
{ lscpu; echo; uname -a; echo; grep -m1 microcode /proc/cpuinfo; } > machine_info_NAME.txt
```

## 2. Record vulnerability and mitigation status

**Windows (admin PowerShell)**
```powershell
Install-Module SpeculationControl      # first time only
Get-SpeculationControlSettings *> speculation_NAME.txt
Get-SpeculationControlSettings | Format-List | Out-File speculation_NAME_props.txt
```

**Linux**
```bash
grep . /sys/devices/system/cpu/vulnerabilities/* > vulnerabilities_NAME.txt
git clone https://github.com/speed47/spectre-meltdown-checker
sudo ./spectre-meltdown-checker/spectre-meltdown-checker.sh | tee checker_NAME.txt
```

Note: WSL does not show your real CPU's state. Do not use WSL output for this step.

## 3. Look up your CPU in the vendor table

Intel: https://www.intel.com/content/www/us/en/developer/topic-technology/software-security-guidance/processors-affected-consolidated-product-cpu-model.html

- Find your row using family, model, and stepping from step 1. Windows reports
  them as "Family 6 Model 167 Stepping 1"; convert the model to hex (167 = 0xA7).
- Check the tabs 2025-2026, 2022-2024, and 2018-2021.
- Screenshot or copy your row, and note the date you accessed it.
- Compare Intel's mitigation entries against your step 2 output, and compare
  your running microcode against the listed "MCU Update" version.
- Write down any mismatch as an observation. Do not decide who is right yet.

AMD users: use AMD's own security bulletins and note the source and date.

## 4. Spectre proof of concept (Linux, or WSL on Windows)

On WSL, work in your Linux home folder, NOT /mnt/c (git fails there).
```bash
sudo apt update && sudo apt install -y build-essential git
cd ~ && git clone https://github.com/crozone/SpectrePoC && cd SpectrePoC
make
```

The cache-hit threshold varies by CPU, so sweep it first:
```bash
for t in 10 15 20 25 30 40 50 60 80 100 150; do
  echo "=== threshold $t ===" >> spectre_sweep_will.txt
  taskset -c 2 ./spectre.out $t >> spectre_sweep_will.txt
done
```

Then repeat with each software mitigation built in (same threshold, same core):
```bash
make clean && CFLAGS=-DINTEL_MITIGATION make
for t in 50 70 90 110 130 150 180 220; do
  taskset -c 2 ./spectre.out $t > spectre_sweep_will_intel_t${t}.txt
  echo "=== threshold $t ===" >> spectre_sweep_will_intel.txt
  cat spectre_sweep_will_intel_t${t}.txt >> spectre_sweep_will_intel.txt
done
rm spectre_sweep_will_intel_t*.txt

make clean && CFLAGS=-DLINUX_KERNEL_MITIGATION make
for t in 50 70 90 110 130 150 180 220; do
  taskset -c 2 ./spectre.out $t > spectre_sweep_will_kernel_t${t}.txt
  echo "=== threshold $t ===" >> spectre_sweep_will_kernel.txt
  cat spectre_sweep_will_kernel_t${t}.txt >> spectre_sweep_will_kernel.txt
done
rm spectre_sweep_will_kernel_t*.txt
make clean && make
```
Run each configuration 2-3 times. Timing in a VM is noisy. Report what you
actually got, including failures.

## 5. Mitigation on/off benchmarks (Linux machines only)

TBD: test list and exact Phoronix Test Suite commands, to be agreed as a group.
Do not toggle mitigations on a machine you cannot reboot into a normal state.
mitigations=off leaves the machine exposed; turn it back on afterward.

## 6. Submit

Commit your files in `results/` with your name in each filename. Include the
PoC commit hash (printed at the top of spectre.out's output) and the date.
