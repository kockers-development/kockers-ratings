<?php
namespace App\GraphQl\Mutations;

use App\Models\Items;

class ItemsMutator {
    public function addItems ($_, array $args) {
        try {
            $items = Items::create([
                'title' => $args['title'],
                'description' => $args['description'],
                'subcategory_id' => $args['subcategory_id'],
            ]);
            return $items;
        } catch(\Exception $e) {
            throw new \Exception("Ошибка при создании объекта");
        }
    }

    public function deleteItems ($_, array $args) {
        try {
            return Items::where('id', $args['id'])->delete() > 0;
        } catch(\Exception $e) {
            throw new \Exception("Объект не найден");
        }
    }
}
