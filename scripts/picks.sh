#!/bin/bash
# Run from the top of the tree after repo sync
set -e
source build/envsetup.sh
# sm8850-devicetrees: ramoops console, smem-mailbox
# sm8850-modules: WLAN MAC from DMS
repopick 507927 518815 509163 509164
