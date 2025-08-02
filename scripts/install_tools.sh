#!/bin/bash
set -e

echo "Installing security tools..."

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
  echo "Please run as root"
  exit 1
fi

# Install system dependencies
apt-get update
apt-get install -y \
  curl \
  wget \
  git \
  nmap \
  build-essential \
  python3-dev \
  libssl-dev \
  libffi-dev \
  cargo

# Install Amass
echo "Installing Amass..."
GO111MODULE=on go install -v github.com/owasp-amass/amass/v3/...@master

# Install Subfinder
echo "Installing Subfinder..."
GO111MODULE=on go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

# Install SQLMap
echo "Installing SQLMap..."
git clone --depth 1 https://github.com/sqlmapproject/sqlmap.git /opt/sqlmap
ln -s /opt/sqlmap/sqlmap.py /usr/local/bin/sqlmap
chmod +x /usr/local/bin/sqlmap

# Install OWASP ZAP
echo "Installing OWASP ZAP..."
wget https://github.com/zaproxy/zaproxy/releases/download/v2.14.0/ZAP_2.14.0_Linux.tar.gz
tar -xf ZAP_2.14.0_Linux.tar.gz -C /opt/
ln -s /opt/ZAP_2.14.0/zap.sh /usr/local/bin/zap
rm ZAP_2.14.0_Linux.tar.gz

# Install Burp Suite CLI (if available)
echo "Note: Burp Suite CLI needs to be installed manually from https://portswigger.net/"

# Install Playwright browsers
echo "Installing Playwright browsers..."
poetry run playwright install --with-deps chromium

echo "Installation complete! Please check each tool works:"
echo "- nmap -v"
echo "- amass -version"
echo "- subfinder -version"
echo "- sqlmap --version"
echo "- zap -version"
echo "- poetry run python -c 'from playwright.sync_api import sync_playwright; sync_playwright().start()'" 