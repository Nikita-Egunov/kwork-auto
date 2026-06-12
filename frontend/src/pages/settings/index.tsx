import { useSettings } from '@/shared/api/hooks/useSettings';
import cn from '@/shared/lib';
import Textaria from '@/shared/ui';
import Input from '@/shared/ui/Input';
import Select from '@/shared/ui/Select';
import Switcher from '@/shared/ui/Switcher';
import NavigationSidebar from '@/widgets/NavigationSidebar';
import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

export const SettingsPage: React.FC = () => {
  const { error, getSettings, isLoading, patchSettings, settings, statusCode } = useSettings()
  const navigate = useNavigate()
  const [isInitialized, setIsInitialized] = useState(false);

  useEffect(() => {
    getSettings()
  }, [])

  const [isSwitched, setIsSwitched] = useState<boolean>(false);
  const [formData, setFormData] = useState({
    apiKey: '',
    aiProvider: '',
    availableModels: '',
    profileDescription: '',
    responseInfo: '',
    keywords: '',
    aiSearchApiKey: '',
    aiSearchProvider: '',
    aiSearchModels: '',
    aiPrompt: '',
    priceFrom: '',
    priceTo: '',
    score: '',
    isSwitched: false,
  });


  useEffect(() => {
    if (settings && !isInitialized) {
      setTimeout(() => {
        setFormData({
          apiKey: settings?.textAiCredentials?.apiKey || '',
          aiProvider: settings?.textAiCredentials?.provider || '',
          availableModels: settings?.textAiCredentials?.model || '',
          profileDescription: settings?.profile || '',
          responseInfo: settings?.userPrompt || '',
          keywords: settings?.filters?.keyWords || '',
          aiSearchApiKey: settings?.aiFilters?.aiCredentials?.apiKey || '',
          aiSearchProvider: settings?.aiFilters?.aiCredentials?.provider || '',
          aiSearchModels: settings?.aiFilters?.aiCredentials?.model || '',
          aiPrompt: settings?.aiFilters?.filterPromt || '',
          priceFrom: settings?.filters?.cost?.from?.toString() || '',
          priceTo: settings?.filters?.cost?.to?.toString() || '',
          score: settings.aiFilters.score?.toString() || '',
          isSwitched: settings?.useAiToFilter || false,
        });
      }, 0);
    }
  }, [settings, isInitialized]);

  useEffect(() => {
    if (settings && !isInitialized) {
      setTimeout(() => {
        setIsSwitched(settings?.useAiToFilter || false);
        setIsInitialized(true); // ВАЖНО: устанавливаем флаг инициализации
      }, 0);
    }
  }, [settings, isInitialized]);

  useEffect(() => {
    if (!isInitialized) return;
    const timer = setTimeout(() => {
      const dataToSend = {
        kworkCredentials: settings?.kworkCredentials || { login: '', password: '' },
        textAiCredentials: {
          apiKey: formData.apiKey,
          avalibleProviders: settings?.textAiCredentials.avalibleProviders || ['OpenAI', 'MistralAi', 'OpenRouter'],
          provider: formData.aiProvider,
          avalibleModels: settings?.textAiCredentials.avalibleModels || [],
          model: formData.availableModels,
        },
        profile: formData.profileDescription,
        systemPrompt: settings?.systemPrompt || '',
        userPrompt: formData.responseInfo,
        useAiToFilter: formData.isSwitched,
        filters: {
          keyWords: formData.keywords,
          cost: {
            from: Number(formData.priceFrom) || 0,
            to: Number(formData.priceTo) || 0,
          },
        },
        aiFilters: {
          aiCredentials: {
            apiKey: formData.aiSearchApiKey,
            avalibleProviders: settings?.aiFilters.aiCredentials.avalibleProviders || ['OpenAI', 'MistralAi', 'OpenRouter'],
            provider: formData.aiSearchProvider,
            avalibleModels: settings?.aiFilters.aiCredentials.avalibleModels || [],
            model: formData.aiSearchModels,
          },
          filterPromt: formData.aiPrompt,
          cost: {
            from: Number(formData.priceFrom) || 0,
            to: Number(formData.priceTo) || 0,
          },
          score: Number(formData.score) || 0,
        },
      };
      patchSettings(dataToSend);
    }, 3000);

    return () => clearTimeout(timer);
  }, [formData, isSwitched]);

  const handleTextApiProviderChange = (option: string) => {
    setFormData(prev => ({ ...prev, aiProvider: option }));
  }

  const handleAvailableModelsChange = (option: string) => {
    setFormData(prev => ({ ...prev, availableModels: option }));
  }

  const handleAiSearchProviderChange = (option: string) => {
    setFormData(prev => ({ ...prev, aiSearchProvider: option }));
  }

  const handleAiSearchModelsChange = (option: string) => {
    setFormData(prev => ({ ...prev, aiSearchModels: option }));
  }

  const handleClick = () => {
    localStorage.removeItem('token');
    navigate('/login')
  }


  if (isLoading) return (
    <Layout>
      <span className='w-8.75 h-8.75 animate-spin -translate-1/2 rounded-full absolute top-1/2 left-1/2 border-4 border-gray-500 border-l-gray-400'></span>
    </Layout>
  )

  if (error) return (
    <Layout>
      <div className='absolute -translate-1/2 top-1/2 left-1/2 space-y-2.5 flex flex-col justify-center items-center'>
        <p className='text-red-500'>{error}</p>
        {statusCode === 401 && (
          <button className='border rounded-2xl p-2.5 cursor-pointer' onClick={handleClick}>Залогиниться</button>
        )}
      </div>
    </Layout>
  )

  return (
    <Layout>
      <form action="">
        <div className="flex flex-col lg:grid lg:grid-cols-3 gap-2.5 my-2.5">
          <label>
            <div className="font-semibold text-[15px] mb-2.5">
              Api key
            </div>
            <Input
              name="apiKey"
              value={formData.apiKey}
              onChange={(e) => setFormData(prev => ({ ...prev, apiKey: e.target.value }))}
              className="w-full"
              placeholder="Плейсхолдер"
            />
          </label>
          <label>
            <div className="font-semibold text-[15px] mb-2.5">
              Ai провайдер
            </div>
            <Select
              onChange={handleTextApiProviderChange}
              value={formData.aiProvider}
              className="w-full"
              options={(settings?.textAiCredentials.avalibleProviders.map((provider) => ({
                value: provider,
                label: provider,
              }))) || []}
            />
          </label>
          <label>
            <div className="font-semibold text-[15px] mb-2.5">
              Доступные модели
            </div>
            <Select
              onChange={handleAvailableModelsChange}
              value={formData.availableModels}
              className="w-full"
              options={(settings?.textAiCredentials.avalibleModels.map((model) => ({
                value: model,
                label: model,
              })) || [])}
            />
          </label>
        </div>
        <label className="my-2.5 block">
          <div className="font-semibold text-[15px] mb-2.5">
            Опишите ваш профиль
          </div>
          <Textaria
            value={formData.profileDescription}
            onChange={(e) => setFormData(prev => ({ ...prev, profileDescription: e.target.value }))}
            placeholder="Плейсхолдер"
          />
        </label>
        <label className="my-2.5 block">
          <div className="font-semibold text-[15px] mb-2.5">
            Заполните информацию, на основе которой будет строится отклик
          </div>
          <Textaria
            value={formData.responseInfo}
            onChange={(e) => setFormData(prev => ({ ...prev, responseInfo: e.target.value }))}
            placeholder="Плейсхолдер"
          />
        </label>
        <div className="my-2.5">
          <div className="font-semibold text-[18px] mb-2.5 flex items-center gap-5 justify-between">
            Ai фильтрация{' '}
            <Switcher isSwitched={formData.isSwitched} onClick={() => {
              setFormData(prev => ({ ...prev, isSwitched: !formData.isSwitched }))
            }} />
          </div>
          {formData.isSwitched ? (
            <>
              <div className="font-semibold text-[15px] mb-2.5">
                Поиск с ИИ
              </div>
              <div className="flex flex-col lg:grid lg:grid-cols-3 gap-2.5 my-2.5">
                <label>
                  <div className="font-semibold text-[15px] mb-2.5">
                    Api key
                  </div>
                  <Input
                    name="aiSearchApiKey"
                    value={formData.aiSearchApiKey}
                    onChange={(e) => setFormData(prev => ({ ...prev, aiSearchApiKey: e.target.value }))}
                    className="w-full"
                    placeholder=" Плейсхолдер"
                  />
                </label>
                <label>
                  <div className="font-semibold text-[15px] mb-2.5">
                    Ai провайдер
                  </div>
                  <Select
                    onChange={handleAiSearchProviderChange}
                    value={formData.aiSearchProvider}
                    className="w-full"
                    options={(settings?.aiFilters.aiCredentials.avalibleProviders.map((provider) => ({
                      value: provider,
                      label: provider,
                    }))) || []}
                  />
                </label>
                <label>
                  <div className="font-semibold text-[15px] mb-2.5">
                    Доступные модели
                  </div>
                  <Select
                    onChange={handleAiSearchModelsChange}
                    value={formData.aiSearchModels}
                    className="w-full"
                    options={(settings?.aiFilters.aiCredentials.avalibleModels.map((model) => ({
                      value: model,
                      label: model,
                    }))) || []}
                  />
                </label>
              </div>
              <label className='block'>
                <div className="font-semibold text-[15px] mb-2.5">
                  Минимальная оценка релевантности от ai
                </div>
                <Input
                  placeholder='score'
                  value={formData.score}
                  onChange={(e) => setFormData(prev => ({ ...prev, score: e.target.value }))}
                />
              </label>
              <label className="block">
                <div className="font-semibold text-[15px] mb-2.5">
                  Промпт для фильтрации
                </div>
                <Textaria
                  value={formData.aiPrompt}
                  onChange={(e) => setFormData(prev => ({ ...prev, aiPrompt: e.target.value }))}
                  placeholder="ИИ промпт"
                />
              </label>
            </>
          ) : (
            <>
              <div className="font-semibold text-[15px] mb-2.5">
                Поиск по ключевым словам
              </div>
              <label>
                <Textaria
                  value={formData.keywords}
                  onChange={(e) => setFormData(prev => ({ ...prev, keywords: e.target.value }))}
                  placeholder="Ключевые слова, для фильтрации предложений о работе"
                />
              </label>
            </>

          )}
        </div>
        <div className="font-semibold text-[16px] mb-2.5">Цена</div>
        <div className="flex gap-2.5 my-2.5 lg:p-2.5">
          <label className="w-full">
            <div className="font-semibold text-[15px] mb-2.5">От</div>
            <Input
              name="priceFrom"
              value={formData.priceFrom}
              onChange={(e) => setFormData(prev => ({ ...prev, priceFrom: e.target.value }))}
              className="w-full"
              placeholder=" Плейсхолдер"
            />
          </label>
          <label className="w-full">
            <div className="font-semibold text-[15px] mb-2.5">До</div>
            <Input
              name="priceTo"
              value={formData.priceTo}
              onChange={(e) => setFormData(prev => ({ ...prev, priceTo: e.target.value }))}
              className="w-full"
              placeholder=" Плейсхолдер"
            />
          </label>
        </div>
      </form >
    </Layout >
  );
};

const Layout = ({ children, className }: { children: React.ReactNode, className?: string }) => {
  return (
    <main className={cn(className)}>
      <div className="container px-0 py-2.5 border-x border-gray-500 min-h-screen h-screen">
        <div className="flex flex-col-reverse md:grid h-full md:grid-cols-3 min-h-0">
          <NavigationSidebar />
          <div className="relative col-span-2 md:border-l border-l-gray-500 overflow-auto scrollbar-thin scrollbar-track-gray-500 scrollbar-thumb-gray-300/60 h-full min-h-0">
            <div className="px-2.5">
              <h1 className="text-[32px] font-bold mb-5">Настройки</h1>
              {children}
            </div>
          </div>
        </div>
      </div>
    </main>
  )
}