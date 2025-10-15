<?php
namespace App\GraphQl\Queries;

use App\Models\Items;

class ItemsQueries {
    public function getItems($_, array $args) {
        try{
            return Items::where(['subcategory_id' => $args['subcategory_id']])->get();
        } catch(\Exception $e) {
            throw new \Exception("Объект не найден" . $e->getMessage());
        }
    }
    public function getItem($_, array $args)
    {
        try {
            return Items::where(['id' => $args['id']])->get();
        } catch (\Exception $e) {
            throw new \Exception("Объект не найден" . $e->getMessage());
        }
    }

    public function getPopularItem() {
        return Items::with('subcategory.category')->latest()->limit(1)->get();
    }

    public function getLastItems($_, array $args) {
        return Items::where(['subcategory_id' => $args['subcategory_id']])->limit(8)->get();
    }
}
