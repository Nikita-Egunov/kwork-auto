import Announcement from '@/widgets/Announcement';
import React from 'react';

// Mock data for announcements
const mockAnnouncements = [
  {
    id: 1,
    cost: 4000,
    title: 'Поправить верстку, которая едет на iPad',
    text: 'На макбуке всё красиво, на айфоне — терпимо, на iPad — будто дизайнер уронил CSS. Нужно, чтобы не разваливалось. Резина, флексы, гриды — делайте что хотите, я в вас верю.',
    disableRefresh: false,
    response:
      'Я тот самый верстальщик, который видит баги во сне. Починю ваш iPad, даже если сам Стив Джобс попросит оставить "как есть". Флексы уже точат вилы. Давайте ваш репозиторий, через 4 часа будет как прибито гвоздями.',
  },
  {
    id: 2,
    cost: 7000,
    title: 'Написать API, которое не сгорит при 10 запросах',
    text: 'Сейчас сервер падает, если два человека заходят одновременно. Нужно нормальное REST API на Node.js или Go. База — PostgreSQL. В идеале — покрыть тестами, но хотя бы чтобы не взрывалось.',
    disableRefresh: true,
    response:
      'Два человека — это уже нагрузочное тестирование по вашему ТЗ) Напишу API, которое выдержит даже вашего энтузиаста с F5. Go беру, Node.js — только если вы обещаете не делать require("всё-подряд"). Тесты? Ок, но я заплачу их именем вашего кота.',
  },
  {
    id: 3,
    cost: 5500,
    title: 'Починить сборку Webpack (я не нажимал ничего страшного)',
    text: 'Вчера всё работало, сегодня — 300 ошибок в консоли. Говорят, дело в кэше. А я говорю: нужен человек, который умеет заклинания. Vite не предлагать — прод не разрешит.',
    disableRefresh: false,
    response:
      'Ваша фраза "я не нажимал ничего страшного" — красная тряпка для бывалого webpack-экзорциста. Уже чувствую запах горелых плагинов. Починю, но предупреждаю: если увижу там цикл в зависимостях, я заплачу. Vite и не предлагал, я человек тяжелых сборок.',
  },
  {
    id: 4,
    cost: 3000,
    title: 'Добавить темную тему за 2 часа',
    text: 'Дизайнер нарисовал, но мы забыли, что у нас легаси на jQuery. Светлая тема работает через раз. Тёмную просят вчера. Можете переиспользовать CSS-переменные, если найдёте их в коде (спойлер: нет).',
    disableRefresh: false,
    response:
      'jQuery? Серьезно? Вы еще скажите, что там IE10 поддерживать надо. Ладно, я беру крестик и святую воду. Сделаю тему настолько темную, что ваш легаси-код сам уйдет в закат. CSS-переменные? Пфф, я напишу свои — с преферансом и вотчером.',
  },
  {
    id: 5,
    cost: 9000,
    title: 'Оптимизировать запрос, который грузится 40 секунд',
    text: 'SELECT * FROM orders JOIN users JOIN products JOIN logs — без WHERE. Да, серьёзно. БД плачет, пользователи уходят, а тимлид говорит "добавьте индекс". Нужен герой с EXPLAIN ANALYZE в руках.',
    disableRefresh: true,
    response:
      'Я только что упал со стула. SELECT * без WHERE? Это не запрос, это коллекционирование всего подряд. Я поставлю вам индексы там, где вы и не знали, можно их ставить. EXPLAIN ANALYZE — это моя колыбельная. Сделаю так, что 40 секунд превратятся в 0.4. Но если увижу JOIN по текстовым полям — повышу ценник.',
  },
  {
    id: 6,
    cost: 2500,
    title: 'Написать README для проекта, где нет документации 3 года',
    text: 'Код писали 5 человек, двое уволились, один забыл пароль от GitHub. Нужно: как запустить, как собрать, где лежат секреты (и что делать, если их нет). Писать понятно, как для себя вчерашнего.',
    disableRefresh: false,
    response:
      'Трое уволились? А остальные в курсе, что они ещё тут? Я напишу README, которое станет памятником архитектуры. Я найду секреты там, где вы не искали (спойлер: они в файле "config - копия - final - реально работает.js"). Писать буду с любовью и матерком в комментариях для следующих поколений разработчиков.',
  },
]; // MOK

const responses = 5; // MOK
export const WorkList = () => {
  return (
    <div className="border-l overflow-auto scrollbar-track-gray-500 scrollbar-thumb-gray-300/60 scrollbar-thin border-gray-500 col-span-2 px-2.5 h-full">
      <div className="flex py-2.5 justify-between items-center">
        <h1 className="text-xl font-bold sm:text-2xl xl:text-3xl">
          Лучшее на бирже
        </h1>
        <p className="font-medium">Откликов: {responses}</p>
      </div>
      <ul className="space-y-4">
        {mockAnnouncements.map((announcement) => (
          <li key={announcement.id}>
            <Announcement
              cost={announcement.cost}
              title={announcement.title}
              text={announcement.text}
              disableRefresh={announcement.disableRefresh}
              onRefresh={() =>
                console.log('Refresh clicked for', announcement.id)
              }
              onApprove={() => console.log('Approved', announcement.id)}
              onReject={() => console.log('Rejected', announcement.id)}
              response={announcement?.response}
              onTextAriaChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => {
                console.log('Text aria chenged', e.target.value);
              }}
            />
          </li>
        ))}
      </ul>
    </div>
  );
};
