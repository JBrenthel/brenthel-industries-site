#!/bin/bash
# Read-only server audit: changes nothing, prints key NAMES only (never values).
# Run: bash /srv/brenthel-industries/tools/server-audit.sh   (pauses after each part: press Enter)
p(){ echo; read -r -p "---- end of part $1. Press Enter for the next part ----" _; clear; }
clear; echo "=== 1/5 HOST + SERVICES ==="; hostname; . /etc/os-release; echo "$PRETTY_NAME, up $(uptime -p)"
echo "-- running services (enabled at boot?)"
for u in $(systemctl list-units --type=service --state=running --no-legend | awk '{print $1}'); do printf '%-40s %s\n' "$u" "$(systemctl is-enabled "$u" 2>/dev/null)"; done
echo "-- failed units:"; systemctl --failed --no-legend --no-pager | head -5
echo "-- docker: $(command -v docker >/dev/null && docker ps -q | wc -l || echo none)  pm2: $(command -v pm2 >/dev/null && echo yes || echo none)  cron: $(crontab -l 2>/dev/null | grep -vc '^#')"
p 1
echo "=== 2/5 TIMERS + SSL ==="; systemctl list-timers --all --no-pager --no-legend | awk '{print $(NF-1), $NF}' | head -15
for f in /etc/letsencrypt/live/*/cert.pem; do [ -f "$f" ] && echo "CERT $(basename "$(dirname "$f")") expires $(openssl x509 -enddate -noout -in "$f" | cut -d= -f2)"; done
for f in $(grep -rhoE 'ssl_certificate +[^;]+' /etc/nginx 2>/dev/null | awk '{print $2}' | sort -u); do [ -f "$f" ] && echo "NGINX CERT $f expires $(openssl x509 -enddate -noout -in "$f" 2>/dev/null | cut -d= -f2)"; done
echo "certbot: $(command -v certbot >/dev/null && echo installed || echo none), certbot.timer: $(systemctl is-active certbot.timer 2>/dev/null)"
echo "nginx server_name: $(grep -RhoE 'server_name[^;]*' /etc/nginx/sites-enabled /etc/nginx/conf.d 2>/dev/null | sort -u | tr '\n' ' ')"
echo "ssh.socket: $(systemctl is-enabled ssh.socket 2>/dev/null)/$(systemctl is-active ssh.socket 2>/dev/null), keys-only drop-in: $([ -f /etc/ssh/sshd_config.d/10-brenthel-keys-only.conf ] && echo present || echo MISSING), authorized keys: $(grep -c '^ssh-' /root/.ssh/authorized_keys 2>/dev/null || echo 0)"
echo "sshd: $(sshd -T 2>/dev/null | grep -E '^(permitrootlogin|passwordauthentication) ' | tr '\n' ' ')"
p 2
echo "=== 3/5 CLAUDE + CREDENTIAL NAMES (values hidden) ==="
echo "claude CLI: $(command -v claude || echo none)"; ls /root/.claude/.credentials.json /home/*/.claude/.credentials.json 2>/dev/null
env | grep -oE '^(ANTHROPIC_API_KEY|CLAUDE_CODE_OAUTH_TOKEN)=' || echo "no Claude key in environment"
find / -xdev \( -name '.env*' -o -name '*.env' -o -name 'credentials*.json' -o -name 'token*.json' -o -name 'service-account*.json' \) -not -path '*/node_modules/*' -not -path '/usr/*' -not -path '/snap/*' 2>/dev/null | head -20 | while read f; do
  echo "$f ($(date -r "$f" +%F)): $(grep -oE '^[A-Za-z_][A-Za-z0-9_]*=' "$f" 2>/dev/null | sed 's/=$//' | tr '\n' ' ')"; done
echo "(no lines above = no credential files found)"
p 3
echo "=== 4/5 BACKUPS + MONITORING ==="
systemctl list-timers --all --no-pager | grep -iE 'backup|restic|borg|rsync' || echo "no backup job on the server itself"
systemctl list-units --no-legend | grep -iE 'monit|netdata|exporter|uptime|healthcheck' || echo "no monitoring agent"
echo "site-sync.timer: $(systemctl is-active site-sync.timer) / boot: $(systemctl is-enabled site-sync.timer)"; head -3 /srv/brenthel-industries/server-status.txt 2>/dev/null
p 4
echo "=== 5/5 DISK, MEMORY, UPDATES ==="; df -h / | tail -1; free -h | head -2
echo "packages to update: $(apt list --upgradable 2>/dev/null | grep -c /), security: $(apt list --upgradable 2>/dev/null | grep -ci security)"
echo "unattended-upgrades: $(systemctl is-enabled unattended-upgrades 2>/dev/null)  reboot needed: $([ -f /var/run/reboot-required ] && echo YES || echo no)"
echo; echo "==== AUDIT DONE (nothing was changed) ===="
