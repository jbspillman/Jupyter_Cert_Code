#!/usr/bin/env bash
# Run as root


################################################################################
# NetApp ONTAP 9.16.1P1
# vers=3
mkdir -p /mnt/tmp/mint01/ontap_nfs3_0004K
mount -t nfs -o rw,vers=3,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0004K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0008K
mount -t nfs -o rw,vers=3,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0008K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0016K
mount -t nfs -o rw,vers=3,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0016K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0032K
mount -t nfs -o rw,vers=3,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0032K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0064K
mount -t nfs -o rw,vers=3,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0064K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0128K
mount -t nfs -o rw,vers=3,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0128K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0256K
mount -t nfs -o rw,vers=3,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0256K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_0512K
mount -t nfs -o rw,vers=3,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_0512K

mkdir -p /mnt/tmp/mint01/ontap_nfs3_1024K
mount -t nfs -o rw,vers=3,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime nfs-int.lab.home.net:/nfs01_v3 /mnt/tmp/mint01/ontap_nfs3_1024K


# vers=4.2 nconnect=1
mkdir -p /mnt/tmp/mint01/ontap_nfs4_0004K_nc01
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0004K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0008K_nc01
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0008K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0016K_nc01
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0016K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0032K_nc01
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0032K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0064K_nc01
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0064K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0128K_nc01
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0128K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0256K_nc01
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0256K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0512K_nc01
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0512K_nc01

mkdir -p /mnt/tmp/mint01/ontap_nfs4_1024K_nc01
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_1024K_nc01


# vers=4.2 nconnect=4
mkdir -p /mnt/tmp/mint01/ontap_nfs4_0004K_nc04
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0004K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0008K_nc04
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0008K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0016K_nc04
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0016K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0032K_nc04
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0032K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0064K_nc04
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0064K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0128K_nc04
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0128K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0256K_nc04
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0256K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0512K_nc04
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0512K_nc04

mkdir -p /mnt/tmp/mint01/ontap_nfs4_1024K_nc04
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_1024K_nc04


# vers=4.2 nconnect=8
mkdir -p /mnt/tmp/mint01/ontap_nfs4_0004K_nc08
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0004K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0008K_nc08
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0008K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0016K_nc08
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0016K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0032K_nc08
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0032K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0064K_nc08
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0064K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0128K_nc08
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0128K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0256K_nc08
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0256K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0512K_nc08
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0512K_nc08

mkdir -p /mnt/tmp/mint01/ontap_nfs4_1024K_nc08
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_1024K_nc08


# vers=4.2 nconnect=16
mkdir -p /mnt/tmp/mint01/ontap_nfs4_0004K_nc16
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0004K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0008K_nc16
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0008K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0016K_nc16
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0016K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0032K_nc16
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0032K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0064K_nc16
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0064K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0128K_nc16
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0128K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0256K_nc16
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0256K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_0512K_nc16
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_0512K_nc16

mkdir -p /mnt/tmp/mint01/ontap_nfs4_1024K_nc16
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 nfs-int.lab.home.net:/nfs01_v4 /mnt/tmp/mint01/ontap_nfs4_1024K_nc16


################################################################################
# Dell OneFS 9.10
# vers=3
mkdir -p /mnt/tmp/mint01/onefs_nfs3_0004K
mount -t nfs -o rw,vers=3,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0004K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0008K
mount -t nfs -o rw,vers=3,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0008K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0016K
mount -t nfs -o rw,vers=3,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0016K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0032K
mount -t nfs -o rw,vers=3,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0032K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0064K
mount -t nfs -o rw,vers=3,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0064K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0128K
mount -t nfs -o rw,vers=3,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0128K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0256K
mount -t nfs -o rw,vers=3,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0256K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_0512K
mount -t nfs -o rw,vers=3,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_0512K

mkdir -p /mnt/tmp/mint01/onefs_nfs3_1024K
mount -t nfs -o rw,vers=3,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime zone01.onefs01.lab.home.net:/ifs/zone01/nfs3 /mnt/tmp/mint01/onefs_nfs3_1024K


# vers=4.2 nconnect=1
mkdir -p /mnt/tmp/mint01/onefs_nfs4_0004K_nc01
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0004K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0008K_nc01
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0008K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0016K_nc01
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0016K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0032K_nc01
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0032K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0064K_nc01
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0064K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0128K_nc01
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0128K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0256K_nc01
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0256K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0512K_nc01
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0512K_nc01

mkdir -p /mnt/tmp/mint01/onefs_nfs4_1024K_nc01
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=1 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_1024K_nc01


# vers=4.2 nconnect=4
mkdir -p /mnt/tmp/mint01/onefs_nfs4_0004K_nc04
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0004K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0008K_nc04
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0008K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0016K_nc04
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0016K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0032K_nc04
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0032K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0064K_nc04
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0064K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0128K_nc04
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0128K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0256K_nc04
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0256K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0512K_nc04
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0512K_nc04

mkdir -p /mnt/tmp/mint01/onefs_nfs4_1024K_nc04
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=4 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_1024K_nc04


# vers=4.2 nconnect=8
mkdir -p /mnt/tmp/mint01/onefs_nfs4_0004K_nc08
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0004K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0008K_nc08
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0008K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0016K_nc08
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0016K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0032K_nc08
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0032K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0064K_nc08
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0064K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0128K_nc08
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0128K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0256K_nc08
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0256K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0512K_nc08
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0512K_nc08

mkdir -p /mnt/tmp/mint01/onefs_nfs4_1024K_nc08
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=8 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_1024K_nc08


# vers=4.2 nconnect=16
mkdir -p /mnt/tmp/mint01/onefs_nfs4_0004K_nc16
mount -t nfs -o rw,vers=4.2,rsize=4096,wsize=4096,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0004K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0008K_nc16
mount -t nfs -o rw,vers=4.2,rsize=8192,wsize=8192,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0008K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0016K_nc16
mount -t nfs -o rw,vers=4.2,rsize=16384,wsize=16384,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0016K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0032K_nc16
mount -t nfs -o rw,vers=4.2,rsize=32768,wsize=32768,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0032K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0064K_nc16
mount -t nfs -o rw,vers=4.2,rsize=65536,wsize=65536,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0064K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0128K_nc16
mount -t nfs -o rw,vers=4.2,rsize=131072,wsize=131072,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0128K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0256K_nc16
mount -t nfs -o rw,vers=4.2,rsize=262144,wsize=262144,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0256K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_0512K_nc16
mount -t nfs -o rw,vers=4.2,rsize=524288,wsize=524288,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_0512K_nc16

mkdir -p /mnt/tmp/mint01/onefs_nfs4_1024K_nc16
mount -t nfs -o rw,vers=4.2,rsize=1048576,wsize=1048576,timeo=600,retrans=2,hard,intr,noatime,nconnect=16 zone01.onefs01.lab.home.net:/ifs/zone01/nfs4 /mnt/tmp/mint01/onefs_nfs4_1024K_nc16
