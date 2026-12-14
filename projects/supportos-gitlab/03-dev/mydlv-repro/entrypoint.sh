#!/usr/bin/env bash
set -euo pipefail
cd /var/www/html

# vendor/ is not committed in the source export
if [ ! -d vendor ]; then
  echo "[repro] composer install"
  composer install --no-interaction --prefer-dist --no-progress --no-scripts \
    || composer install --no-interaction --prefer-dist --no-progress --no-scripts --ignore-platform-reqs
fi

# Yii advanced template: ./init generates www/index.php and the *-local.php configs
if [ ! -f www/index.php ]; then
  echo "[repro] php init --env=Development --overwrite=All"
  php init --env=Development --overwrite=All
fi

for d in runtime frontend/runtime backend/runtime www/assets console/runtime; do
  [ -d "$d" ] && chown -R www-data:www-data "$d" || true
done

exec apache2-foreground
