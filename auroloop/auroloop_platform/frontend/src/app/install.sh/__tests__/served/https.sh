#!/bin/sh
# Auroloop's one command for a Mac or a Linux computer, as the Auroloop at
# https://auroloop.example.com serves it:
#
#     curl -fsSL https://auroloop.example.com/install.sh | sh
#
# It installs Auroloop on this computer and connects the computer to that
# Auroloop, the one this text came from. The install is that Auroloop's
# installer (/local-pc/install.sh there), which connects a computer to no
# Auroloop it was not handed the addresses of: this fetches it, and hands it
# the two below.
#
# What follows "sh -s --" is handed on to the installer. With "install-only"
# it installs and connects nothing. With an address of your own
# (--platform-url, --platform-oauth-url) it is handed yours in place of the
# one below, and where you give only one of the two, the other is still this
# Auroloop's.
#
# A deployment writes this text from its own settings
# (auroloop_platform/frontend/src/app/install.sh/). Nothing of the request
# that fetched it is in it.

# One block: a shell reads all of it before it runs any of it, so a download
# that was cut short runs nothing.
{
    set -eu

    origin='https://auroloop.example.com'
    installer='https://auroloop.example.com/local-pc/install.sh'
    platform_url='https://api.auroloop.example.com'
    oauth_url='https://auroloop.example.com/auth'
    # The installer's last line, as it is written there.
    # shellcheck disable=SC2016
    ends_with='main "$@"'

    fail() {
        printf '\nAuroloop install failed: %s\n' "$*" >&2
        exit 1
    }

    # What the person said themselves stands: an install and no more, or an
    # address of an Auroloop. Each of the two addresses they did not give is
    # this Auroloop's, so the installer is always handed both: an address left
    # out would be the program's own choice of one, which is the hosted
    # Auroloop's and may be neither theirs nor this one.
    install_only=no
    their_platform_url=no
    their_oauth_url=no
    for word in "$@"; do
        case "$word" in
            install-only) install_only=yes ;;
            --platform-url | --platform-url=*) their_platform_url=yes ;;
            --platform-oauth-url | --platform-oauth-url=*) their_oauth_url=yes ;;
        esac
    done
    if [ "$install_only" = no ]; then
        [ "$their_platform_url" = yes ] || set -- "$@" --platform-url "$platform_url"
        [ "$their_oauth_url" = yes ] || set -- "$@" --platform-oauth-url "$oauth_url"
    fi

    folder=${TMPDIR:-/tmp}
    work=$(mktemp -d "$folder/auroloop-install.XXXXXX") ||
        fail "could not create a working folder in $folder. Check its permissions and that the disk is not full, then run the command again."
    trap 'rm -rf "$work"' EXIT
    trap 'exit 129' HUP
    trap 'exit 130' INT
    trap 'exit 143' TERM

    # To a file, and run only once all of it is there.
    fetched=$work/install.sh
    if command -v curl >/dev/null 2>&1; then
        curl --proto '=https' --tlsv1.2 -fsSL --connect-timeout 30 --speed-limit 1 --speed-time 60 -o "$fetched" "$installer" || rm -f "$fetched"
    elif command -v wget >/dev/null 2>&1; then
        # Held as curl is: no redirect is followed. The deployment serves the
        # installer itself, so none is needed, and one could lead to plain
        # HTTP, where what arrives is anybody's to change before it is run.
        # A wget that can't be told so (BusyBox's follows every redirect, and
        # has no option for it) is not used: nothing checks what was fetched
        # but its last line.
        if wget --help 2>&1 | grep -e '--max-redirect' >/dev/null; then
            wget -q --max-redirect=0 --connect-timeout=30 --read-timeout=60 --tries=3 -O "$fetched" "$installer" || rm -f "$fetched"
        else
            fail "this computer has no curl, and the wget it has can't be kept from following a redirect. Install curl and run the command again."
        fi
    else
        fail "this computer has neither curl nor wget to download with. Install one of them and run the command again."
    fi
    if [ ! -s "$fetched" ] || [ "$(tail -n 1 "$fetched")" != "$ends_with" ]; then
        fail "could not download $installer. Check that this computer can reach $origin, then run the command again."
    fi

    status=0
    sh "$fetched" "$@" </dev/null || status=$?
    if [ "$status" = 0 ] && [ "$install_only" = yes ]; then
        printf '%s\n' 'To connect this computer to Auroloop, run the command again without "install-only".'
    fi
    exit "$status"
}
