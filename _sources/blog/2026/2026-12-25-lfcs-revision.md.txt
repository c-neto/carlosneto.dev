---
tags: systemd, terminal, certification, exam-revision
date: "2026-12-25"
category: Linux
author: Carlos Neto
title: "LFCS Revision: The Linux Foundation Certified System Administrator Exam, Domain by Domain"
description: "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, from permissions and systemd to LVM and firewalls, with exam cues and the commands each task needs."
myst:
  html_meta:
    description: "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, from permissions and systemd to LVM and firewalls, with exam cues and the commands each task needs."
og:title: "LFCS Revision: The Linux Foundation Certified System Administrator Exam, Domain by Domain"
og:description: "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, from permissions and systemd to LVM and firewalls, with exam cues and the commands each task needs."
---

*__Publication Date:__ 2026/12/25*

---

# LFCS Revision: The Linux Foundation Certified System Administrator Exam, Domain by Domain

This blog post covers my revision for the Linux Foundation Certified System Administrator (LFCS) exam, with a short summary of every exam domain plus its key takeaways, examples, an animated diagram, a cheat sheet of exam cues, and the questions and answers that came up while I studied.

```{toc}
```

(lfcs-essential-commands)=
## Essential Commands (20%)

> *Permissions, Links, and find Solve Most File Tasks*

The LFCS is a hands-on exam about administering a Linux server from the terminal, with tasks such as fixing permissions, configuring a service, or extending a volume. Essential commands are the file and text tools every other domain builds on.

Every file has an owner, a group, and permissions for user, group, and others, read (4), write (2), and execute (1). The special bits add **SUID** (4000), which runs a program as its owner, **SGID** (2000), which makes new files in a directory inherit its group, and the **sticky bit** (1000), which lets only the owner delete files in a shared directory such as `/tmp`.

A **hard link** is another name for the same inode, so it survives the original being deleted but can't cross filesystems. A **soft link** points to a path, crosses filesystems, and breaks when the target goes away. `find` searches by name, size, owner, permission, or time, and runs a command on each result.

```bash
chmod 2775 /srv/shared                      # SGID, new files inherit the group
chmod +t /srv/drop                          # sticky, only owners delete their files
ln target.txt hard.txt                      # same inode, same filesystem only
ln -s /etc/nginx/nginx.conf nginx.conf      # path, breaks if the target moves
find /var -type f -size +100M -mtime -7     # files over 100 MB changed in the last 7 days
find / -perm -4000 -type f 2>/dev/null      # every SUID binary
tar -czvf etc.tar.gz /etc                   # c create, z gzip, j bzip2, J xz
tar -xzvf etc.tar.gz -C /restore            # x extract into a directory
grep -rE '^(error|fail)' /var/log/app       # recursive, extended regex
```

Redirection sends `stdout` with `>` or `>>`, `stderr` with `2>`, and both with `&>`. `sed` edits text in a stream, `awk` splits it into fields, and `cut`, `sort`, and `uniq` reshape it. `openssl` creates keys and certificates, and `git` clones, commits, and pushes, which the current curriculum also asks for.

**Draw It For Me**

<TODO>

**Key Takeaways**

- Permissions are read 4, write 2, execute 1, and the special bits are SUID 4000, SGID 2000, and sticky 1000.
- A hard link shares the inode, and a soft link points to a path.
- `find` searches by name, size, owner, permission, and time.
- `tar` uses `z`, `j`, and `J` for gzip, bzip2, and xz.
- `2>` redirects errors, and `&>` redirects both streams.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| SUID, SGID, sticky | 4000, 2000, 1000 |
| Sticky bit use | Shared directories such as `/tmp` |
| SGID on a directory | New files inherit the directory's group |
| Hard link across filesystems | Not possible. Use a soft link |
| Find SUID files | `find / -perm -4000` |
| Files changed in the last N days | `find -mtime -N` |
| Compression flags in `tar` | `z` gzip, `j` bzip2, `J` xz |
| Errors to a file | `2> errors.log` |
| Both streams to a file | `&> all.log` |
| Self-signed certificate | `openssl req -x509 -newkey rsa:4096 -nodes -keyout key.pem -out cert.pem -days 365` |
| Read a certificate | `openssl x509 -in cert.pem -noout -text` |

**My Doubts**

<TODO>

(lfcs-users-groups)=
## Users and Groups (10%)

> *Users, Groups, and sudo Rules Live in a Handful of Files*

User and group management is controlling who can log in, what they belong to, and what they can run as root. The accounts live in `/etc/passwd`, the password hashes and expiry in `/etc/shadow`, and the groups in `/etc/group`, edited through `useradd`, `usermod`, and `groupadd` rather than by hand.

`sudo` lets a user run commands as root according to `/etc/sudoers`, which is edited with `visudo` so a syntax error can't lock you out. A file in `/etc/sudoers.d/` keeps a rule separate. Resource limits per user, such as the number of processes, go in `/etc/security/limits.conf`, and [ACLs](https://man7.org/linux/man-pages/man1/setfacl.1.html) grant permissions to extra users or groups on a single file.

```bash
useradd -m -s /bin/bash -G developers john    # home directory, shell, supplementary group
usermod -aG docker john                       # -a appends, without it the other groups are removed
passwd -l john                                # locks the account
chage -E 2027-12-31 -M 90 john                # account expiry and max password age
echo 'john ALL=(ALL) NOPASSWD: /usr/bin/systemctl' > /etc/sudoers.d/john   # one command as root
setfacl -m u:mary:rw report.txt               # extra user permission on one file
getfacl report.txt                            # shows the ACL
```

**Draw It For Me**

<TODO>

**Key Takeaways**

- Accounts are in `/etc/passwd`, hashes in `/etc/shadow`, and groups in `/etc/group`.
- `usermod -aG` appends a group, and without `-a` the other groups are replaced.
- `visudo` checks the syntax of sudo rules before saving.
- Limits per user go in `/etc/security/limits.conf`.
- ACLs grant permissions to extra users on one file.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Create a user with a home | `useradd -m` |
| Add to a group, keep the others | `usermod -aG <group> <user>` |
| Lock or unlock | `passwd -l` and `passwd -u`, or `usermod -L` and `-U` |
| Password aging | `chage` |
| Default shell | `useradd -s` or `usermod -s` |
| Edit sudo rules | `visudo`, or a file in `/etc/sudoers.d/` |
| Max processes per user | `nproc` in `/etc/security/limits.conf` |
| Extra permission on one file | `setfacl -m u:<user>:rw <file>` |
| Default files for new users | `/etc/skel` |
| Who is logged in | `who`, `w`, `last` |

**My Doubts**

<TODO>

(lfcs-operations)=
## Operations Deployment (25%)

> *systemd Starts Everything, and journalctl Explains Why It Didn't*

Operations deployment is keeping a server's services, scheduled jobs, packages, and kernel running the way you want. [systemd](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) starts every service as a unit, and `systemctl` starts, stops, enables at boot, and masks them, while `journalctl` shows their logs.

A unit file in `/etc/systemd/system` defines what a service runs and when. Let's see one in practice.

```ini
[Unit]
Description=My API
After=network-online.target             # starts after the network is up

[Service]
ExecStart=/opt/api/bin/api --port 8080
User=api
Restart=on-failure                       # restarts when it exits with an error
RestartSec=5

[Install]
WantedBy=multi-user.target               # enable links it to this target
```

`cron` runs jobs on a schedule from `crontab -e`, with five fields for minute, hour, day of month, month, and day of week. `anacron` runs missed daily jobs on machines that aren't always on, and `at` runs a job once. Packages are installed with `apt` or `dnf`, and repositories are added under `/etc/apt/sources.list.d`.

Processes are listed with `ps` and `top`, stopped with `kill` (SIGTERM by default, SIGKILL with `-9`), and their priority changed with `nice` and `renice`, from -20 (highest) to 19. Kernel parameters change at runtime with `sysctl -w` and persist in `/etc/sysctl.d/`. SELinux and AppArmor confine programs, and the current curriculum also covers running containers with Docker and VMs with `virsh`.

**Draw It For Me**

<TODO>

**Key Takeaways**

- `systemctl enable --now` starts a service and enables it at boot.
- `daemon-reload` is needed after changing a unit file.
- A cron line has five time fields before the command.
- `nice` goes from -20, the highest priority, to 19.
- `sysctl -w` changes a kernel parameter now, and `/etc/sysctl.d/` keeps it after reboot.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Start and enable at boot | `systemctl enable --now <unit>` |
| Prevent a service from starting at all | `systemctl mask <unit>` |
| After editing a unit | `systemctl daemon-reload` |
| Override part of a unit | `systemctl edit <unit>`, a drop-in file |
| Logs of a unit | `journalctl -u <unit>`, `-f` follows, `-b` since boot |
| Default boot target | `systemctl set-default multi-user.target` |
| Cron fields | Minute, hour, day of month, month, day of week |
| Every day at 2:30 | `30 2 * * *` |
| Run once later | `at` |
| Default signal of `kill` | SIGTERM (15). SIGKILL is 9 |
| Nice range | -20 (highest) to 19 (lowest) |
| Persist a kernel parameter | A file in `/etc/sysctl.d/`, then `sysctl --system` |
| SELinux mode | `getenforce`, `setenforce 0` (permissive) |
| Restore SELinux labels | `restorecon -Rv <path>` |

**My Doubts**

<TODO>

(lfcs-networking)=
## Networking (25%)

> *ip Shows the State, and Netplan or nmcli Make It Permanent*

Networking is configuring how the server gets addresses, resolves names, reaches other networks, and which traffic it accepts. `ip addr` and `ip route` show and change the live state, which is lost on reboot, while [Netplan](https://netplan.readthedocs.io/) on Ubuntu or `nmcli` on Red Hat systems make it permanent.

Names resolve through `/etc/hosts` first and then DNS, shown by `resolvectl status`. `ss -tulpn` lists listening ports and the processes behind them. Time is synchronized with `timedatectl` and `chrony`. A **bond** joins interfaces for redundancy or throughput, and a **bridge** connects interfaces at layer 2, both set in Netplan.

```yaml
# /etc/netplan/01-static.yaml, applied with netplan apply
network:
  version: 2
  ethernets:
    eth1:
      addresses: [192.0.2.10/24]
      routes:
        - to: default
          via: 192.0.2.1
      nameservers:
        addresses: [198.51.100.53]
```

[UFW](https://manpages.ubuntu.com/manpages/noble/man8/ufw.8.html) is Ubuntu's firewall front end, and `iptables` or `nftables` handle NAT and port forwarding underneath. A **reverse proxy** such as Nginx receives requests and forwards them to backends, and an `upstream` block with several servers load balances between them. `sshd` is configured in `/etc/ssh/sshd_config`, such as turning off root login and passwords.

**Draw It For Me**

<TODO>

**Key Takeaways**

- `ip` changes are lost on reboot, and Netplan or `nmcli` persist them.
- `ss -tulpn` shows listening ports and their processes.
- UFW allows and denies ports, and `iptables` or `nftables` do NAT and forwarding.
- Nginx `upstream` blocks load balance between backends.
- `sshd_config` turns off root and password logins.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Temporary address | `ip addr add 192.0.2.10/24 dev eth1` |
| Temporary route | `ip route add 203.0.113.0/24 via 192.0.2.1` |
| Persistent config on Ubuntu | Netplan in `/etc/netplan/`, then `netplan apply` |
| Persistent config on Red Hat | `nmcli connection modify` then `up` |
| Hostname | `hostnamectl set-hostname <name>` |
| DNS servers in use | `resolvectl status` |
| Listening ports | `ss -tulpn` |
| Allow a port | `ufw allow 22/tcp`, `ufw enable` |
| Port forwarding | `iptables -t nat -A PREROUTING -p tcp --dport 80 -j DNAT --to 192.0.2.20:8080` |
| Allow forwarding | `net.ipv4.ip_forward = 1` |
| Persist iptables rules | `netfilter-persistent save` |
| Time sync | `timedatectl set-ntp true`, `chronyc sources` |
| Disable root SSH | `PermitRootLogin no`, then restart `ssh` |
| Reverse proxy | Nginx `proxy_pass`, `upstream` for load balancing |

**My Doubts**

<TODO>

(lfcs-storage)=
## Storage (20%)

> *LVM Lets a Filesystem Grow Without a New Partition*

Storage is turning disks into usable, persistent filesystems. A disk is split into partitions with `fdisk` (MBR) or `gdisk` (GPT), formatted with `mkfs`, and mounted on a directory. An entry in `/etc/fstab`, by UUID, keeps the mount after reboot.

[LVM](https://man7.org/linux/man-pages/man8/lvm.8.html) adds a layer between disks and filesystems. Physical volumes (PVs) join into a volume group (VG), and logical volumes (LVs) are cut from it. An LV can grow online with free space from the VG, and `-r` resizes its filesystem in the same command.

```bash
pvcreate /dev/vdb /dev/vdc                     # disks become physical volumes
vgcreate data /dev/vdb /dev/vdc                # one pool of space
lvcreate -n app -L 5G data                     # a 5 GB logical volume
mkfs.xfs /dev/data/app                         # XFS can grow but never shrink
mkdir -p /srv/app && mount /dev/data/app /srv/app
echo 'UUID=<from blkid> /srv/app xfs defaults 0 0' >> /etc/fstab   # survives reboot
lvextend -r -L +2G /dev/data/app               # grows the LV and the filesystem
mkswap /dev/vdd && swapon /dev/vdd             # swap, add it to fstab too
```

**NFS** shares directories over the network, declared in `/etc/exports` and reloaded with `exportfs -ra`. **RAID** with `mdadm` combines disks for redundancy or speed. Disk quotas limit space per user, and `df -h` and `du -sh` show what is used.

**Draw It For Me**

<TODO>

**Key Takeaways**

- A partition is formatted with `mkfs`, mounted, and kept in `/etc/fstab` by UUID.
- LVM goes from PVs to a VG to LVs.
- `lvextend -r` grows the volume and its filesystem together.
- XFS grows but never shrinks, and ext4 does both.
- NFS shares are declared in `/etc/exports` and reloaded with `exportfs -ra`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Block devices | `lsblk` |
| UUID of a filesystem | `blkid` |
| GPT partitions | `gdisk` or `parted`. `fdisk` handles both now |
| fstab fields | Device, mount point, type, options, dump, fsck order |
| Test fstab without reboot | `mount -a` |
| LVM order | `pvcreate`, `vgcreate`, `lvcreate` |
| Grow LV and filesystem | `lvextend -r -L +2G` |
| Add a disk to a VG | `vgextend <vg> /dev/vdX` |
| Shrink XFS | Not possible |
| Grow ext4 or XFS by hand | `resize2fs` or `xfs_growfs` |
| Swap | `mkswap`, `swapon`, `swapon --show` |
| NFS export | `/etc/exports`, `exportfs -ra` |
| Mount NFS | `mount -t nfs server:/export /mnt` |
| Software RAID | `mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/vdb /dev/vdc` |
| Space per directory | `du -sh <dir>` |

**My Doubts**

<TODO>

## References

- [Linux Foundation Certified System Administrator (LFCS) (Linux Foundation)](https://training.linuxfoundation.org/certification/linux-foundation-certified-sysadmin-lfcs/)
- [Prep Course Linux Foundation Certified System Administrator (LFCS) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Linux-Foundation-Certified-System-Administrator-LFCS-Certification/index)
- [Prerequisites, Exam Objectives and Details (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Linux-Foundation-Certified-System-Administrator-LFCS-Certification/Introduction/Prerequisites-Exam-Objectives-and-Details/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [chmod (man7.org)](https://man7.org/linux/man-pages/man1/chmod.1.html)
- [find (man7.org)](https://man7.org/linux/man-pages/man1/find.1.html)
- [setfacl (man7.org)](https://man7.org/linux/man-pages/man1/setfacl.1.html)
- [systemctl (systemd)](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)
- [systemd.unit (systemd)](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)
- [crontab (man7.org)](https://man7.org/linux/man-pages/man5/crontab.5.html)
- [Netplan Documentation (Netplan)](https://netplan.readthedocs.io/)
- [ufw (Ubuntu Manpages)](https://manpages.ubuntu.com/manpages/noble/man8/ufw.8.html)
- [lvm (man7.org)](https://man7.org/linux/man-pages/man8/lvm.8.html)
- [fstab (man7.org)](https://man7.org/linux/man-pages/man5/fstab.5.html)

---

> *I'm Carlos Neto, and this blog is where I share my experiences and open source contributions. More about me on [my home page](/index.md). If you have questions or a different approach, contact me on [LinkedIn](https://www.linkedin.com/in/c-neto/).*

---

```{raw} html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BlogPosting",
      "headline": "LFCS Revision: The Linux Foundation Certified System Administrator Exam, Domain by Domain",
      "description": "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, from permissions and systemd to LVM and firewalls, with exam cues and the commands each task needs.",
      "datePublished": "2026-12-25",
      "inLanguage": "en",
      "url": "https://carlosneto.dev/blog/2026/2026-12-25-lfcs-revision/",
      "mainEntityOfPage": "https://carlosneto.dev/blog/2026/2026-12-25-lfcs-revision/",
      "keywords": ["Linux", "LFCS", "Linux Foundation Certified System Administrator", "systemd", "Certification"],
      "author": {"@id": "https://carlosneto.dev/#person"}
    },
    {
      "@type": "Person",
      "@id": "https://carlosneto.dev/#person",
      "name": "Carlos Neto",
      "url": "https://carlosneto.dev/",
      "sameAs": ["https://www.linkedin.com/in/c-neto/", "https://github.com/c-neto"]
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://carlosneto.dev/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": "https://carlosneto.dev/blog/"},
        {"@type": "ListItem", "position": 3, "name": "LFCS Revision: The Linux Foundation Certified System Administrator Exam, Domain by Domain"}
      ]
    }
  ]
}
</script>
```
