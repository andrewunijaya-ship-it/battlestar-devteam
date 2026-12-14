<?php
/**
 * Repro override for common/config/db.php.
 *
 * The repository's own file points at localhost/root in the ghost copy (and at a
 * production DSN in the other copy of this codebase). Compose mounts this file
 * over it, read-only, so the container never touches a real database.
 */
return [
    'class' => 'yii\db\Connection',
    'dsn' => getenv('DB_DSN') ?: 'mysql:host=db;port=3306;dbname=jkdm',
    'username' => getenv('DB_USER') ?: 'root',
    'password' => getenv('DB_PASSWORD') ?: 'root',
    'charset' => 'utf8',
    'tablePrefix' => '',
];
