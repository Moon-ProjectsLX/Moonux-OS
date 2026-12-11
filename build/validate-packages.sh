#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.."
failed=0
declare -A seen
for file in system/packages/base.txt system/packages/desktop.txt system/packages/gaming.txt; do
    echo
    echo "=== $file ==="
    while IFS= read -r pkg || [[ -n "$pkg" ]]; do
        pkg="${pkg%%#*}"
        pkg="${pkg//[[:space:]]/}"
        [[ -z "$pkg" ]] && continue
        if [[ ${seen[$pkg]+yes} ]]; then echo "DUPLICATE: $pkg"; continue; fi
        seen[$pkg]=1
        name="$pkg"; arch="x86_64 noarch"
        if [[ "$pkg" == *.i686 ]]; then name="${pkg%.i686}"; arch="i686"; fi
        results="$(dnf -q repoquery --available --qf "%{name}.%{arch}\n" "$name" 2>/dev/null || true)"
        found=0
        for a in $arch; do
            if grep -Fxq "$name.$a" <<< "$results"; then found=1; fi
        done
        if (( found )); then echo "OK: $pkg"; else echo "MISSING: $pkg"; failed=1; fi
    done < "$file"
done
echo
if (( failed )); then echo "Missing packages remain."; exit 1; fi
echo "All manifest packages validated."
