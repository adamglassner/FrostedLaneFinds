; Frosted Lane Finds - standalone setup. Build: bash build.sh, then ISCC.exe /DGameVersion=<version> installer\FrostedLaneFindsSetup.iss
; (c) 2026 Ironite
#define GameName    "Frosted Lane Finds"
#define Bundle      "FrostedLaneFinds"
#define Exe         "FrostedLaneFinds.exe"
#ifndef GameVersion
  #define GameVersion "1.0.0"
#endif
#define AppGuid     "{{0CDAF95D-C9D2-4391-94BD-0E5A925181B4}"
#define Art         "frostedlane"
#define Tagline     "A winter hidden-object mystery. Search seven richly rendered places, solve eight puzzles, and find out who took the bell money."
#define SaveWhat    "Frosted Lane Finds progress and settings"
#include "GameSetup.iss"
