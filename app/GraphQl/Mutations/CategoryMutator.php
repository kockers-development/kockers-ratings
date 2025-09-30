<?php
namespace App\GraphQl\Mutations;

use App\Models\Category;
use App\Rules\SmartUniqueTitle;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Redis;

class CategoryMutator {
    public function addCategory ($_, array $args) {
        try {
            $validated = validator($args, [
                'name' => ['required', 'string', new SmartUniqueTitle(table_name: 'categories', table_pluck: 'name')],
            ])->validate();

            $user = Auth::user();
            $key = "category:create:{$user->id}";

            $added = Redis::connection()->set($key, true, 'EX', 600, 'NX');

            if(!$added) {
                throw new \Exception("Вы недавно создавали категорию, подождите 10 минут");
            }

            $category = Category::create(['name' => $validated['name']]);

            Redis::del('categories_all');

            return $category;
        } catch(\Exception $e) {
            throw new \Exception("Ошибка при создании категории: ".$e->getMessage());
        }
    }

    public function deleteCategory ($_, array $args) {
        try {
            return Category::where('id', $args['id'])->delete() > 0;
        } catch(\Exception $e) {
            throw new \Exception("Категория не найдена");
        }
    }
}
