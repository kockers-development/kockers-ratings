<?php
namespace App\GraphQl\Queries;

use App\Models\Category;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Redis;

class CategoryQueries {
    public function getCategory() {
        return Category::all();
    }
    public function getPopularCategory($_, array $args) {
        // Берём последние 3 категории
        $categories = Category::with(['subcategory' => function ($query) {
            $query->with(['items' => function ($queryItems) {
                // Последние 8 объектов по дате создания
                $queryItems->orderBy('created_at', 'desc')->limit(8);
            }]);
        }])
            ->orderBy('created_at', 'desc')
            ->limit(3)
            ->get();

        // Формируем иконку для каждого объекта
        foreach ($categories as $category) {
            foreach ($category->subcategory as $sub) {
                foreach ($sub->items as $item) {
                    $avgResult = $item->getAvgResult();
                    switch (true) {
                        case $avgResult <= 5:
                            $item->icon = 'dirt';
                            break;
                        case $avgResult <= 10:
                            $item->icon = 'bronze';
                            break;
                        case $avgResult <= 15:
                            $item->icon = 'silver';
                            break;
                        case $avgResult <= 19:
                            $item->icon = 'gold';
                            break;
                        case $avgResult <= 22:
                            $item->icon = 'platinum';
                            break;
                        case $avgResult <= 25:
                            $item->icon = 'diamond';
                            break;
                    }
                }
            }
        }

        return $categories;
    }
}
