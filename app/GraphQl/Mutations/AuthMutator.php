<?php

namespace App\GraphQl\Mutations;

use App\Models\User;
use GraphQL\Error\Error;
use Illuminate\Support\Facades\Auth;
use Mockery\Exception;

class AuthMutator {
    public function register($_, array $args){
        try {
            $validator = validator($args, [
                'username' => ['required', 'string', 'unique:users,username'],
                'email' => ['required', 'email', 'unique:users,email' ],
                'password' => ['required', 'string', 'min:8'],
            ])->validate();

            $user = User::create([
                'username' => $validator['username'],
                'email' => $validator['email'],
                'password' => $validator['password'],
            ]);

            return $user;
        } catch (\Exception $e) {
            throw new Error("Ошибка регистрации: ".$e->getMessage());
        }
    }
    public function login($_, array $args){
        try {
            $validator = validator($args, [
                'email' => ['required', 'email'],
                'password' => ['required', 'string', 'min:8'],
            ])->validate();

            if (!Auth::attempt(['email' => $validator['email'], 'password' => $validator['password']])) {
                throw new \Exception("Неверные почта или пароль");
            }

            $user = Auth::user();
            $token = $user->createToken('auth_token')->plainTextToken;
            return [
                'user' => $user,
                'token' => $token,
            ];
        } catch (Exception $e){
            throw new Error("Ошибка аторизации: ".$e->getMessage());
        }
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
