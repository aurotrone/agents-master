#!/bin/sh
# The Auroloop at http://192.168.1.20:3000 gives no command that connects a computer: it is
# reached over plain HTTP, and is not on the computer the command is run on.
{
    printf '\nAuroloop install failed: %s\n' 'This Auroloop deployment is reached over plain HTTP, which the Local PC executor refuses unless Auroloop runs on that same computer. Serve it over HTTPS to connect a computer.' >&2
    exit 1
}
