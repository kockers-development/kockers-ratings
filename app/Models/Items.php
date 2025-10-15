<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Concerns\HasUuids;
use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;
use Illuminate\Notifications\Notifiable;
use Laravel\Sanctum\HasApiTokens;

class Items extends Model
{
    /** @use HasFactory<\Database\Factories\UserFactory> */
    use HasApiTokens, HasFactory, Notifiable, HasUuids;

    protected $keyType = 'string';
    public $incrementing = false;

    protected $fillable = [
        'title',
        'description',
        'subcategory_id',
        'photo_id',
    ];

    protected $appends = [
        'avg_result',
        'avg_attributes',
        'icon'
    ];

    public function subcategory() {
        return $this->belongsTo(Subcategory::class, 'subcategory_id', 'id');
    }

    public function photo()
    {
        return $this->belongsTo(Photo::class, 'photo_id', 'id');
    }

    public function ratings()
    {
        return $this->hasMany(Rating::class, 'item_id', 'id');
    }

    public function getAvgResult()
    {
        return round($this->ratings()->avg('result'), 2) ?? 0;
    }

    public function getAvgRatingsAttribute() {
        $fields = ['idea', 'quality', 'emotion', 'structure', 'meaning', 're_experience', 'impression'];
        $averages = [];
        foreach ($fields as $field) {
            $averages[$field] = round($this->ratings()->avg($field), 2);
        }
        return $averages;
    }

    public function getAvgAttributesAttribute() {
        return $this->getAvgRatingsAttribute();
    }

    public function getIconAttribute() {
        $avgResult = $this->getAvgResult();
        switch(true) {
            case $avgResult <= 5:
                return 'dirt';
            case $avgResult <= 10:
                return 'bronze';
            case $avgResult <= 15:
                return 'silver';
            case $avgResult <= 19:
                return 'gold';
            case $avgResult <= 22:
                return 'platinum';
            case $avgResult <= 25:
                return 'diamond';
            default:
                return 'dirt';
        }
    }

}
