---
tags: systemd, terminal, certification, exam-revision
date: "2026-12-25"
category: Linux
author: Carlos Neto
title: "LFCS Exam Revision: Linux Foundation Certified System Administrator"
description: "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or configuration example for each one, from find and cron to iptables and LVM."
myst:
  html_meta:
    description: "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or configuration example for each one, from find and cron to iptables and LVM."
og:title: "LFCS Exam Revision: Linux Foundation Certified System Administrator"
og:description: "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or configuration example for each one, from find and cron to iptables and LVM."
---

*__Publication Date:__ 2026/12/25*

---

# LFCS Exam Revision: Linux Foundation Certified System Administrator

This blog post covers my revision for the Linux Foundation Certified System Administrator (LFCS) exam, organized by domain around the tasks the exam asks, with the fastest command or configuration example to solve each one and a cheat sheet of exam cues for each domain.

```{toc}
```

(lfcs-essential-commands)=
## Essential Commands (20%)

> *Permissions, Links, and find Solve Most File Tasks*

Each task names the server to solve it on, so the first command is the `ssh` to it, and `sudo -i` before changing system files. Most tasks end with a value written to a file, so redirect the command's output instead of typing the value. Each block starts with the help command or man page for the syntax it uses, and the [Extra](#lfcs-cheatsheet) section explains how to search them.

**» Task: Write kernel and system information into files**

```bash
# the exact parameter name when you only remember part of it
sysctl -a 2>/dev/null | grep forward

# the format letters of date, %Z among them
date --help | grep -i zone

# kernel release
uname -r > /opt/kernel

# current value of a kernel parameter, -n prints only the value
sysctl -n net.ipv4.ip_forward > /opt/ip_forward

# timezone, as an abbreviation or as the zone name
date +%Z
timedatectl show -p Timezone --value
```

**» Task: Repack an archive with another compression and prove both have the same files**

A `.tar.bz2` is a tar archive compressed with bzip2, so decompressing it leaves the plain `.tar`, and gzip compresses that again. `-k` keeps the original, which the task usually says not to touch.

```bash
# the keep flag of bzip2, which prints its help to stderr
bzip2 --help 2>&1 | grep -i keep

# the best level of gzip and the list flag of tar
gzip --help | grep -i best
tar --help | grep -iE "list|compress-program"

# .tar.bz2 to .tar, keeping the original
bunzip2 -k backup.tar.bz2

# best gzip compression, the result is backup.tar.gz
gzip --best backup.tar

# sorted file lists of both, then compare
tar tf backup.tar.bz2 | sort > backup.tar.bz2_list
tar tf backup.tar.gz | sort > backup.tar.gz_list
diff backup.tar.bz2_list backup.tar.gz_list
```

To pack a directory with a chosen level in one step, `tar -I 'gzip -9' -cf new.tar.gz -C dir .` passes the compressor and its options to `tar`.

**» Task: Find files by date, size, and permission and act on them**

`find` searches by time, size, owner, and permission, and `-exec` runs a command on each result. List first, count with `wc -l`, and only then add the action. `-size` rounds the file size up to the unit, so `-size -3k` matches only files up to 2 KiB, and `-size -3072c` is the exact "smaller than 3 KiB".

```bash
# the full manual, /-newer jumps to the time tests and /-size to the size test
man find

# modified before a date, list, count, then delete
find /srv/backup -type f ! -newermt "2020-01-01"
find /srv/backup -type f ! -newermt "2020-01-01" | wc -l
find /srv/backup -type f ! -newermt "2020-01-01" -delete

# only this directory, smaller than 3 KiB in bytes and larger than 10 KiB
find /srv/backup -maxdepth 1 -type f -size -3072c -exec mv {} /srv/backup/small/ \;
find /srv/backup -maxdepth 1 -type f -size +10k -exec mv {} /srv/backup/large/ \;

# exact permission, and every SUID binary
find /srv/backup -maxdepth 1 -type f -perm 777 -exec mv {} /srv/backup/compromised/ \;
find / -perm -4000 -type f 2>/dev/null
```

**» Task: Redirect a program's output and record its exit code**

`>` sends `stdout`, `2>` sends `stderr`, and `&>` sends both. `$?` holds the exit code of the last command only, so read it right after the program finishes, with nothing run in between.

```bash
# the redirection rules, /^REDIRECTION jumps to the section
man bash

# stdout, stderr, and both
report-gen > /var/report/1.out
report-gen 2> /var/report/2.out
report-gen &> /var/report/3.out

# exit code of the run before
report-gen; echo $? > /var/report/4.out

# count every line, 2>&1 joins stderr to stdout for the pipe
report-gen 2>&1 | wc -l
```

**» Task: Extract log lines with a regex and replace lines in place**

Two separate `grep` filters also match lines where both words appear in the wrong field. One `grep -E` with `.*` between them keeps their order, and `^` and `$` anchor the start and end. `sed` replaces with the same regex, and `-i.bak` edits the file while keeping a backup.

```bash
# the extended regex, count, and in-place flags, and the regex syntax
grep --help | grep -iE "extended|count"
sed --help | grep -iE "in-place|regexp-extended"
man 7 regex

# URL first, then the user agent, in that order on the line
grep -E '"GET /api/orders[^"]*".*"scanner/2\.0"' access.log > access.log.extracted

# preview the replacement and count the matches
grep -cE '^worker\..*Failed.*retry$' app.log
sed -E 's/^worker\..*Failed.*retry$/LINE REMOVED/' app.log | grep -c "LINE REMOVED"

# replace in the file, app.log.bak keeps the original
sed -i.bak -E 's/^worker\..*Failed.*retry$/LINE REMOVED/' app.log
```

`awk` splits a line into fields, and `cut`, `sort`, and `uniq` reshape them, such as `awk '{print $1}' access.log | sort | uniq -c | sort -rn | head` for the top client IPs.

**» Task: Find the branch with a setting, merge it, and commit an empty directory**

`git grep` searches other branches without switching to them, which finds the right one in a single command. Git doesn't track empty directories, so an empty `.keep` file makes the directory part of the commit.

```bash
# short usage of a git subcommand, and its full manual
git grep -h
git help merge

# clone, then search the file in each remote branch
git clone /srv/repos/web ~/repos/web && cd ~/repos/web
git grep "registration: open" origin/dev1 origin/dev2 origin/dev3 -- config.yaml

# merge the one that matched into main
git checkout main
git merge origin/dev2

# a directory with a hidden empty file, then commit
mkdir logs && touch logs/.keep
git add logs
git commit -m "add logs directory"
```

**» Task: Set special permissions and links**

Permissions are read (4), write (2), and execute (1) for user, group, and others. **SUID** (4000) runs a program as its owner, **SGID** (2000) makes new files in a directory inherit its group, and the **sticky bit** (1000) lets only the owner delete files in a shared directory such as `/tmp`. A **hard link** shares the inode and can't cross filesystems, and a **soft link** points to a path and breaks when it moves.

```bash
# the special bits, /SETUID and /STICKY jump to them, and the soft link flag
man chmod
ln --help | grep -i symbolic

# SGID on a shared directory, then the sticky bit on another
chmod 2775 /srv/shared
chmod +t /srv/drop

# hard link on the same filesystem, soft link anywhere
ln target.txt hard.txt
ln -s /etc/nginx/nginx.conf nginx.conf
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Kernel release | `uname -r` |
| Kernel parameter value | `sysctl -n <name>` or `cat /proc/sys/...` |
| Keep the original when decompressing | `bunzip2 -k`, `gunzip -k` |
| Best gzip compression | `gzip --best` or `-9` |
| Compression flags in `tar` | `z` gzip, `j` bzip2, `J` xz |
| List an archive | `tar tf <file>` |
| Modified before a date | `find ! -newermt "2020-01-01"` |
| Files changed in the last N days | `find -mtime -N` |
| Smaller than 3 KiB | `-size -3072c`, since `-size -3k` rounds up |
| Only the current directory | `find -maxdepth 1` |
| Find SUID files | `find / -perm -4000` |
| Errors to a file | `2> errors.log` |
| Both streams to a file | `&> all.log` |
| Exit code | `echo $?` right after the command |
| Two words in order | `grep -E 'first.*second'` |
| Replace in place with a backup | `sed -i.bak -E 's/regex/text/'` |
| Search another branch | `git grep <text> <branch> -- <file>` |
| Commit an empty directory | Add a `.keep` file |
| SUID, SGID, sticky | 4000, 2000, 1000 |
| Hard link across filesystems | Not possible. Use a soft link |
| Self-signed certificate | `openssl req -x509 -newkey rsa:4096 -nodes -keyout key.pem -out cert.pem -days 365` |
| Read a certificate | `openssl x509 -in cert.pem -noout -text` |

(lfcs-users-groups)=
## Users and Groups (10%)

> *Users, Groups, and sudo Rules Live in a Handful of Files*

Accounts live in `/etc/passwd`, password hashes and expiry in `/etc/shadow`, and groups in `/etc/group`. They're changed through `useradd`, `usermod`, and `groupadd` rather than by hand.

**» Task: Change a user's primary group and home, and create a user with groups**

`-g` sets the primary group and `-G` the supplementary ones. Without `-a`, `usermod -G` replaces the other groups instead of adding to them.

```bash
# the group, home, and append flags of both commands
usermod --help | grep -iE "gid|groups|append|home"
useradd --help | grep -iE "home|shell|groups"

# primary group and home directory, -m moves the old home's files
usermod -g dev -d /home/accounts/user1 -m user1

# new user with home, shell, and two extra groups
useradd -m -d /home/accounts/user2 -s /bin/bash -G dev,ops user2

# check both
id user1
id user2
grep user2 /etc/passwd
```

**» Task: Let a user run one command with sudo and no password**

`sudo` rules live in `/etc/sudoers`, and `visudo` checks the syntax before saving, so a typo can't lock everyone out of root. A file in `/etc/sudoers.d/` keeps the rule separate, and the command needs its full path, as `which` prints it.

```bash
# the rule syntax, /EXAMPLES jumps to sample rules with NOPASSWD
man 5 sudoers

# a separate file, edited with syntax checking
visudo -f /etc/sudoers.d/user2

# the line, user2 ALL=(root) NOPASSWD: /usr/bin/bash /root/maintenance.sh
which bash

# what the user may run, then test as that user
sudo -l -U user2
su - user2 -c "sudo bash /root/maintenance.sh"
```

**» Task: Turn a soft process limit into a hard one and limit logins per group**

A `ulimit` line in `.bashrc` only sets a soft limit, which the user can raise again. A hard limit in [`/etc/security/limits.conf`](https://man7.org/linux/man-pages/man5/limits.conf.5.html) can't be raised by the user, and a `@` before a name means a group.

```bash
# the line format and examples at the end of the file, and the ulimit flags
tail -20 /etc/security/limits.conf
help ulimit

# the current limit and where it came from
su - jackie -c "ulimit -u"
grep ulimit /home/jackie/.bashrc

# remove the .bashrc line, then add the limits
vim /home/jackie/.bashrc
echo "jackie hard nproc 1024" >> /etc/security/limits.conf
echo "@operators hard maxlogins 1" >> /etc/security/limits.conf

# a new login shows the hard limit
su - jackie -c "ulimit -Hu"
```

**» Task: Lock an account, set its expiry, and grant access to one file**

[ACLs](https://man7.org/linux/man-pages/man1/setfacl.1.html) grant permissions to extra users or groups on a single file, without changing its owner or group.

```bash
# the lock, expiry, and ACL flags
passwd --help | grep -i lock
chage --help | grep -iE "expiredate|maxdays"
setfacl --help | grep -i modify

# lock the account, then expiry date and max password age
passwd -l john
chage -E 2027-12-31 -M 90 john

# extra user permission on one file, then show it
setfacl -m u:mary:rw report.txt
getfacl report.txt
```

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Create a user with a home | `useradd -m`, `-d` for another path |
| Default shell | `useradd -s` or `usermod -s` |
| Primary group | `usermod -g <group> <user>` |
| Add to a group, keep the others | `usermod -aG <group> <user>` |
| Move the home directory | `usermod -d <path> -m <user>` |
| Groups of a user | `id <user>` |
| Edit sudo rules | `visudo`, or `visudo -f /etc/sudoers.d/<file>` |
| sudo without a password | `user ALL=(root) NOPASSWD: /full/path args` |
| What a user may run with sudo | `sudo -l -U <user>` |
| Soft and hard limits | The user raises the soft one up to the hard one |
| Max processes per user | `<user> hard nproc <n>` in `/etc/security/limits.conf` |
| One login at a time for a group | `@<group> hard maxlogins 1` |
| Lock or unlock | `passwd -l` and `passwd -u`, or `usermod -L` and `-U` |
| Password aging | `chage` |
| Extra permission on one file | `setfacl -m u:<user>:rw <file>` |
| Default files for new users | `/etc/skel` |
| Who is logged in | `who`, `w`, `last` |

(lfcs-operations)=
## Operations Deployment (25%)

> *systemd Starts Everything, and journalctl Explains Why It Didn't*

Operations deployment is keeping a server's services, scheduled jobs, packages, and processes running the way you want.

**» Task: Move a system-wide cron job to a user and add a new one**

Lines in `/etc/crontab` have a user field between the time and the command, and a user's crontab doesn't. The comments at the top of `/etc/crontab` list the five time fields, which saves a trip to `man 5 crontab`.

```bash
# the comments of /etc/crontab draw the five time fields
grep '^#' /etc/crontab

# the system-wide job, then remove its line
grep generate /etc/crontab
vim /etc/crontab

# as root, edit that user's crontab, without the user field
crontab -u assets -e

# 30 20 * * * bash /home/assets/generate.sh
# 15 11 * * 1,4 bash /home/assets/clean.sh
crontab -u assets -l
```

`1,4` and `mon,thu` both mean Monday and Thursday, and `*/15` in the minute field means every 15 minutes. `at` runs a job once, and `anacron` runs missed daily jobs on machines that aren't always on.

**» Task: Write a script with a local variable and an exported one**

A variable set without `export` exists only in the current shell, and `export` passes it to child processes too. A script runs in its own shell, so nothing it sets reaches the terminal that started it.

```bash
# export is a shell builtin, so help shows it instead of man
help export
```

```bash
#!/bin/bash
# only in this script
VAR2=v2
echo $VAR2

# in this script and every process it starts, built from an existing variable
export VAR3="${VAR1}-extended"
echo $VAR3
```

**» Task: Stop, inspect, and run Docker containers**

`docker inspect` returns the container's configuration as JSON, and `-f` with a Go template picks one field.

```bash
# the run flags, and the JSON field names to use in a template
docker run --help | grep -iE "memory|publish|detach|name"
docker inspect web2 | grep -iE "ipaddress|destination"

# stop one container
docker stop web1

# IP address and mount destination of another
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' web2 > /opt/ip-address
docker inspect -f '{{range .Mounts}}{{.Destination}}{{end}}' web2 > /opt/mount-destination

# detached, named, memory limit, host port 1234 to container port 80
docker run -d --name web3 --memory 30m -p 1234:80 nginx:alpine
curl -s localhost:1234 | head -3
```

**» Task: Build and install a program from source with given options**

The usual sequence is `./configure`, `make`, and `make install`. The options are specific to each program, so read them in `./configure --help`. `--prefix=/usr` puts the binaries in `/usr/bin`.

```bash
# extract, then read the build instructions shipped with the source
tar xjf links-2.30.tar.bz2 && cd links-2.30
ls
less INSTALL

# the options of this program
./configure --help | grep -iE "prefix|ipv6"

# configure, build, install
./configure --prefix=/usr --without-ipv6
make
make install

# where it went, and the version
which links
links -version
```

**» Task: Find the process that calls a forbidden system call and remove it**

`strace` attaches to a running process by PID and prints its system calls, and `-e trace=kill` shows only one of them. The binary path is in `ps` or in `/proc/<pid>/exe`.

```bash
# the filter syntax, /trace= jumps to it
man strace

# PIDs and binary paths of the candidates
ps aux | grep collector

# only the kill calls of one process, Ctrl+C after a few seconds
strace -f -p <pid> -e trace=kill

# stop the offender and delete its binary
kill <pid>
rm /usr/local/bin/collector2
```

**» Task: Run a program as a systemd service and persist a kernel parameter**

[systemd](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html) starts every service as a unit, and a unit file in `/etc/systemd/system` defines what it runs and when.

```bash
# an existing unit to copy from, and the option reference
systemctl cat ssh
man systemd.service

# the format of the files in /etc/sysctl.d
man 5 sysctl.d
```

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

```bash
# load the new unit, start it now and at boot
systemctl daemon-reload
systemctl enable --now api

# status and logs
systemctl status api
journalctl -u api -f

# kernel parameter now, then a file that keeps it after reboot
sysctl -w net.ipv4.ip_forward=1
echo "net.ipv4.ip_forward = 1" > /etc/sysctl.d/99-forward.conf
sysctl --system
```

Processes are listed with `ps` and `top`, stopped with `kill` (SIGTERM by default, SIGKILL with `-9`), and their priority changed with `nice` and `renice`, from -20 (highest) to 19. SELinux and AppArmor confine programs, and the curriculum also covers VMs with `virsh`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| System-wide cron | `/etc/crontab` and `/etc/cron.d/`, with a user field |
| A user's cron | `crontab -u <user> -e`, no user field |
| Cron fields | Minute, hour, day of month, month, day of week |
| Monday and Thursday at 11:15 | `15 11 * * 1,4` |
| Every day at 2:30 | `30 2 * * *` |
| User crontab files | `/var/spool/cron/crontabs` |
| Run once later | `at` |
| Variable for child processes | `export VAR=value` |
| Container IP | `docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'` |
| Container mounts | `docker inspect -f '{{range .Mounts}}{{.Destination}}{{end}}'` |
| Memory limit and port | `docker run -d --memory 30m -p 1234:80` |
| Build from source | `./configure --prefix=/usr`, `make`, `make install` |
| Options of a source build | `./configure --help` |
| System calls of a process | `strace -f -p <pid>`, `-e trace=<call>` for one |
| Start and enable at boot | `systemctl enable --now <unit>` |
| Prevent a service from starting at all | `systemctl mask <unit>` |
| After editing a unit | `systemctl daemon-reload` |
| Override part of a unit | `systemctl edit <unit>`, a drop-in file |
| Logs of a unit | `journalctl -u <unit>`, `-f` follows, `-b` since boot |
| Default boot target | `systemctl set-default multi-user.target` |
| Default signal of `kill` | SIGTERM (15). SIGKILL is 9 |
| Nice range | -20 (highest) to 19 (lowest) |
| Persist a kernel parameter | A file in `/etc/sysctl.d/`, then `sysctl --system` |
| SELinux mode | `getenforce`, `setenforce 0` (permissive) |
| Restore SELinux labels | `restorecon -Rv <path>` |

(lfcs-networking)=
## Networking (25%)

> *ip Shows the State, and Netplan or nmcli Make It Permanent*

Networking is configuring how the server gets addresses, resolves names, reaches other networks, and which traffic it accepts.

**» Task: Close, redirect, and restrict ports on an interface with iptables**

[`iptables`](https://man7.org/linux/man-pages/man8/iptables.8.html) edits the packet filter of the Linux kernel. A rule says what to match and what to do with it, the target. Rules live in **chains**, one for each point of a packet's path, and **tables** group them by job. `filter`, the default, decides what passes, and `nat` rewrites addresses and ports, picked with `-t nat`.

| Chain | Packets it sees | Tables used most |
| --- | --- | --- |
| `PREROUTING` | Arriving, before routing | `nat` |
| `INPUT` | For this host | `filter` |
| `FORWARD` | Passing through to another host | `filter` |
| `OUTPUT` | Created on this host | `filter`, `nat` |
| `POSTROUTING` | Leaving, after routing | `nat` |

Here are the four rules of this task on that path.

```{animation} /_static/2026/2026-12-25/lfcs-revision-iptables/
Animated diagram of the iptables chains. A packet enters on eth0, passes PREROUTING in the nat table and a routing decision, then goes to INPUT and the local process, or to FORWARD and POSTROUTING. Packets from the local process go through OUTPUT and POSTROUTING. Below the diagram, each step types its iptables command, and the new rule shows up in its chain before the packet moves. Routing picks INPUT for packets to this host and FORWARD for packets to another one. Port 5000 matches a DROP rule in INPUT, so the client gets no answer and times out. REDIRECT turns port 6000 into 6001 in PREROUTING, so INPUT only sees 6001. 192.168.10.80 matches ACCEPT first. Any other source falls to the DROP below it. Packets created on this host go through OUTPUT, which drops the ones for 192.168.10.70.
```

Inside a chain, rules are checked from top to bottom. `ACCEPT` and `DROP` end the check, `REJECT` also discards but sends an error back, and `LOG` records the packet and moves on. When nothing matches, the chain's **policy** applies, `ACCEPT` by default. `-A` appends a rule, `-I` inserts it at the top, and `-D` deletes it.

Order matters, so the `ACCEPT` for one source goes before the `DROP` for everyone else. The redirect happens before `INPUT`, so a filter rule for redirected traffic has to match the new port, 6001. Test from another server, since local traffic doesn't come in on `eth0` and skips both the filter and the redirect.

```bash
# the options of a target, printed after the general help
iptables -j REDIRECT -h | tail -5

# every match and target, /REDIRECT jumps to it
man iptables-extensions

# current rules of the filter and nat tables
iptables -L -n --line-numbers
iptables -t nat -L -n

# close a port on eth0
iptables -A INPUT -i eth0 -p tcp --dport 5000 -j DROP

# send traffic on 6000 to local port 6001
iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 6000 -j REDIRECT --to-ports 6001

# one source allowed, everyone else dropped, in this order
iptables -A INPUT -i eth0 -p tcp --dport 6002 -s 192.168.10.80 -j ACCEPT
iptables -A INPUT -i eth0 -p tcp --dport 6002 -j DROP

# block outgoing traffic to one host
iptables -A OUTPUT -d 192.168.10.70 -j DROP

# packet counters per rule, to see which one is matching
iptables -L INPUT -n -v

# delete a wrong rule by its number
iptables -D INPUT <number>

# from another server, with a timeout
curl -m 3 data-002:5000
```

[UFW](https://manpages.ubuntu.com/manpages/noble/man8/ufw.8.html) is Ubuntu's simpler front end for allowing and denying ports, and `iptables` rules are lost on reboot unless saved with `netfilter-persistent save`.

**» Task: Set the NTP servers and poll intervals of systemd-timesyncd**

The settings go under `[Time]` in `/etc/systemd/timesyncd.conf`, and [`man timesyncd.conf`](https://www.freedesktop.org/software/systemd/man/latest/timesyncd.conf.html) has every option name.

```bash
# the commented lines list every option with its default
cat /etc/systemd/timesyncd.conf
```

```ini
[Time]
NTP=0.pool.ntp.org 1.pool.ntp.org                 # main servers, space separated
FallbackNTP=ntp.ubuntu.com 0.debian.pool.ntp.org  # used when the main ones fail
PollIntervalMaxSec=1000
ConnectionRetrySec=20
```

```bash
# apply and check which server it used
systemctl restart systemd-timesyncd
timedatectl timesync-status
timedatectl show-timesync --all
```

**» Task: Put a load balancer and a redirect in front of two apps with Nginx**

An existing site in `/etc/nginx/sites-available` is the quickest template. `proxy_pass` forwards a port to one URL, and an `upstream` block with several servers spreads requests across them, in round robin unless another method is set.

```bash
# a proxy_pass already in use, to copy its syntax
grep -rn proxy_pass /etc/nginx/
```

```nginx
upstream backend {
    server 192.168.10.60:1111;          # round robin by default
    server 192.168.10.60:2222;
}

server {
    listen 8000;
    location / {
        proxy_pass http://backend;
    }
}

server {
    listen 8001;
    location / {
        proxy_pass http://192.168.10.60:2222/special;   # every path goes here
    }
}
```

```bash
# copy a site, edit it, and enable it with a link
cp /etc/nginx/sites-available/app1 /etc/nginx/sites-available/lb
vim /etc/nginx/sites-available/lb
ln -s /etc/nginx/sites-available/lb /etc/nginx/sites-enabled/

# check the syntax before reloading
nginx -t && systemctl reload nginx

# several requests should alternate between the apps
for i in 1 2 3 4; do curl -s web-srv1:8000; done
```

**» Task: Change sshd settings for everyone and for some users**

sshd uses the first value it finds for each keyword, so drop-in files in `/etc/ssh/sshd_config.d/` override the main file. A `Match User` block changes settings for some users, and everything after it belongs to that block, so `Match` blocks go at the end, in a file that loads last. [`man sshd_config`](https://man7.org/linux/man-pages/man5/sshd_config.5.html) lists which keywords `Match` accepts.

```bash
# the keywords, /^ *Match jumps to the block, and the names sshd uses now
man sshd_config
sshd -T | grep -iE "x11|passwordauth|banner"

# global settings, then the per-user ones at the end
vim /etc/ssh/sshd_config.d/99-custom.conf

# X11Forwarding no
# PasswordAuthentication no
# Match User marta
#     PasswordAuthentication yes
# Match User marta,cilla
#     Banner /etc/ssh/sshd-banner

# syntax, then the result for each user
sshd -t
sshd -T -C user=marta | grep -iE "passwordauth|banner"
sshd -T -C user=root | grep -iE "passwordauth|banner"

# apply and test from another server
systemctl restart ssh
ssh cilla@data-002
```

**» Task: Configure a static address that survives a reboot**

`ip addr` and `ip route` show and change the live state, which is lost on reboot, while [Netplan](https://netplan.readthedocs.io/) on Ubuntu or `nmcli` on Red Hat systems make it permanent. Names resolve through `/etc/hosts` first and then DNS, shown by `resolvectl status`.

```bash
# the YAML reference with examples, and the syntax of ip addr
man netplan
ip addr help
```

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

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Rules with numbers | `iptables -L -n --line-numbers`, `-t nat` for the nat table |
| Close a port | `iptables -A INPUT -i eth0 -p tcp --dport <port> -j DROP` |
| Redirect a port | `-t nat -A PREROUTING ... -j REDIRECT --to-ports <port>` |
| Allow one source only | `ACCEPT` with `-s <ip>` first, then `DROP` |
| Block outgoing traffic | `iptables -A OUTPUT -d <ip> -j DROP` |
| Rule order | The first match wins, `-I` inserts at the top |
| No rule matches | The chain's policy applies, set with `-P` |
| Delete a rule | `iptables -D <chain> <number>` |
| Filter redirected traffic | Match the new port in `INPUT` |
| Test a filter | From another server, not `localhost` |
| Persist iptables rules | `netfilter-persistent save` |
| Allow a port with UFW | `ufw allow 22/tcp`, `ufw enable` |
| NTP servers | `NTP=` and `FallbackNTP=` in `/etc/systemd/timesyncd.conf` |
| Time sync status | `timedatectl timesync-status` |
| Nginx load balancing | `upstream` block, round robin by default |
| Enable an Nginx site | Link from `sites-available` to `sites-enabled` |
| Check Nginx config | `nginx -t` |
| sshd drop-in | `/etc/ssh/sshd_config.d/*.conf`, the first value wins |
| sshd per user | `Match User <a>,<b>` at the end of the file |
| Effective sshd config | `sshd -T -C user=<name>` |
| Disable root SSH | `PermitRootLogin no`, then restart `ssh` |
| Temporary address | `ip addr add 192.0.2.10/24 dev eth1` |
| Temporary route | `ip route add 203.0.113.0/24 via 192.0.2.1` |
| Persistent config on Ubuntu | Netplan in `/etc/netplan/`, then `netplan apply` |
| Persistent config on Red Hat | `nmcli connection modify` then `up` |
| Hostname | `hostnamectl set-hostname <name>` |
| DNS servers in use | `resolvectl status` |
| Listening ports | `ss -tulpn` |
| Allow forwarding | `net.ipv4.ip_forward = 1` |

(lfcs-storage)=
## Storage (20%)

> *LVM Lets a Filesystem Grow Without a New Partition*

Storage is turning disks into usable, persistent filesystems. `lsblk -f` shows each disk with its filesystem and mount point, and `df -h` shows how full each one is.

**» Task: Format and mount a disk, and clean up the fullest one**

```bash
# the filesystems mkfs can create, and the fields of fstab
ls /sbin/mkfs.*
man 5 fstab

# disks, filesystems, and mount points
lsblk -f
df -h

# format, mount, and create the file
mkfs.ext4 /dev/vdb
mkdir -p /mnt/backup
mount /dev/vdb /mnt/backup
touch /mnt/backup/completed

# empty a directory including its hidden files, which rm dir/* skips
find /mnt/data1/.trash -mindepth 1 -delete
```

An entry in `/etc/fstab`, by the UUID from `blkid`, keeps the mount after reboot, and `mount -a` tests it without rebooting.

**» Task: Unmount a disk that a process is holding**

`umount` fails with "target is busy" while a process has a file open on that filesystem, including the binary it runs from. `lsof` or `fuser` names the process, and stopping it frees the disk.

```bash
# every column name ps accepts in -o
ps L | grep -iE "rss|vsz"

# the process using more memory, RSS and VSZ in KiB
ps -eo pid,rss,vsz,args --sort=-rss | grep dark-matter

# the disk its binary is on
df -h /mnt/app-01

# who holds the filesystem, then stop it and unmount
lsof /mnt/app-01
kill <pid>
umount /mnt/app-01
```

**» Task: Move a disk to a new volume group and create a logical volume**

[LVM](https://man7.org/linux/man-pages/man8/lvm.8.html) adds a layer between disks and filesystems. Physical volumes (PVs) join into a volume group (VG), and logical volumes (LVs) are cut from it. A PV leaves its VG with `vgreduce` only when no LV uses it, and `pvmove` moves the data off first if one does.

```bash
# every LVM command, and the size and name flags of lvcreate
man lvm
lvcreate --help | grep -iE "size|name"

# which disks belong to which VG
pvs
vgs

# remove the disk from one VG and create another with it
vgreduce vol1 /dev/vdh
vgcreate vol2 /dev/vdh

# 50M volume, rounded up to the extent size, then format it
lvcreate -L 50M -n p1 vol2
lvs
mkfs.ext4 /dev/vol2/p1

# grow it later together with its filesystem
lvextend -r -L 70M /dev/vol2/p1
```

**» Task: Mount a remote directory over SSHFS and share one over NFS**

SSHFS mounts a directory from another server over SSH, and `allow_other` lets every user on the machine use it, not only the one who mounted it. NFS shares are declared in `/etc/exports`, whose comments show the syntax, and `exportfs -ra` applies them without restarting the server.

```bash
# the export syntax, from the file comments and the manual
grep '^#' /etc/exports
man 5 exports

# read-write SSHFS mount open to every user
mkdir -p /mnt/app-srv1/data
sshfs -o allow_other,rw app-srv1:/data /mnt/app-srv1/data
touch /mnt/app-srv1/data/test

# export read-only to a network, then apply and list
echo "/nfs/share 192.168.10.0/24(ro,sync,no_subtree_check)" >> /etc/exports
exportfs -ra
showmount -e localhost

# on the client, mount it and check that writes fail
mkdir -p /nfs/terminal/share
mount -t nfs terminal:/nfs/share /nfs/terminal/share
touch /nfs/terminal/share/test
```

**RAID** with `mdadm` combines disks for redundancy or speed, and swap is created with `mkswap` and turned on with `swapon`.

**Exam Cue**

| Exam cue | What to remember |
| --- | --- |
| Block devices and filesystems | `lsblk -f` |
| UUID of a filesystem | `blkid` |
| Usage per disk | `df -h`, `du -sh <dir>` per directory |
| Format ext4 | `mkfs.ext4 /dev/vdX` or `mkfs -t ext4` |
| Empty a directory with hidden files | `find <dir> -mindepth 1 -delete` |
| fstab fields | Device, mount point, type, options, dump, fsck order |
| Test fstab without reboot | `mount -a` |
| Process using more memory | `ps -eo pid,rss,vsz,args --sort=-rss` |
| Target is busy | `lsof <mountpoint>` or `fuser -vm <mountpoint>` |
| LVM order | `pvcreate`, `vgcreate`, `lvcreate` |
| Remove a disk from a VG | `vgreduce <vg> /dev/vdX`, `pvmove` first if it holds data |
| Create an LV | `lvcreate -L 50M -n <name> <vg>`, rounded to the extent size |
| LV path | `/dev/<vg>/<lv>` |
| Grow LV and filesystem | `lvextend -r -L +2G` |
| Add a disk to a VG | `vgextend <vg> /dev/vdX` |
| Shrink XFS | Not possible |
| Grow ext4 or XFS by hand | `resize2fs` or `xfs_growfs` |
| SSHFS for every user | `sshfs -o allow_other` |
| NFS export | `/etc/exports`, `exportfs -ra` |
| List NFS exports | `showmount -e <server>` |
| Mount NFS | `mount -t nfs server:/export /mnt` |
| Swap | `mkswap`, `swapon`, `swapon --show` |
| Software RAID | `mdadm --create /dev/md0 --level=1 --raid-devices=2 /dev/vdb /dev/vdc` |

(lfcs-cheatsheet)=
## Extra: LFCS Commands Cheatsheet

The commands that save time in every question, and where to find the syntax of each command and configuration file without leaving the terminal.

Most commands on the server carry their own help, so a forgotten flag takes seconds to look up. `--help` prints the options and is the fastest, piped into `grep` for the word you need. `man` has the full manual, where `/` searches inside the page and `n` jumps to the next match. When only a keyword comes to mind, `man -k` (the same as `apropos`) lists the pages that mention it.

The number before a page name picks the section, with 1 for commands, 5 for file formats, and 8 for admin commands, so `man 5 crontab` shows the file and `man crontab` the command. Shell builtins such as `ulimit` and `export` usually have no man page of their own, and `help ulimit` shows them instead. `/usr/share/doc/<package>` keeps READMEs and examples, and `ip` prints its own syntax with `ip route help`.

```bash
# connect to the server the task names, then become root
ssh data-001
sudo -i

# the options of a command, filtered to the word you need
docker run --help | grep -i memory
tar --help | grep -i exclude

# the full manual, /word searches, n goes to the next match, q quits
man find

# pages that mention a keyword, then the file format section of one
man -k timesync
man 5 crontab

# help for a shell builtin, and whether a name is a builtin or a binary
help ulimit
type ulimit

# syntax of an ip object, and an existing unit file to copy from
ip route help
systemctl cat ssh

# READMEs and examples shipped with a package
ls /usr/share/doc/<package>

# check a configuration before applying it
visudo -c
sshd -t
nginx -t

# list first, count, then act
find /srv -type f -size +10k | wc -l

# keep the original before editing a file in place
cp app.log app.log.bak
```

| What | Where the syntax is |
| --- | --- |
| System cron job | Comments at the top of `/etc/crontab`, `man 5 crontab` |
| NFS export | Comments in `/etc/exports`, `man 5 exports` |
| Resource limits | Examples at the bottom of `/etc/security/limits.conf` |
| sudo rule | `man 5 sudoers`, examples in `/etc/sudoers` |
| sshd and `Match` | `man sshd_config` |
| Time sync | `man timesyncd.conf` |
| Nginx site | An existing file in `/etc/nginx/sites-available` |
| iptables match and target options | `man iptables-extensions` |
| Netplan | `man netplan` |
| Unit file options | `man systemd.service`, or `systemctl cat <unit>` for one that exists |
| Regex syntax for `grep -E` and `sed -E` | `man 7 regex` |
| A shell builtin such as `ulimit` | `help <builtin>` |
| Options of an `ip` object | `ip <object> help`, such as `ip addr help` |
| Package examples | `/usr/share/doc/<package>` |

## References

- [Linux Foundation Certified System Administrator (LFCS) (Linux Foundation)](https://training.linuxfoundation.org/certification/linux-foundation-certified-sysadmin-lfcs/)
- [Prep Course Linux Foundation Certified System Administrator (LFCS) (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Linux-Foundation-Certified-System-Administrator-LFCS-Certification/index)
- [Prerequisites, Exam Objectives and Details (KodeKloud)](https://notes.kodekloud.com/docs/Prep-Course-Linux-Foundation-Certified-System-Administrator-LFCS-Certification/Introduction/Prerequisites-Exam-Objectives-and-Details/page)
- [KodeKloud Notes MCP Server (KodeKloud)](https://notes.kodekloud.com/mcp)
- [chmod (man7.org)](https://man7.org/linux/man-pages/man1/chmod.1.html)
- [find (man7.org)](https://man7.org/linux/man-pages/man1/find.1.html)
- [tar (man7.org)](https://man7.org/linux/man-pages/man1/tar.1.html)
- [git-grep (Git)](https://git-scm.com/docs/git-grep)
- [setfacl (man7.org)](https://man7.org/linux/man-pages/man1/setfacl.1.html)
- [sudoers (man7.org)](https://man7.org/linux/man-pages/man5/sudoers.5.html)
- [limits.conf (man7.org)](https://man7.org/linux/man-pages/man5/limits.conf.5.html)
- [systemctl (systemd)](https://www.freedesktop.org/software/systemd/man/latest/systemctl.html)
- [systemd.unit (systemd)](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html)
- [crontab (man7.org)](https://man7.org/linux/man-pages/man5/crontab.5.html)
- [docker container run (Docker)](https://docs.docker.com/reference/cli/docker/container/run/)
- [strace (man7.org)](https://man7.org/linux/man-pages/man1/strace.1.html)
- [iptables (man7.org)](https://man7.org/linux/man-pages/man8/iptables.8.html)
- [iptables-extensions (man7.org)](https://man7.org/linux/man-pages/man8/iptables-extensions.8.html)
- [ufw (Ubuntu Manpages)](https://manpages.ubuntu.com/manpages/noble/man8/ufw.8.html)
- [timesyncd.conf (systemd)](https://www.freedesktop.org/software/systemd/man/latest/timesyncd.conf.html)
- [HTTP Load Balancing (Nginx)](https://nginx.org/en/docs/http/load_balancing.html)
- [sshd_config (man7.org)](https://man7.org/linux/man-pages/man5/sshd_config.5.html)
- [Netplan Documentation (Netplan)](https://netplan.readthedocs.io/)
- [lvm (man7.org)](https://man7.org/linux/man-pages/man8/lvm.8.html)
- [vgreduce (man7.org)](https://man7.org/linux/man-pages/man8/vgreduce.8.html)
- [fstab (man7.org)](https://man7.org/linux/man-pages/man5/fstab.5.html)
- [sshfs (man7.org)](https://man7.org/linux/man-pages/man1/sshfs.1.html)
- [exports (man7.org)](https://man7.org/linux/man-pages/man5/exports.5.html)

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
      "headline": "LFCS Exam Revision: Linux Foundation Certified System Administrator",
      "description": "My revision notes for the Linux Foundation Certified System Administrator (LFCS) exam, one section per domain, organized around the tasks the exam asks, with the fastest command or configuration example for each one, from find and cron to iptables and LVM.",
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
        {"@type": "ListItem", "position": 3, "name": "LFCS Exam Revision: Linux Foundation Certified System Administrator"}
      ]
    }
  ]
}
</script>
```
