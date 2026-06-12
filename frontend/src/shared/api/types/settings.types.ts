export interface SettingsData {
  kworkCredentials: {
    login: string;
    password: string;
  };
  textAiCredentials: {
    apiKey: string | null;
    avalibleProviders: ['OpenAI', 'MistralAi', 'OpenRouter'];
    provider: string | null;
    avalibleModels: string[] | [];
    model: string | null;
  };
  profile: string | null;
  systemPrompt: string | null;
  userPrompt: string | null;
  useAiToFilter: boolean;
  filters: {
    keyWords: string | null;
    cost: {
      from: number;
      to: number;
    };
  };
  aiFilters: {
    aiCredentials: {
      apiKey: string | null;
      avalibleProviders: ['OpenAI', 'MistralAi', 'OpenRouter'];
      provider: string | null;
      avalibleModels: string[] | [];
      model: string | null;
    };
    filterPromt: string | null;
    cost: {
      from: number;
      to: number;
    };
    score: number
  };
}
