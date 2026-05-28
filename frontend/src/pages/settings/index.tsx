import Textaria from "@/shared/ui";
import Input from "@/shared/ui/Input";
import Switcher from "@/shared/ui/Switcher";
import NavigationSidebar from "@/widgets/NavigationSidebar";
import clsx from "clsx";
import React from "react";

interface Props {
  className?: string;
}

export const SettingsPage: React.FC<Props> = ({ className }) => {
  return (
    <main className={clsx('', className)}>
      <div className="container py-2.5 border-x border-gray-500">
        <div className="grid grid-cols-3">
          <NavigationSidebar />
          <div className="col-span-2 pl-2.5 border-l border-l-gray-500">
            <h1 className="text-[32px] font-bold mb-5">Настройки</h1>
            <div className="grid grid-cols-3 gap-2.5 my-2.5">
              <label >
                <div className="font-semibold text-[15px] mb-2.5">Api  key</div>
                <Input className="w-full" placeholder=" Плейсхолдер" />
              </label>
              <label >
                <div className="font-semibold text-[15px] mb-2.5">Ai провайдер</div>
                <Input className="w-full" placeholder=" Плейсхолдер" />
              </label>
              <label >
                <div className="font-semibold text-[15px] mb-2.5">Доступные модели</div>
                <Input className="w-full" placeholder=" Плейсхолдер" />
              </label>
            </div>
            <label className="my-2.5 block">
              <div className="font-semibold text-[15px] mb-2.5">Опишите ваш профиль</div>
              <Textaria placeholder="Плейсхолдер" />
            </label>
            <label className="my-2.5 block">
              <div className="font-semibold text-[15px] mb-2.5">Заполните информацию, на основе которой будет строится отклик</div>
              <Textaria placeholder="Плейсхолдер" />
            </label>
            <label className="my-2.5 block">
              <div className="font-semibold text-[15px] mb-2.5 flex items-center gap-5 justify-between">Ключевые слова, для фильтрации предложений о работе <Switcher /></div>
              <Textaria placeholder="Плейсхолдер" />
            </label>
            <div className="font-semibold text-[16px] mb-2.5">Цена</div>
            <div className="grid grid-cols-2 gap-2.5 my-2.5 p-2.5">
              <label >
                <div className="font-semibold text-[15px] mb-2.5">От</div>
                <Input className="w-full" placeholder=" Плейсхолдер" />
              </label>
              <label >
                <div className="font-semibold text-[15px] mb-2.5">До</div>
                <Input className="w-full" placeholder=" Плейсхолдер" />
              </label>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
};