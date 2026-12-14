<?php
/**
 * Unique index on return_application.reap_registrationno.
 *
 * Why: the running number is composed from MAX(number) for a station + period. Without a
 * unique constraint, two concurrent submits read the same MAX and both write the same
 * number. An existence loop in PHP cannot prevent that; only the database can.
 *
 * Safety: this migration refuses to run when duplicates already exist, and prints them.
 * Adding an index to a large legacy table is an online DDL operation in MySQL 5.7+, but it
 * still needs a DBA watching on production — run it in a maintenance window, not from CI.
 */

use yii\db\Migration;
use yii\db\Query;

class m261209_000000_add_unique_index_to_reap_registrationno extends Migration
{
    private const INDEX = 'ux_return_application_registrationno';

    public function safeUp()
    {
        $dupes = (new Query())
            ->select(['reap_registrationno', 'n' => 'COUNT(*)'])
            ->from('return_application')
            ->where(['not', ['reap_registrationno' => null]])
            ->andWhere(['<>', 'reap_registrationno', ''])
            ->groupBy('reap_registrationno')
            ->having('COUNT(*) > 1')
            ->limit(20)
            ->all();

        if (!empty($dupes)) {
            echo "Refusing to add " . self::INDEX . ": duplicate registration numbers exist.\n";
            echo "Resolve these rows first (they are the output of the counter bug):\n";
            foreach ($dupes as $row) {
                echo "  {$row['reap_registrationno']}  x{$row['n']}\n";
            }

            return false;
        }

        $this->createIndex(self::INDEX, 'return_application', 'reap_registrationno', true);
        echo "Created " . self::INDEX . " (unique).\n";

        return true;
    }

    public function safeDown()
    {
        $this->dropIndex(self::INDEX, 'return_application');

        return true;
    }
}
