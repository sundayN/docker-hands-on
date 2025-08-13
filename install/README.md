# Windows 10 installation issues

These instructions are based on [How to setup development environment on Windows](https://cbcradiocanada.atlassian.net/wiki/spaces/ENG/pages/3551363174/ARCHIVE+-+How+to+setup+development+environment+on+Windows)

## Update wsl configuration

```sh
sudo bash -c 'cat > /etc/wsl.conf << EOF
[network]
generateResolvConf = false
EOF'
```

This creates the wsl.conf file with the required configuration to prevent WSL from automatically generating the resolv.conf file.

## Update nameserver in ubuntu

### In TBC

```sh
sudo rm /etc/resolv.conf
sudo bash -c 'echo "nameserver 10.155.16.82" > /etc/resolv.conf'
sudo bash -c 'echo "nameserver 10.155.3.20" >> /etc/resolv.conf'
sudo chattr +i /etc/resolv.conf
```

### In MRC

```sh
sudo rm /etc/resolv.conf
sudo bash -c 'echo "nameserver 10.175.207.131" > /etc/resolv.conf'
sudo bash -c 'echo "nameserver 10.175.237.44" >> /etc/resolv.conf'
sudo chattr +i /etc/resolv.conf
```

### On VPN

If you or on VPN confirm the nameserver addresses
Open PowerShell on another terminal and write 

```sh
ipconfig /all
```

## Restart WSL

- Run `wsl --shutdown` 
- open your WSL distribution to ensure the changes are applied.
