<?php
namespace App\GraphQl\Queries;

use App\Models\Items;

class ItemsQueries {
    public function getItems($_, array $args) {
        try{
            $items = Items::where(['subcategory_id' => $args['subcategory_id']])->get();

            $items->map(function($item) {
                $avgResult = $item->getAvgResult();
                $item->avg_result = $avgResult;
                switch(true) {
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
                return $item;
            });
            return $items;
        } catch(\Exception $e) {
            throw new \Exception("Объект не найден" . $e->getMessage());
        }

    }
    public function getItem($_, array $args)
    {
        try {
            $items = Items::where(['id' => $args['id']])->get();

            $items->map(function ($item) {
                $avgResult = $item->getAvgResult();
                $item->avg_result = round($avgResult, 2);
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
                return $item;
            });
            return $items;
        } catch (\Exception $e) {
            throw new \Exception("Объект не найден" . $e->getMessage());
        }
    }

    public function getPopularItem() {
        return Items::with('subcategory.category')->latest()->limit(1)->get();
    }

    public function getLastItems($_, array $args) {
        $items = Items::where(['subcategory_id' => $args['subcategory_id']])->limit(8)->get();
        $items->map(function ($item) {
            $avgResult = $item->getAvgResult();
            $item->avg_result = round($avgResult, 2);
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
            return $item;
        });
        return $items;
    }
}
