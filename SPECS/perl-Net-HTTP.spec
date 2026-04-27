# RU: Поддержка IPv6 (IO::Socket::IP вместо IO::Socket).
# EN: IPv6 support (IO::Socket::IP instead of IO::Socket).
%bcond_without ipv6

# RU: Поддержка TLS/SSL (IO::Socket::SSL).
# EN: TLS/SSL support (IO::Socket::SSL).
%bcond_without ssl

# RU: Сетевые тесты требуют Интернет — по умолчанию отключены.
# EN: Network tests require Internet access — disabled by default.
%bcond_with network_test

Name:           perl-Net-HTTP
Version:        6.24
Release:        1%{?dist}

Summary:        Low-level HTTP connection (client)
Summary(ru):    Низкоуровневое HTTP-соединение (клиент)
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Net-HTTP
Source0:        https://cpan.metacpan.org/authors/id/O/OA/OALDERS/Net-HTTP-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(Getopt::Long)
BuildRequires:  perl(strict)
BuildRequires:  perl(warnings)

BuildRequires:  perl(base)
BuildRequires:  perl(Carp)
BuildRequires:  perl(Compress::Raw::Zlib)
BuildRequires:  perl(IO::Uncompress::Gunzip)
BuildRequires:  perl(Symbol)
BuildRequires:  perl(URI)

# RU: Предпочитаем IO::Socket::IP (IPv6), но оставляем возможность выключить.
# EN: Prefer IO::Socket::IP (IPv6), but keep the option to disable it.
%if %{with ipv6}
BuildRequires:  perl(IO::Socket::IP)
%else
BuildRequires:  perl(IO::Socket)
%endif

# RU: TLS/SSL — опционально, включено по умолчанию.
# EN: TLS/SSL is optional and enabled by default.
%if %{with ssl}
BuildRequires:  perl(IO::Socket::SSL) >= 2.012
%endif

BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(IO::Select)
BuildRequires:  perl(IO::Socket::INET)
BuildRequires:  perl(Socket)
BuildRequires:  perl(Test::More)

Requires:       perl(Compress::Raw::Zlib)
Requires:       perl(IO::Uncompress::Gunzip)
Requires:       perl(Symbol)
Requires:       perl(URI)

%if %{with ipv6}
Requires:       perl(IO::Socket::IP)
%else
Requires:       perl(IO::Socket)
%endif

%if %{with ssl}
Requires:       perl(IO::Socket::SSL) >= 2.012
%endif

# RU: Совместимость с libwww-perl (как у апстрима).
# EN: Compatibility with libwww-perl (as in upstream packaging).
Conflicts:      perl-libwww-perl < 6

%description
The Net::HTTP class is a low-level HTTP client. An instance of Net::HTTP
represents a connection to an HTTP server. The class supports HTTP/1.0 and
HTTP/1.1.

%description -l ru
Net::HTTP — низкоуровневый HTTP-клиент. Экземпляр Net::HTTP представляет
соединение с HTTP-сервером. Поддерживаются HTTP/1.0 и HTTP/1.1.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
BuildArch:      noarch

Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness

# RU: Сетевые тесты требуют Интернет; по умолчанию они отключены.
# EN: Network tests require Internet access; they are disabled by default.
%if %{with network_test}
%if %{with ssl}
Requires:       perl(IO::Socket::SSL) >= 2.012
%endif
%endif

%description -n %{name}-tests
Tests shipped with %{name}. Run them using "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Набор тестов из %{name}. Запуск: "%{_libexecdir}/%{name}/test".

%prep
%autosetup -n Net-HTTP-%{version}

# RU: Выкидываем live-тесты, если сетевые тесты запрещены.
# EN: Drop live tests when network tests are disabled.
%if %{without network_test}
rm -f t/live*.t
perl -i -ne 'print $_ unless m{^t/live.*\.t}' MANIFEST
%endif

# RU: Помогаем генераторам зависимостей распознать Perl-скрипты.
# EN: Help dependency generators recognize Perl scripts.
for F in t/*.t; do
    perl -i -MConfig -pe 'print qq{$Config{startperl}\n} if $. == 1 && !s{\A#!.*\bperl}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1

%{make_build}

%install
%{make_install}

# -------------------- Install tests separately --------------------
mkdir -p %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}

cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/sh
set -e
cd %{_libexecdir}/%{name} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

%perl_process_packlist
%perl_gen_filelist
%{_fixperms} -c %{buildroot}

%check
export HARNESS_OPTIONS=j$(perl -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
make test

%files -f %{name}.files
%license LICENSE
%doc Changes CONTRIBUTORS README.md

%files tests
%{_libexecdir}/%{name}

%changelog
* Mon Jan 19 2026 NiceOS Team <niceos@ncsgp.ru> - 6.24-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
