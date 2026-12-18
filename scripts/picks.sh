#!/bin/bash
# Run from the top of the tree after repo sync
set -e
source build/envsetup.sh
# sm8850-devicetrees: ramoops console (abandoned, debug aid), smem-mailbox
# sm8850-modules: factory Wi-Fi MAC from DMS
# lineage-sdk: catch unsupported LiveDisplay HAL calls
repopick 507927 518815 509163 509164 518814
# Aperture: slow motion (testing on macan)
repopick 512479 512054 512330
# Local patches not on Gerrit yet
patches="$(dirname "$(readlink -f "$0")")/../patches"
git -C hardware/oplus am -3 "$patches"/hardware_oplus/*.patch
