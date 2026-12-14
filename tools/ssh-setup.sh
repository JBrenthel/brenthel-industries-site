#!/bin/bash
# Key-only SSH for root on brenthel-industries. Run from the Hetzner web console:
#   bash /srv/brenthel-industries/tools/ssh-setup.sh
# Adds the Claude Code PC public key, turns SSH on, turns password logins over SSH off.
# The Hetzner web console (password) keeps working as the backup way in.
set -e
KEYFILE=/srv/brenthel-industries/.claude/server/claude-code.pub
K=$(head -1 "$KEYFILE" | tr -d '\r')
case "$K" in ssh-ed25519\ *) ;; *) echo "BAD KEY - stopping, nothing changed"; exit 1;; esac

echo "== 1. key"
mkdir -p /root/.ssh; chmod 700 /root/.ssh
A=/root/.ssh/authorized_keys; touch "$A"
grep -qxF "$K" "$A" || echo "$K" >> "$A"
chmod 600 "$A"
echo "keys in authorized_keys: $(grep -c . "$A")"

echo "== 2. key-only settings"
ssh-keygen -A >/dev/null
cat > /etc/ssh/sshd_config.d/10-brenthel-keys-only.conf <<'EOF'
PermitRootLogin prohibit-password
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
EOF
sshd -t && echo "sshd config OK"

echo "== 3. turn SSH on"
if systemctl cat ssh.socket >/dev/null 2>&1; then
  systemctl enable --now ssh.socket
  systemctl restart ssh.socket
else
  systemctl enable --now ssh.service
  systemctl restart ssh.service
fi
sleep 2

echo "== 4. check"
echo "ssh.socket: $(systemctl is-enabled ssh.socket 2>/dev/null) / $(systemctl is-active ssh.socket 2>/dev/null)"
echo "ssh.service: $(systemctl is-enabled ssh.service 2>/dev/null) / $(systemctl is-active ssh.service 2>/dev/null)"
ss -tln | grep -q ':22 ' && echo "port 22: listening" || echo "port 22: NOT listening"
sshd -T 2>/dev/null | grep -Ei '^(permitrootlogin|passwordauthentication|pubkeyauthentication|kbdinteractiveauthentication) '
echo "==== SSH SETUP DONE ===="
