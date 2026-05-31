import Textaria from '@/shared/ui';
import Input from '@/shared/ui/Input';
import Select from '@/shared/ui/Select';
import Switcher from '@/shared/ui/Switcher';
import NavigationSidebar from '@/widgets/NavigationSidebar';
import clsx from 'clsx';
import React, { useState } from 'react';

interface Props {
  className?: string;
}

export const SettingsPage: React.FC<Props> = ({ className }) => {
  const [isSwitched, setIsSwitched] = useState(true);

  return (
    <main className={clsx('', className)}>
      <div className="container px-0 py-2.5 border-x border-gray-500 min-h-screen h-screen">
        <div className="flex flex-col-reverse md:grid h-full md:grid-cols-3 min-h-0">
          <NavigationSidebar />
          <div className="col-span-2 md:border-l border-l-gray-500 overflow-auto scrollbar-thin scrollbar-track-gray-500 scrollbar-thumb-gray-300/60 h-full min-h-0">
            <div className="px-2.5">
              <h1 className="text-[32px] font-bold mb-5">Настройки</h1>
              <div className="flex flex-col lg:grid lg:grid-cols-3 gap-2.5 my-2.5">
                <label>
                  <div className="font-semibold text-[15px] mb-2.5">
                    Api key
                  </div>
                  <Input className="w-full" placeholder=" Плейсхолдер" />
                </label>
                <label>
                  <div className="font-semibold text-[15px] mb-2.5">
                    Ai провайдер
                  </div>
                  <Select
                    className="w-full"
                    options={[
                      {
                        value: 'Выберите что-нибудь1',
                        label: 'Выберите что-нибудь1',
                      },
                      {
                        value: 'Выберите что-нибудь2',
                        label: 'Выберите что-нибудь2',
                      },
                      {
                        value: 'Выберите что-нибудь3',
                        label: 'Выберите что-нибудь3',
                      },
                    ]}
                  />
                </label>
                <label>
                  <div className="font-semibold text-[15px] mb-2.5">
                    Доступные модели
                  </div>
                  <Select
                    className="w-full"
                    options={[
                      {
                        value: 'Выберите что-нибудь1',
                        label: 'Выберите что-нибудь1',
                      },
                      {
                        value: 'Выберите что-нибудь2',
                        label: 'Выберите что-нибудь2',
                      },
                      {
                        value: 'Выберите что-нибудь3',
                        label: 'Выберите что-нибудь3',
                      },
                    ]}
                  />
                </label>
              </div>
              <label className="my-2.5 block">
                <div className="font-semibold text-[15px] mb-2.5">
                  Опишите ваш профиль
                </div>
                <Textaria placeholder="Плейсхолдер" />
              </label>
              <label className="my-2.5 block">
                <div className="font-semibold text-[15px] mb-2.5">
                  Заполните информацию, на основе которой будет строится отклик
                </div>
                <Textaria placeholder="Плейсхолдер" />
              </label>
              <div className="my-2.5">
                <div className="font-semibold text-[18px] mb-2.5 flex items-center gap-5 justify-between">
                  Ai фильтрация{' '}
                  <Switcher onClick={() => setIsSwitched(!isSwitched)} />
                </div>
                {isSwitched ? (
                  <>
                    <div className="font-semibold text-[15px] mb-2.5">
                      Поиск по ключевым словам
                    </div>
                    <label>
                      <Textaria placeholder="Ключевые слова, для фильтрации предложений о работе" />
                    </label>
                  </>
                ) : (
                  <>
                    <div className="font-semibold text-[15px] mb-2.5">
                      Поиск с ИИ
                    </div>
                    <div className="flex flex-col lg:grid lg:grid-cols-3 gap-2.5 my-2.5">
                      <label>
                        <div className="font-semibold text-[15px] mb-2.5">
                          Api key
                        </div>
                        <Input className="w-full" placeholder=" Плейсхолдер" />
                      </label>
                      <label>
                        <div className="font-semibold text-[15px] mb-2.5">
                          Ai провайдер
                        </div>
                        <Select
                          className="w-full"
                          options={[
                            {
                              value: 'Выберите что-нибудь1',
                              label: 'Выберите что-нибудь1',
                            },
                            {
                              value: 'Выберите что-нибудь2',
                              label: 'Выберите что-нибудь2',
                            },
                            {
                              value: 'Выберите что-нибудь3',
                              label: 'Выберите что-нибудь3',
                            },
                          ]}
                        />
                      </label>
                      <label>
                        <div className="font-semibold text-[15px] mb-2.5">
                          Доступные модели
                        </div>
                        <Select
                          className="w-full"
                          options={[
                            {
                              value: 'Выберите что-нибудь1',
                              label: 'Выберите что-нибудь1',
                            },
                            {
                              value: 'Выберите что-нибудь2',
                              label: 'Выберите что-нибудь2',
                            },
                            {
                              value: 'Выберите что-нибудь3',
                              label: 'Выберите что-нибудь3',
                            },
                          ]}
                        />
                      </label>
                    </div>
                    <label className="block">
                      <Textaria placeholder="ИИ промпт" />
                    </label>
                  </>
                )}
              </div>
              <div className="font-semibold text-[16px] mb-2.5">Цена</div>
              <div className="flex gap-2.5 my-2.5 lg:p-2.5">
                <label className="w-full">
                  <div className="font-semibold text-[15px] mb-2.5">От</div>
                  <Input className="w-full" placeholder=" Плейсхолдер" />
                </label>
                <label className="w-full">
                  <div className="font-semibold text-[15px] mb-2.5">До</div>
                  <Input className="w-full" placeholder=" Плейсхолдер" />
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
};
