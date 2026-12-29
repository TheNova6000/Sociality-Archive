#!/usr/bin/env bash
# Run ON THE ORACLE SERVER, once, after unpacking the bundle in your home folder:
#   tar -xzf oracle-bundle.tar.gz && bash sociality/deploy/setup.sh
# Works on Ubuntu (apt) and Oracle Linux (dnf). Needs sudo for packages and the service.
set -euo pipefail
HOME_DIR="$HOME/sociality"
# Python 3.9 or newer is enough. Install only if missing: on a 1 GB machine a package update is heavy.
if ! python3 -c 'import sys, venv; assert sys.version_info >= (3, 9)' 2>/dev/null; then
  if command -v apt-get >/dev/null; then
    sudo apt-get update -y && sudo apt-get install -y python3 python3-venv
  else
    sudo dnf install -y python3 python3-pip
  fi
fi
python3 -m venv "$HOME_DIR/.venv"
"$HOME_DIR/.venv/bin/pip" install --quiet --upgrade pip
"$HOME_DIR/.venv/bin/pip" install --quiet requests beautifulsoup4
# one round now, to see it works before it runs on its own
"$HOME_DIR/.venv/bin/python" "$HOME_DIR/pipeline/collect/collect.py" | tail -5
# the service: a round every 30 minutes, restarted if it stops, started again after a reboot
SITE="$("$HOME_DIR/.venv/bin/python" -c "import site; print(site.getsitepackages()[0])")"
sed -e "s#__USER__#$USER#g" -e "s#__HOME__#$HOME_DIR#g" -e "s#__SITE__#$SITE#g" "$HOME_DIR/deploy/sociality-collector.service" \
  | sudo tee /etc/systemd/system/sociality-collector.service >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now sociality-collector
systemctl --no-pager status sociality-collector | head -5
echo "Running. Watch it with: journalctl -u sociality-collector -f"
