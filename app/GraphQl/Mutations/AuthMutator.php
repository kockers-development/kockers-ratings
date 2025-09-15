<?php

namespace App\GraphQl\Mutations;

use App\Models\User;
use GraphQL\Error\Error;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Str;

class AuthMutator {
    public function register($_, array $args){
        try {
            $user = User::create([
                'username' => $args['username'],
                'email' => $args['email'],
                'password' => $args['password'],
            ]);

            $token = $user->createToken('auth_token')->plainTextToken;

            return [
                'user' => $user,
                'token' => $token,
            ];
        } catch (\Exception $e) {
            throw new Error($e->getMessage());
        }
    }
    public function login($_, array $args){
        if (!Auth::attempt(['email' => $args['email'], 'password' => $args['password']])) {
            throw new \Exception("Неверные почта или пароль");
        }
        $user = Auth::user();
        $token = $user->createToken('auth_token')->plainTextToken;
        return [
            'user' => $user,
            'token' => $token,
        ];
    }

    public function logout($_, array $args){
        $user = Auth::user();
        if ($user) {
            $user->tokens()->delete();
            return true;
        }
        return false;
    }

    public function refreshToken ($_, array $args){
        $user = Auth::user();

        $currentToken = $user->currentAccessToken();
        if ($currentToken) {
            $currentToken->delete();
        }

        $token = $user->createToken('auth_token')->plainTextToken;

        return [
            'user' => $user,
            'token' => $token,
        ];
    }
}
