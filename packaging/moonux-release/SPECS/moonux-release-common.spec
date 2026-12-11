Name:           moonux-release-common
Version:        0.1
Release:        1%{?dist}
Summary:        MOONUX OS release configuration and identity
License:        MIT
BuildArch:      noarch
Source0:        fedora-release
Source1:        system-release-cpe
Source2:        macros.dist
Source3:        issue
Source4:        issue.net
Source5:        20-fedora-defaults.conf
Source6:        FEDORA-LICENSE
Source7:        Fedora-Legal-README.txt
Source8:        moonux.swidtag

Provides:       fedora-release-common = 45-14
Provides:       config(fedora-release-common) = 45-14
Provides:       rpm_macro(dist)
Provides:       rpm_macro(dist_bug_report_url)
Provides:       rpm_macro(dist_debuginfod_url)
Provides:       rpm_macro(dist_home_url)
Provides:       rpm_macro(dist_name)
Provides:       rpm_macro(dist_purl_namespace)
Provides:       rpm_macro(dist_vendor)
Provides:       rpm_macro(distcore)
Provides:       rpm_macro(fc45)
Provides:       rpm_macro(fedora)
Obsoletes:      fedora-release-common <= 45-14

Requires:       moonux-release-identity = 0.1-1%{?dist}
Requires:       fedora-release-identity = 45-14
Requires:       fedora-release-variant = 45-14
Requires:       fedora-repos(45)
Requires:       redhat-systemd-presets

%description
Provides MOONUX OS release branding, release metadata, and distribution
configuration. Maintains compatibility with Fedora 45 package infrastructure.
MOONUX OS is developed by Moon-ProjectsLX.

%prep
cp %{SOURCE0} fedora-release
cp %{SOURCE1} system-release-cpe
cp %{SOURCE2} macros.dist
cp %{SOURCE3} issue
cp %{SOURCE4} issue.net
cp %{SOURCE5} dnf-defaults.conf
cp %{SOURCE6} FEDORA-LICENSE
cp %{SOURCE7} Fedora-Legal-README.txt
cp %{SOURCE8} moonux.swidtag

%build

%install
mkdir -p %{buildroot}/etc
mkdir -p %{buildroot}/etc/issue.d
mkdir -p %{buildroot}/etc/swid/swidtags.d
mkdir -p %{buildroot}/usr/lib/rpm/macros.d
mkdir -p %{buildroot}/usr/lib/swidtag/moon-projectslx
mkdir -p %{buildroot}/usr/share/dnf5/libdnf.conf.d

install -m 0644 fedora-release %{buildroot}/usr/lib/fedora-release
install -m 0644 system-release-cpe %{buildroot}/usr/lib/system-release-cpe
install -m 0644 macros.dist %{buildroot}/usr/lib/rpm/macros.d/macros.dist
install -m 0644 issue %{buildroot}/usr/lib/issue
install -m 0644 issue.net %{buildroot}/usr/lib/issue.net
install -m 0644 dnf-defaults.conf %{buildroot}/usr/share/dnf5/libdnf.conf.d/20-fedora-defaults.conf
install -m 0644 moonux.swidtag %{buildroot}/usr/lib/swidtag/moon-projectslx/com.github.Moon-ProjectsLX.moonux-OS-0.1.swidtag

ln -s ../usr/lib/fedora-release %{buildroot}/etc/fedora-release
ln -s fedora-release %{buildroot}/etc/redhat-release
ln -s fedora-release %{buildroot}/etc/system-release
ln -s ../usr/lib/system-release-cpe %{buildroot}/etc/system-release-cpe
ln -s ../usr/lib/os-release %{buildroot}/etc/os-release
ln -s ../usr/lib/issue %{buildroot}/etc/issue
ln -s ../usr/lib/issue.net %{buildroot}/etc/issue.net
ln -s ../../../usr/lib/swidtag/moon-projectslx %{buildroot}/etc/swid/swidtags.d/moon-projectslx

%files
%license FEDORA-LICENSE
%doc Fedora-Legal-README.txt
%dir /etc/issue.d
%dir /etc/swid
%dir /etc/swid/swidtags.d
/etc/fedora-release
/etc/redhat-release
/etc/system-release
/etc/system-release-cpe
/etc/os-release
%config(noreplace) /etc/issue
%config(noreplace) /etc/issue.net
/etc/swid/swidtags.d/moon-projectslx
/usr/lib/fedora-release
/usr/lib/system-release-cpe
/usr/lib/issue
/usr/lib/issue.net
/usr/lib/rpm/macros.d/macros.dist
%dir /usr/lib/swidtag/moon-projectslx
/usr/lib/swidtag/moon-projectslx/com.github.Moon-ProjectsLX.moonux-OS-0.1.swidtag
/usr/share/dnf5/libdnf.conf.d/20-fedora-defaults.conf

%changelog
* Thu Dec 10 2026 Moon-ProjectsLX <maintainers@moonux.invalid> - 0.1-1
- Initial MOONUX OS release configuration package.
