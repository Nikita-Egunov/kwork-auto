import { useAnnouncements } from '@/shared/api/hooks/useAnnouncements';
import Announcement from '@/widgets/Announcement';
import React, { useEffect } from 'react';
import Skeleton from 'react-loading-skeleton';
import { Link, useNavigate } from 'react-router-dom';

const responses = 5; // MOK
export const WorkList = () => {
  const { action, getAnnouncements, announcementsResp, error, isLoading, statusCode } = useAnnouncements()
  const navigate = useNavigate()

  const handleLogin = () => {
    localStorage.removeItem('token')

    navigate('/login')
  }

  useEffect(() => {
    getAnnouncements(1)
  }, [])

  useEffect(() => {
    console.log('Status code:', statusCode);
  }, [statusCode])


  return (
    <div className="border-l overflow-auto scrollbar-track-gray-500 scrollbar-thumb-gray-300/60 scrollbar-thin border-gray-500 col-span-2 px-2.5 h-full">
      <div className="flex py-2.5 justify-between items-center">
        <h1 className="text-xl font-bold sm:text-2xl xl:text-3xl">
          Лучшее на бирже
        </h1>
        <p className="font-medium">
          {isLoading ? <Skeleton width={98} height={24} baseColor='#202937ff' highlightColor='#6b7281ff' /> : (
            'Откликов:' + ' ' + announcementsResp?.responses
          )}
        </p>
      </div>
      {isLoading ? (
        <div className='w-full h-full flex justify-center items-center'>
          <span className='animate-spin block h-10 aspect-square border-4 border-gray-200 border-b-gray-500 border-r-gray-500 rounded-full'></span>
        </div>
      ) : (
        <ul className="space-y-4">
          {announcementsResp?.announcements.map((announcement) => (
            <li key={announcement.id}>
              <Announcement
                cost={announcement.cost}
                title={announcement.title}
                text={announcement.text}
                disableRefresh={announcementsResp.disableRefresh}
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
      )}
      {error && (
        <div className='absolute top-1/2 left-1/2 -translate-1/2 space-y-2.5'>
          <p className='text-red-500 text-center'>{`${error}`} {statusCode}</p>
          {statusCode === 401 && (
            <button className='p-2.5 rounded-2xl border border-gray-500 cursor-pointer' onClick={handleLogin}>Залогиниться</button>
          )}
        </div>
      )}
      {announcementsResp?.announcements.length === 0 && (
        <div className='absolute top-1/2 left-1/2 -translate-1/2 space-y-2.5'>
          <p className='text-3xl font-bold text-center'>Ничего не найдено под ваши фильтры</p>
          <Link to='/settings' className='p-2.5 block border border-gray-500 rounded-2xl text-center'>Изменить в настройках</Link>
        </div>
      )}
    </div>
  );
};
