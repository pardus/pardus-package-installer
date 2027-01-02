#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Jan 24 14:58:17 2020

@author: fatih
"""
import apt_pkg
import os
import subprocess
import sys


def main():
    def check_package_size(debianpackage, expected_size):
        try:
            return os.path.isfile(debianpackage) and os.path.getsize(debianpackage) == expected_size
        except OSError:
            return False

    def dpkg_journal_dirty():
        try:
            status_file = apt_pkg.config.find_file("Dir::State::status")
            updates_dir = os.path.join(os.path.dirname(status_file), "updates")
            for name in os.listdir(updates_dir):
                if name and name[0] in "0123456789":
                    return True
        except OSError:
            pass
        return False

    def control_lock():
        apt_pkg.init_system()
        if dpkg_journal_dirty():
            return True
        try:
            apt_pkg.pkgsystem_lock()
        except SystemError:
            return False
        apt_pkg.pkgsystem_unlock()
        return True

    def install(debianpackage):
        return subprocess.call(["apt", "install", debianpackage, "-yq", "-o", "APT::Status-Fd=2",
                         "-o", "Dpkg::Options::=--force-confnew"],
                        env={**os.environ, 'DEBIAN_FRONTEND': 'noninteractive'})

    def reinstall(debianpackage):
        return subprocess.call(
            ["apt", "install", "--reinstall", "--allow-downgrades", debianpackage, "-yq", "-o", "APT::Status-Fd=2",
             "-o", "Dpkg::Options::=--force-confnew"],
            env={**os.environ, 'DEBIAN_FRONTEND': 'noninteractive'})

    def remove(packagename):
        return subprocess.call(["apt", "remove", "--purge", packagename, "-yq", "-o", "APT::Status-Fd=2",
                         "-o", "Dpkg::Options::=--force-confnew"],
                        env={**os.environ, 'DEBIAN_FRONTEND': 'noninteractive'})

    def downgrade(packagename):
        return subprocess.call(["apt", "install", "--allow-downgrades", packagename, "-yq", "-o", "APT::Status-Fd=2",
                         "-o", "Dpkg::Options::=--force-confnew"],
                        env={**os.environ, 'DEBIAN_FRONTEND': 'noninteractive'})

    if len(sys.argv) < 2:
        print("no argument passed")
        sys.exit(2)

    action = sys.argv[1]

    if action in ("install", "reinstall", "downgrade"):
        if len(sys.argv) != 4:
            print("invalid arguments")
            sys.exit(2)

        debianpackage = sys.argv[2]

        try:
            expected_size = int(sys.argv[3])
        except ValueError:
            print("invalid package size")
            sys.exit(3)

        if expected_size < 0:
            print("invalid package size")
            sys.exit(3)

    elif action == "remove":
        if len(sys.argv) != 3:
            print("invalid arguments")
            sys.exit(2)

    else:
        print("invalid action")
        sys.exit(2)

    if not control_lock():
        print("lock error")
        sys.exit(1)

    if action in ("install", "reinstall", "downgrade"):
        if not check_package_size(debianpackage, expected_size):
            print("package file size changed")
            sys.exit(3)

    if action == "install":
        result = install(debianpackage)
    elif action == "remove":
        result = remove(sys.argv[2])
    elif action == "reinstall":
        result = reinstall(debianpackage)
    elif action == "downgrade":
        result = downgrade(debianpackage)

    sys.exit(result)


if __name__ == "__main__":
    main()
