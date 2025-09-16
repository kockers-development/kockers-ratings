<?php
namespace App\GraphQl\Queries;

use App\Models\Items;

class ItemsQueries {
    public function getItems($_, array $args) {
        try{
            $items = Items::where(['subcategory_id' => $args['subcategory_id']])->get();
            return $items;

        } catch(\Exception $e) {
            throw new \Exception("Объект не найден");
        }

    }
}
