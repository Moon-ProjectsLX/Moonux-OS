# MOONUX terminal installer

The installer UI is a Python application built with Textual. Editable source lives in
`installer/moonux_installer/`; the boot-time copy lives in
`installer/runtime-overlay/usr/share/moonux-installer/moonux_installer/`.

## Synchronize source into the boot overlay

From the repository root:

```bash
python3 installer/scripts/sync-runtime.py
```

This copies the Python modules, canonical package manifests, repository definitions,
and release RPMs into the runtime and ISO overlays, removes stale bytecode from the
runtime app, and sets the live installer `default.target` symlink. To check without modifying files:

```bash
python3 installer/scripts/sync-runtime.py --check
```

## Validate the source tree

```bash
installer/scripts/validate-project.sh
```

## Current implementation status

Implemented in this source snapshot:

- Textual terminal setup flow and keyboard navigation.
- GPU and block-device discovery.
- Safe filtering of disks with mounted filesystems, removable media, read-only state,
  or insufficient capacity.
- A UEFI/BIOS partition *plan* (not partition execution).
- Username/password validation and an account-creation helper for an initialized target.
- Fedora package-plan generation with gaming packages controlled by the Yes/No choice.
- A DNF installroot command builder that deliberately uses `tsflags=test`.
- systemd units for launching the terminal installer on tty1.

Not yet implemented or not yet proven end to end:

- Actual partition-table changes and partition creation.
- Filesystem formatting and Btrfs subvolume creation/mounting.
- A complete Fedora installroot transaction and repository/key staging from the live
  installer into the target.
- Applying locale, keyboard, timezone, user account, bootloader and first-boot settings
  to a real target.
- Progress reporting based on a real installation transaction.
- Successful-install completion and reboot handling.
- Full ISO build automation and VM/physical-hardware validation.

The current UI ends in a clearly labelled setup preview. It does not erase disks or
claim to have installed MOONUX. Do not publish this build as a functioning installer
until the outstanding items above are implemented and tested.

## Readiness validation

The installer can validate selected settings, account details, boot mode, and the package plan. The readiness screen reports the planned package count and gaming selection. This is validation only: it does not partition disks, format filesystems, install packages, or modify the host system. The real installation workflow remains unfinished.
