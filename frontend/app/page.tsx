"use client";

import Image from "next/image";
import Link from "next/link";
import { useState } from "react";

export default function Home() {
  const [isLogin, setIsLogin] = useState(true);

  return (
    <main className="flex min-h-screen">
      <section className="hidden md:flex flex-col flex-1 bg-surface justify-center items-center p-12 text-center bg-pattern relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-t from-surface via-transparent to-transparent z-10" />
        <div className="z-20 max-w-lg">
          <h1 className="text-5xl font-black font-headline text-on-surface mb-6 tracking-tighter">
            Avito.<span className="text-primary">tech</span>
          </h1>
          <p className="text-on-surface-variant font-medium text-lg text-balance">
           Бронь переговорки в пару кликов.
          </p>
        </div>
      </section>

      <section className="w-full md:w-1/2 bg-surface-container-lowest flex flex-col justify-center px-6 py-12 md:px-24">
        <div className="max-w-md w-full mx-auto">
          <div className="mb-10">
            <h2 className="font-headline text-3xl font-bold text-on-surface mb-2 tracking-tight">
              {isLogin ? "Вход в систему" : "Регистрация"}
            </h2>
            <p className="text-on-surface-variant text-sm">
              {isLogin ? "Введите свои данные для входа" : "Создайте аккаунт для бронирования переговорок"}
            </p>
          </div>
          
          <div className="flex bg-surface-container rounded-xl p-1 mb-8">
            <button 
              onClick={() => setIsLogin(true)}
              className={`flex-1 py-2 text-sm font-bold rounded-lg transition-all ${isLogin ? 'bg-surface-container-lowest text-primary shadow-sm' : 'text-on-surface-variant'}`}
            >
              Вход
            </button>
            <button 
              onClick={() => setIsLogin(false)}
              className={`flex-1 py-2 text-sm font-bold rounded-lg transition-all ${!isLogin ? 'bg-surface-container-lowest text-primary shadow-sm' : 'text-on-surface-variant'}`}
            >
              Регистрация
            </button>
          </div>

          <form className="space-y-6">
            <div className="space-y-2">
              <label
                className="block text-xs font-bold uppercase tracking-wider text-on-surface-variant ml-1"
                htmlFor="email"
              >
                Корпоративная почта
              </label>
              <input
                className="w-full bg-surface-container border-0 rounded-xl px-4 py-4 text-on-surface placeholder:text-outline-variant focus:ring-2 focus:ring-primary transition-all"
                id="email"
                placeholder="name@avito.ru"
                type="email"
              />
            </div>
            
            {!isLogin && (
              <div className="space-y-2">
                <label
                  className="block text-xs font-bold uppercase tracking-wider text-on-surface-variant ml-1"
                  htmlFor="role"
                >
                  Роль
                </label>
                <select
                  className="w-full bg-surface-container border-0 rounded-xl px-4 py-4 text-on-surface focus:ring-2 focus:ring-primary transition-all appearance-none"
                  id="role"
                >
                  <option value="user">Сотрудник</option>
                  <option value="admin">Администратор</option>
                </select>
              </div>
            )}

            <div className="space-y-2">
              <div className="flex justify-between items-center px-1">
                <label
                  className="text-xs font-bold uppercase tracking-wider text-on-surface-variant"
                  htmlFor="password"
                >
                  Пароль
                </label>
              </div>
              <div className="relative">
                <input
                  className="w-full bg-surface-container border-0 rounded-xl px-4 py-4 text-on-surface placeholder:text-outline-variant focus:ring-2 focus:ring-primary transition-all"
                  id="password"
                  type="password"
                  placeholder="********"
                />
              </div>
            </div>
            <div className="pt-4 space-y-4">
              <button
                className="w-full bg-primary text-white py-4 rounded-xl font-bold text-sm shadow-xl shadow-primary/20 hover:scale-[1.02] active:scale-[0.98] transition-all"
                type="button"
              >
                {isLogin ? "Войти" : "Зарегистрироваться"}
              </button>
            </div>
          </form>
        </div>
      </section>
    </main>
  );
}
