#!/bin/bash
# Adds the Claude Code PC public key to root on this server. Run from the Hetzner web console:
#   wget raw.githubusercontent.com/JBrenthel/brenthel-industries-site/main/.claude/server/add-key.sh
#   bash add-key.sh
set -e
K=$(wget -qO- https://raw.githubusercontent.com/JBrenthel/brenthel-industries-site/main/.claude/server/claude-code.pub)
case "$K" in ssh-ed25519\ *) ;; *) echo "BAD KEY"; exit 1;; esac
A=/root/.ssh/authorized_keys
mkdir -p /root/.ssh; chmod 700 /root/.ssh; touch "$A"
grep -qxF "$K" "$A" || echo "$K" >> "$A"
chmod 600 "$A"; tail -1 "$A"; echo "KEY OK"
