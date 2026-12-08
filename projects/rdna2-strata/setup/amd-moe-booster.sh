#!/bin/bash
set -e
[ "$EUID" -ne 0 ] && echo "Run with sudo: sudo bash $0" && exit 1

REAL_USER=${SUDO_USER:-$USER}
USER_HOME=$(eval echo "~$REAL_USER")

apt-get update && apt-get install -y wget gpg apt-transport-https python3-pip lsof git

if ! command -v rocminfo &> /dev/null && [ ! -d "/opt/rocm" ]; then
  . /etc/os-release
  mkdir -p /etc/apt/keyrings
  wget -qO- https://repo.radeon.com/rocm/rocm.gpg.key | gpg --dearmor --yes -o /etc/apt/keyrings/rocm.gpg
  echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/rocm.gpg] https://repo.radeon.com/rocm/apt/debian $VERSION_CODENAME main" > /etc/apt/sources.list.d/rocm.list
  apt-get update && apt-get install -y rocm-hip-runtime rocm-device-libs
fi

usermod -aG render,video "$REAL_USER"

SWAP_PATH="/swapfile_strata"
swapoff "$SWAP_PATH" 2>/dev/null || true
rm -f "$SWAP_PATH"
fallocate -l 32G "$SWAP_PATH" && chmod 600 "$SWAP_PATH"
mkswap "$SWAP_PATH" > /dev/null && swapon "$SWAP_PATH"
grep -q "$SWAP_PATH" /etc/fstab || echo "$SWAP_PATH none swap sw 0 0" >> /etc/fstab

sysctl -w vm.swappiness=10 > /dev/null
grep -q "vm.swappiness" /etc/sysctl.conf && sed -i 's/vm.swappiness=.*/vm.swappiness=10/g' /etc/sysctl.conf || echo "vm.swappiness=10" >> /etc/sysctl.conf

BASHRC="$USER_HOME/.bashrc"
if [ -f "$BASHRC" ] && ! grep -q "HSA_OVERRIDE_GFX_VERSION" "$BASHRC"; then
  printf '\nexport HSA_OVERRIDE_GFX_VERSION=10.3.0\nexport PATH=$PATH:/opt/rocm/bin\n' >> "$BASHRC"
  chown "$REAL_USER:$REAL_USER" "$BASHRC"
fi

su - "$REAL_USER" -c "pip install --user fastapi uvicorn httpx tiktoken"
echo "Done. Run: source ~/.bashrc"
