#!/usr/bin/env bash
# Renomme l'identifiant d'application (même longueur obligatoire : 21 caractères)
set -euo pipefail
export OLD="com.itsaky.androidide"
export NEW="${1:-com.bomoko.codestudio}"
[ "${#OLD}" -eq "${#NEW}" ] || { echo "Le package doit faire exactement ${#OLD} caractères (reçu ${#NEW})"; exit 1; }

FILES=$(grep -rlI --include=*.kt --include=*.java --include=*.kts --include=*.xml --include=*.sh --include=*.json \
  --exclude-dir=build --exclude-dir=.git --exclude-dir=.gradle --exclude-dir=testing --exclude-dir=node_modules \
  -e "$OLD" . || true)

# 1) chemins en dur + permissions / autorités (jamais les noms de classes ni les "package ...")
echo "$FILES" | xargs perl -pi -e '
  s#(/data/(?:data|user/0)/)\Q$ENV{OLD}\E#$1$ENV{NEW}#g;
  s#\Q$ENV{OLD}\E(?=\.(?:permission\.|shizuku\.permission|shizuku"|documents|DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION))#$ENV{NEW}#g;
'

# 2) littéraux exacts "com.itsaky.androidide" (uniquement ces fichiers)
for f in \
  subprojects/sqlite-debugger/src/main/java/org/appdevforall/sqlitedebugger/EndpointBroadcast.kt \
  termux/termux-shared/src/main/java/com/termux/shared/termux/TermuxConstants.java \
  logsender/src/main/java/com/itsaky/androidide/logsender/LogSender.java \
  quickbuild/runtime/src/main/java/com/itsaky/androidide/quickbuild/runtime/QuickBuildClient.java \
  subprojects/sqlite-debugger/src/main/AndroidManifest.xml \
  logsender/src/main/AndroidManifest.xml \
  quickbuild/runtime/src/main/AndroidManifest.xml; do
  [ -f "$f" ] || { echo "Fichier introuvable : $f"; exit 1; }
  perl -pi -e 's#"\Q$ENV{OLD}\E"#"$ENV{NEW}"#g' "$f"
done

# 3) BuildInfo.PACKAGE_NAME suit le nouvel identifiant
perl -pi -e 's#"PACKAGE_NAME" to BuildConfig\.PACKAGE_NAME,#"PACKAGE_NAME" to ((project.findProperty("bomokoAppId") as String?) ?: BuildConfig.PACKAGE_NAME),#' build-info/build.gradle.kts
grep -q bomokoAppId build-info/build.gradle.kts || { echo "build-info non modifié"; exit 1; }

# 4) google-services factice : client pour le nouvel identifiant
perl -pi -e 's#"com\.bomoko\.code"#"$ENV{NEW}"#' app/google-services.json
echo "Package renommé en $NEW"
