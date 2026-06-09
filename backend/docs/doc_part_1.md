# To do

``https://host.api.ru/api/v1`` - базовый url

## **GET**

``https://host.api.ru/api/v1/healthcheck`` - для докера
**без аргументов**

### Ответ

```
{
 message: "OK"
}
```

## POST

``https://host.api.ru/api/v1/login`` - присылаю креды от кворк аккаунта

```
{
 login: "login",
 password="password"
}
```

### Ответ

```
{
 message: "OK"
}
```

## GET

``https://host.api.ru/api/v1/announcements/{param: int}``
Получаем отфильтрованные объявления с биржи

**Аргумент** ``param: int`` - пагинация. 1 - первая десятка. 2 - вторая десятка. На фронте будет бесконечный скрол

### Ответ

```
{
 message: "OK",
 responses: 28, // количество откликов на аккаунте
 disableRefresh: false, // блокирует кнопку перегенерации отклика. true если в настройках не определены креды для нейронки
 announcements: [
  {
   id: 1, // id на кворк
   cost: 4000, // стоимость 
   title: 'Поправить верстку, которая едет на iPad', // заголовок на кворк
   text: 'На макбуке всё красиво, на айфоне — терпимо, на iPad — всё плохо', // текст на кворк
   response: 'Я тот самый верстальщик, который починит ваш iPad.' // сгенерированный нейронкой отклик
  }
 ] // отфильтрованные объявления с биржи, максимальное количество - 10
}
```

## GET

``https://host.api.ru/api/v1/ai/response``

```
{
 id: 1 // id объявления отклик на который нужно перегенерировать
}
```

### Ответ

```
{
 message: "OK",
 aiResponse: "новый отклик" // новый отклик от нейронки 
}
```

## POST

``https://host.api.ru/api/v1/announcements/action`` - даём добро или отмену на отправку отклика на кворк

```
{
 id: 1, // id объявления
 appruve: true, // флаг, отправляем на кворк или нет
 response?: "Отклик" // будет, только если appruve == true. Это отклик, который должен отправится на кворк
}
```

### Ответ

```
{
 message: "OK"
}
```

## GET

``https://host.api.ru/api/v1/settings`` - получить настройки

### Ответ

```
{
 kworkCredentials: {
  password: "123405678pass",
  login: "login"
 },
 textAiCredentials: {
  apiKey: "11345675943",
  avalibleProviders: [
   "OpenAI",
   "MistralAi",
   "OpenRouter"
  ],
  provider: "OpenAI",
  avalibleModels: [
   "gpt-5.5",
   "gpt-5.4",
   "gpt-5.3-codex",
  ],
  model: "gpt-5.5"
 },
 profile: "Описание профиля человека", // та же функция, что и у profile.md в твоём боте,
 offerPromt: "Промт, на основе которого будут генерроваться отклики",
 useAiToFilter: false,
 filters?: {
  keyWords: "Ключевые слова для фильтрации",
  cost: {
   from?: 1000,
   to?: 5000
  }
 }, // будет, только если useAiToFilter == false
 aiFilters?: {
  aiCredentials: {
   apiKey: "11345675943",
   avalibleProviders: [
    "OpenAI",
    "MistralAi",
    "OpenRouter"
   ],
   provider: "OpenAI",
   avalibleModels: [
    "gpt-5.5",
    "gpt-5.4",
    "gpt-5.3-codex"
   ],
   model: "gpt-5.5"
  },
  filterPromt: "Промт для фильтрации объявлений на бирже",
  cost: {
   from?: 1000,
   to?: 5000
  }
 }, // будет, только если useAiToFilter == true
}
```

## PATCH

``https://host.api.ru/api/v1/settings`` - изменить поле в настройках
**Аргументы**:
Любое поле с изменённым значением из возвращаемого json в  GET ``https://host.api.ru/api/v1/settings``
