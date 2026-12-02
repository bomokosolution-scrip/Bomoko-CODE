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

# 3) nom affiché : "Code on the Go" -> "Bomoko CODE" (textes uniquement)
grep -rlI --include=*.kt --include=*.java --include=strings.xml -E "Code [Oo]n [Tt]he [Gg]o" \
  --exclude-dir=build --exclude-dir=.git --exclude-dir=androidTest --exclude-dir=test --exclude-dir=testing . \
  | xargs -r perl -pi -e 's/Code [Oo]n [Tt]he [Gg]o/Bomoko CODE/g'

# 3a) BuildInfo.PACKAGE_NAME -> identifiant réel de l'application, SAUF dans gradle-plugin
#     (le plugin Gradle garde l'ancien identifiant : c'est son nom de plugin)
grep -rlI --include=*.kt --include=*.java -e "BuildInfo.PACKAGE_NAME" \
  --exclude-dir=build --exclude-dir=.git --exclude-dir=test --exclude-dir=androidTest --exclude-dir=testing --exclude-dir=gradle-plugin . \
  | xargs -r perl -pi -e 's/\$\{BuildInfo\.PACKAGE_NAME\}/$ENV{NEW}/g; s/BuildInfo\.PACKAGE_NAME/"$ENV{NEW}"/g'

# 3c) dossier des projets : CodeOnTheGoProjects -> BomokoCODE
perl -pi -e 's/"CodeOnTheGoProjects"/"BomokoCODE"/' common/src/main/java/com/itsaky/androidide/utils/Environment.java
grep -q '"BomokoCODE"' common/src/main/java/com/itsaky/androidide/utils/Environment.java || { echo "PROJECTS_FOLDER non modifié"; exit 1; }
grep -rlI --include=strings.xml "CodeOnTheGoProjects" --exclude-dir=build --exclude-dir=.git . | xargs -r perl -pi -e 's/CodeOnTheGoProjects/BomokoCODE/g'

# 3b) supprimer l'avis "le package va changer" (hérité de l'application d'origine)
perl -0pi -e 's/(private fun shouldShowPackageNameChangeDialog\(\): Boolean \{\n)/$1\t\tif (true) return false\n/' \
  app/src/main/java/com/itsaky/androidide/activities/MainActivity.kt
grep -q "if (true) return false" app/src/main/java/com/itsaky/androidide/activities/MainActivity.kt || { echo "MainActivity non modifié"; exit 1; }

# 4) google-services factice : client pour le nouvel identifiant
perl -pi -e 's#"com\.bomoko\.code"#"$ENV{NEW}"#' app/google-services.json
echo "Package renommé en $NEW"
