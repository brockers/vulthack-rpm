Name:           vulthack
Version:        3.0.0
Release:        1%{?dist}
Summary:        NetHack - Vulture's Eye and Vulture's Claw

License:        NGPL
URL:            https://github.com/brockers/vulthack
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:        %{name}.logrotate
# Only distribution policy lives here; fixes to the code belong upstream.
# Vulture's Eye (NetHack 5.0) takes its policy from make variables in %%build,
# so these patches touch only Vulture's Claw (Slash'EM).
# Build with the distribution's compiler flags
Patch0:         %{name}-optflags.patch
# System-wide install paths, bzip2 for saves, "games" as the wizard user
Patch1:         %{name}-config.patch
# Build the Slash'EM guidebook with nroff
Patch2:         %{name}-clawguide.patch
# Log to /var/log/vultures
Patch3:         %{name}-logging.patch

BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  SDL-devel
BuildRequires:  SDL_mixer-devel >= 1.2.6
BuildRequires:  SDL_image-devel
BuildRequires:  SDL_ttf-devel
BuildRequires:  SDL-static
BuildRequires:  libpng-devel
BuildRequires:  ncurses-devel
BuildRequires:  bison
BuildRequires:  flex
BuildRequires:  desktop-file-utils
BuildRequires:  groff
BuildRequires:  util-linux

# Automate finding font paths
%global fonts font(bitstreamveraserif)
BuildRequires:  fontconfig %{fonts}
Requires:       %{fonts}

Requires:       /usr/bin/bzip2
Requires:       /usr/bin/gzip
Requires:       logrotate
%if 0%{?fedora} < 43
Requires(pre):  shadow-utils
%endif
Requires(pre):  coreutils
# Same games, same file locations
Obsoletes:      nethack-vultures < 2.2.0
# NetHack 5.0 builds its own copy of Lua 5.4.8, which is linked into the game
Provides:       bundled(lua) = 5.4.8
Provides:       nethack-vultures = %{version}-%{release}

# Where Vulture's Eye lives.  NetHack 5.0 compiles these paths in, so the
# same variables go to every make in %%build and %%install.
%global eyevars HACKDIR=%{_prefix}/games/vultureseye VULTURES_LOGDIR=%{_var}/log/vultures

%description
Vulture's Eye is a mouse-driven interface for NetHack that enhances
the visuals, audio and accessibility of the game, yet retains all the
original gameplay and game features.  Vulture's Eye is based on
Falcon's Eye, but is greatly extended.  Also included is Vulture's
Claw, which is based on the Slash'Em core.

Vulture's Eye plays NetHack 5.0; Vulture's Claw plays Slash'EM 0.0.7E7F3.


%prep
%autosetup -p1
sed -i -e 's|/usr/games/lib/nethackdir|%{_prefix}/games/vultureseye|g' \
    nethack/doc/{nethack,recover}.6
sed -i -e 's|/usr/games/lib/nethackdir|%{_prefix}/games/vulturesclaw|g' \
    slashem/doc/{nethack,recover}.6 slashem/include/config.h
sed -i -e 's|/var/lib/games/nethack|%{_var}/games/vulturesclaw|' \
    slashem/include/unixconf.h


%build
# Note: no %{?_smp_mflags} in any of these: various parallel build issues.
make nethack/Makefile
make -C nethack all CCFLAGS="%{optflags}" %{eyevars} \
    VARDIR=%{_var}/games/vultureseye SHELLDIR=%{_bindir}

make slashem/Makefile
make -C slashem
make -C slashem/util recover dlb dgn_comp lev_comp YACC="bison -y"
make -C slashem/dat spec_levs quest_levs


%install
rm -rf $RPM_BUILD_ROOT

make -C nethack install CHGRP=: CHOWN=: CCFLAGS="%{optflags}" %{eyevars} \
    INSTDIR=$RPM_BUILD_ROOT%{_prefix}/games/vultureseye \
    VARDIR=$RPM_BUILD_ROOT%{_var}/games/vultureseye \
    SHELLDIR=$RPM_BUILD_ROOT%{_bindir}
make -C slashem install CHGRP=: CHOWN=: \
    GAMEDIR=$RPM_BUILD_ROOT%{_prefix}/games/vulturesclaw \
    VARDIR=$RPM_BUILD_ROOT%{_var}/games/vulturesclaw \
    SHELLDIR=$RPM_BUILD_ROOT%{_bindir}

install -dm 755 $RPM_BUILD_ROOT%{_mandir}/man6
install -pm 644 nethack/doc/nethack.6 \
    $RPM_BUILD_ROOT%{_mandir}/man6/vultureseye.6
install -pm 644 nethack/doc/recover.6 \
    $RPM_BUILD_ROOT%{_mandir}/man6/vultureseye-recover.6
install -pm 644 slashem/doc/nethack.6 \
    $RPM_BUILD_ROOT%{_mandir}/man6/vulturesclaw.6
install -pm 644 slashem/doc/recover.6 \
    $RPM_BUILD_ROOT%{_mandir}/man6/vulturesclaw-recover.6

install -dm 755 $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/48x48/apps
for i in vultureseye vulturesclaw ; do
    desktop-file-install \
        --dir=$RPM_BUILD_ROOT%{_datadir}/applications \
        --mode=644 \
        --add-category=RolePlaying \
        --remove-category=Application \
        --remove-category=3DGame \
        --remove-category=PuzzleGame \
        dist/unix/desktop/$i.desktop
    mv $RPM_BUILD_ROOT%{_prefix}/games/$i/*.png \
        $RPM_BUILD_ROOT%{_datadir}/icons/hicolor/48x48/apps/$i.png
    mv $RPM_BUILD_ROOT%{_prefix}/games/$i/recover \
        $RPM_BUILD_ROOT%{_bindir}/$i-recover
done

ln -sf $(fc-match -f "%{file}" "bitstream:vera:serif") \
    $RPM_BUILD_ROOT%{_prefix}/games/vulturesclaw/fonts
ln -sf $(fc-match -f "%{file}" "bitstream:vera:serif") \
    $RPM_BUILD_ROOT%{_prefix}/games/vultureseye/fonts

rm -r $RPM_BUILD_ROOT%{_prefix}/games/vultures*/manual

# Save quite a bit of space
/usr/bin/hardlink -cv $RPM_BUILD_ROOT%{_prefix}/games/vultures*

chmod -s $RPM_BUILD_ROOT%{_prefix}/games/vultures*/vultures* # for stripping

# Clean up
sed -i -e "s|$RPM_BUILD_ROOT||" $RPM_BUILD_ROOT%{_bindir}/vultures{eye,claw}
rm -f $RPM_BUILD_ROOT%{_prefix}/games/vultures*/*.ico

install -Dpm 644 %{SOURCE1} $RPM_BUILD_ROOT%{_sysconfdir}/logrotate.d/%{name}
install -dm 775 $RPM_BUILD_ROOT%{_var}/log/vultures/


%if 0%{?fedora} >= 43
mkdir -p $RPM_BUILD_ROOT%{_sysusersdir}
cat > $RPM_BUILD_ROOT%{_sysusersdir}/%{name}.conf <<EOF
g vultures -
EOF
%endif

%pre
%if 0%{?fedora} < 43
/usr/sbin/groupadd vultures 2> /dev/null || :
%endif
# Get dir symlinks that were there once out of the way
for dir in graphics sound music ; do
    [ -L %{_prefix}/games/vulturesclaw/$dir ] && \
        rm -f %{_prefix}/games/vulturesclaw/$dir || :
done

%files
%doc README.md nethack/README nethack/dat/license nethack/dat/history nethack/dat/*help
%doc slashem/readme.txt slashem/history.txt slashem/slamfaq.txt
%doc vultures/gamedata/manual/
%config(noreplace) %{_sysconfdir}/logrotate.d/%{name}
%{_bindir}/vultures*
%dir %{_prefix}/games/vultureseye/
%{_prefix}/games/vultureseye/config/
%{_prefix}/games/vultureseye/defaults.nh
%{_prefix}/games/vultureseye/graphics/
%{_prefix}/games/vultureseye/license
%{_prefix}/games/vultureseye/music/
%{_prefix}/games/vultureseye/nhdat
%{_prefix}/games/vultureseye/sound/
%{_prefix}/games/vultureseye/symbols
# readable by the players: the game reads it after dropping to their group
%attr(0644,root,root) %config(noreplace) %{_prefix}/games/vultureseye/sysconf
%{_prefix}/games/vultureseye/fonts/
%{_prefix}/games/vultureseye/tiles/
%attr(2755,root,vultures) %{_prefix}/games/vultureseye/vultureseye
%dir %{_prefix}/games/vulturesclaw/
%{_prefix}/games/vulturesclaw/config/
%{_prefix}/games/vulturesclaw/defaults.nh
%{_prefix}/games/vulturesclaw/graphics/
%{_prefix}/games/vulturesclaw/Guidebook.txt
%{_prefix}/games/vulturesclaw/license
%{_prefix}/games/vulturesclaw/music/
%{_prefix}/games/vulturesclaw/nh*share
%{_prefix}/games/vulturesclaw/sound/
%{_prefix}/games/vulturesclaw/fonts/
%{_prefix}/games/vulturesclaw/tiles/
%attr(2755,root,vultures) %{_prefix}/games/vulturesclaw/vulturesclaw
%{_datadir}/applications/*vultures*.desktop
%{_datadir}/icons/hicolor/48x48/apps/vultures*.png
%{_mandir}/man6/vultures*.6*
%defattr(664,root,vultures,775)
%dir %{_var}/games/vultureseye/
%config(noreplace) %{_var}/games/vultureseye/record
%config(noreplace) %{_var}/games/vultureseye/perm
%config(noreplace) %{_var}/games/vultureseye/logfile
%config(noreplace) %{_var}/games/vultureseye/xlogfile
%config(noreplace) %{_var}/games/vultureseye/livelog
%dir %{_var}/games/vultureseye/save/
%dir %{_var}/games/vulturesclaw/
%config(noreplace) %{_var}/games/vulturesclaw/record
%config(noreplace) %{_var}/games/vulturesclaw/perm
%config(noreplace) %{_var}/games/vulturesclaw/logfile
%dir %{_var}/games/vulturesclaw/save/
%dir %{_var}/log/vultures/
%if 0%{?fedora} >= 43
%{_sysusersdir}/%{name}.conf
%endif


%changelog
* Mon Dec 14 2026 Bobby Rockers <rrockers@gmail.com> - 3.0.0-1
- Vulture's Eye now plays NetHack 5.0.0 instead of NetHack 3.4.3
- Saved games and bones files from Vulture's Eye 2.x cannot be loaded
- Vulture's Claw is unchanged (Slash'EM 0.0.7E7F3)

* Mon Dec 14 2026 Bobby Rockers <rrockers@gmail.com> - 2.2.0-1
- Initial vulthack package, continuing from Fedora's nethack-vultures 2.1.2-46
- Compiler, libpng and bison fixes formerly carried as patches are now upstream
