<?php
namespace App\GraphQl\Mutations;

use App\Models\Subcategory;
use App\Rules\SmartUniqueTitle;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Redis;

class SubcategoryMutator {
    public function addSubcategory ($_, array $args) {
        try {
            $user = Auth::user();

            $validated = validator($args, [
                'name' => ['required', 'string', new SmartUniqueTitle(table_name: 'subcategories', table_pluck: 'name', filters: ['category_id' => $args['category_id']])],
            ])->validate();

            $key = "subcategory:create:{$user->id}";
            $added = Redis::connection()->set($key, true, 'EX', 600, 'NX');

            if(!$added) {
                throw new \Exception("Вы недавно создавали подкатегорию, подождите 10 минут");
            }

            $subcategory = Subcategory::create(['name' => $validated['name'], "category_id" => $args['category_id']]);
            return $subcategory;
        } catch(\Exception $e) {
            throw new \Exception("Ошибка при создании подкатегории: ".$e->getMessage());
        }
    }

    public function deleteSubcategory ($_, array $args) {
        try {
            return Subcategory::where('id', $args['id'])->delete() > 0;
        } catch(\Exception $e) {
            throw new \Exception("Подкатегория не найдена");
        }
    }
}
