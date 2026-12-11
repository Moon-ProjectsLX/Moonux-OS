Name:           moonux-release-identity
Version:        0.1
Release:        1%{?dist}
Summary:        MOONUX OS release identity
License:        MIT
BuildArch:      noarch
Source0:        os-release
Source1:        LICENSE
Provides:       fedora-release-identity = 45-14
Provides:       fedora-release-identity-basic = 45-14
Provides:       fedora-release-variant = 45-14
Obsoletes:      fedora-release-identity-basic <= 45-14

%description
Provides the operating system identity for MOONUX OS.
Maintains compatibility with Fedora 45 release package requirements.

%prep
cp %{SOURCE0} os-release
cp %{SOURCE1} LICENSE

%build

%install
mkdir -p %{buildroot}%{_prefix}/lib
install -m 0644 os-release %{buildroot}%{_prefix}/lib/os-release

%files
%license LICENSE
%{_prefix}/lib/os-release
%changelog
* Thu Dec 10 2026 MOONUX OS Team <maintainers@moonux.invalid> - 0.1-1
- Initial MOONUX OS release identity package.
