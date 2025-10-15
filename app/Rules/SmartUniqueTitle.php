<?php

namespace App\Rules;

use Closure;
use Illuminate\Contracts\Validation\ValidationRule;
use Illuminate\Support\Facades\DB;

class SmartUniqueTitle implements ValidationRule
{
    protected int $levenshteinThreshold;
    protected float $similarTextThreshold;
    protected array $stopWords;

    protected string $table_name;
    protected string $table_pluck;

    // универсальные фильтры
    protected array $filters;

    protected array $numberWords = [
        'one'=>'1', 'two'=>'2', 'three'=>'3', 'four'=>'4', 'five'=>'5',
        'six'=>'6', 'seven'=>'7', 'eight'=>'8', 'nine'=>'9', 'ten'=>'10'
    ];

    public function __construct(
        string $table_name,
        string $table_pluck,
        array $filters = [],
        int $levenshteinThreshold = 3,
        float $similarTextThreshold = 70
    )
    {
        $this->levenshteinThreshold = $levenshteinThreshold;
        $this->similarTextThreshold = $similarTextThreshold;
        $this->table_name = $table_name;
        $this->table_pluck = $table_pluck;
        $this->filters = $filters;

        $this->stopWords = ['ep', 'feat', 'ft', 'part', 'часть', 'глава', 'series', 'nosphere'];
    }

    public function validate(string $attribute, mixed $value, Closure $fail): void
    {
        $newTokens = $this->normalizeAndTokenize($value);

        $query = DB::table($this->table_name)->select($this->table_pluck);

        // применяем фильтры (например category_id)
        foreach ($this->filters as $column => $filterValue) {
            $query->where($column, $filterValue);
        }

        $allObjects = $query->pluck($this->table_pluck)->toArray();

        foreach ($allObjects as $existingName) {
            $existingTokens = $this->normalizeAndTokenize($existingName);

            $commonTokens = array_intersect($newTokens, $existingTokens);
            $maxTokens = max(count($newTokens), count($existingTokens));
            $tokenSimilarity = ($maxTokens > 0) ? count($commonTokens) / $maxTokens * 100 : 0;

            $normalizedNew = implode(' ', $newTokens);
            $normalizedExisting = implode(' ', $existingTokens);

            $distance = levenshtein($normalizedNew, $normalizedExisting);
            similar_text($normalizedNew, $normalizedExisting, $percent);

            if ($tokenSimilarity >= 70 || $distance <= $this->levenshteinThreshold || $percent >= $this->similarTextThreshold) {
                $fail("Похожий объект уже существует: {$existingName}");
                return;
            }
        }
    }

    protected function normalizeAndTokenize(string $title): array
    {
        $title = mb_strtolower($title);

        // числа в слова → цифры
        foreach ($this->numberWords as $word => $digit) {
            $title = preg_replace('/\b' . preg_quote($word, '/') . '\b/', $digit, $title);
        }

        $title = preg_replace('/[^\p{L}\p{N}\s]/u', ' ', $title);
        $title = preg_replace('/\s+/', ' ', $title);

        $tokens = explode(' ', trim($title));

        $tokens = array_filter($tokens, fn($t) => !in_array($t, $this->stopWords));

        sort($tokens);

        return $tokens;
    }
}
