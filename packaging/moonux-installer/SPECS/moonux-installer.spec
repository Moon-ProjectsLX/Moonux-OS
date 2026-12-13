Name:           moonux-installer
Version:        0.7
Release:        1%{?dist}
Summary:        MOONUX OS terminal installer
License:        MIT
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros
Requires:       python3
Requires:       python3-textual

%description
Textual-based terminal installer for MOONUX OS live media.

%prep

%build

%install
mkdir -p %{buildroot}/usr/share/moonux-installer
mkdir -p %{buildroot}/usr/lib/systemd/system
mkdir -p %{buildroot}/usr/lib/systemd/system-preset
find %{_sourcedir}/moonux_installer -type d -name __pycache__ -prune -exec rm -rf {} +
cp -a %{_sourcedir}/moonux_installer %{buildroot}/usr/share/moonux-installer/
cp -a %{_sourcedir}/systemd/. %{buildroot}/usr/lib/systemd/system/
printf "enable moonux-installer.target\n" > %{buildroot}/usr/lib/systemd/system-preset/90-moonux-installer.preset

%post
%systemd_post moonux-installer.service

%preun
%systemd_preun moonux-installer.service

%postun
%systemd_postun_with_restart moonux-installer.service

%files
%dir /usr/share/moonux-installer
/usr/share/moonux-installer/moonux_installer/
/usr/lib/systemd/system/moonux-installer.service
/usr/lib/systemd/system/moonux-installer.target
/usr/lib/systemd/system-preset/90-moonux-installer.preset

%changelog
* Fri Dec 11 2026 Moon-ProjectsLX <maintainers@moonux.invalid> - 0.7-1
- Add MOONUX OS terminal installer package.
