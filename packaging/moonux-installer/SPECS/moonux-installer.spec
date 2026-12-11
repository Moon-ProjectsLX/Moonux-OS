Name:           moonux-installer
Version:        0.1
Release:        1%{?dist}
Summary:        MOONUX OS terminal installer
License:        MIT
BuildArch:      noarch
Requires:       python3
Requires:       python3-textual

%description
Textual-based terminal installer for MOONUX OS live media.

%prep

%build

%install
mkdir -p %{buildroot}/usr/share/moonux-installer
mkdir -p %{buildroot}/usr/lib/systemd/system
cp -a %{_sourcedir}/moonux_installer %{buildroot}/usr/share/moonux-installer/
cp -a %{_sourcedir}/systemd/. %{buildroot}/usr/lib/systemd/system/

%files
/usr/share/moonux-installer
/usr/lib/systemd/system/moonux-installer.service
/usr/lib/systemd/system/moonux-installer.target

%changelog
* Fri Dec 11 2026 Moon-ProjectsLX <maintainers@moonux.invalid> - 0.1-1
- Add MOONUX OS terminal installer package.
