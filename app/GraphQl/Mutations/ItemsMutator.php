<?php
namespace App\GraphQl\Mutations;


use App\Models\Items;
use App\Models\Photo;
use App\Rules\SmartUniqueTitle;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;
use Illuminate\Http\UploadedFile;
use Intervention\Image\Drivers\Gd\Driver;
use Intervention\Image\ImageManager;
use Intervention\Image\Drivers\Gd\Encoders\JpegEncoder;

class ItemsMutator {
    public function addItems($_, array $args)
    {
        try {

            validator($args, [
                'title' => ['required', 'string', new SmartUniqueTitle(table_name: 'items', table_pluck: 'title',filters: ['subcategory_id' => $args['subcategory_id']] )],
            ])->validate();

            $photoId = null;

            /** @var UploadedFile|null $file */
            $file = $args['photo'] ?? null;

            if ($file instanceof UploadedFile) {
                $allowed = ['image/jpeg', 'image/png', 'image/webp'];
                if (!in_array($file->getMimeType(), $allowed)) {
                    throw new \Exception("file MimeType error");
                }

                $ext = $file->getClientOriginalExtension();
                $filename = Str::uuid() . '.' . $ext;

                $path = $file->storeAs('items', $filename, 'public');

                $thumbnailPath = 'items/thumbnails/' . $filename;

                $image = ImageManager::withDriver(Driver::class)->read($file->getRealPath());

                $image->cover(400,700);

                Storage::disk('public')->put($thumbnailPath, (string) $image->encode(new JpegEncoder(85)));

                $photo = Photo::create([
                    'id' => (string) Str::uuid(),
                    'path' => $path,
                    'thumbnail_path' => $thumbnailPath
                ]);

                $photoId = $photo->id;
            }

            $item = Items::create([
                'title' => $args['title'],
                'description' => $args['description'],
                'subcategory_id' => $args['subcategory_id'],
                'photo_id' => $photoId,
            ]);

            return $item;

        } catch (\Exception $e) {
            throw new \Exception("Item create error: " . $e->getMessage());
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
