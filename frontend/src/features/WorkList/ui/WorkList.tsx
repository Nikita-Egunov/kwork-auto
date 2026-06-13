import { useAnnouncements } from '@/shared/api/hooks/useAnnouncements';
import type { Announcement } from '@/shared/api/types/announcements.types';
import AnnouncementComponent from '@/widgets/Announcement';
import React, { useEffect, useRef, useCallback } from 'react';
import Skeleton from 'react-loading-skeleton';
import { Link, useNavigate } from 'react-router-dom';

export const WorkList = () => {
  const { getAnnouncements, announcementsResp, error, isLoading, statusCode } = useAnnouncements()
  const navigate = useNavigate()
  const observerRef = useRef<HTMLDivElement | null>(null)
  const currentPageRef = useRef(1)
  const [allAnnouncements, setAllAnnouncements] = React.useState<Announcement[]>([])
  const [hasMore, setHasMore] = React.useState(true)
  const [isFirstPageLoading, setIsFirstPageLoading] = React.useState(true)
  const [isAuthError, setIsAuthError] = React.useState(false)
  const emptyResponseCount = useRef(0)

  const handleRemoveAnnouncement = (id: number) => {
    setAllAnnouncements(prev => prev.filter(announcement => announcement.id !== id))
  }

  const handleLogin = () => {
    localStorage.removeItem('token')
    navigate('/login')
  }

  const loadMore = useCallback(() => {
    if (isLoading || !hasMore || isAuthError) return
    const nextPage = currentPageRef.current + 1
    currentPageRef.current = nextPage
    getAnnouncements(nextPage)
  }, [isLoading, hasMore, getAnnouncements, isAuthError])

  // Intersection Observer для бесконечного скролла
  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && !isLoading && hasMore && !isAuthError) {
          loadMore()
        }
      },
      { threshold: 0.1, rootMargin: '100px' } // rootMargin для упреждающей загрузки
    )

    if (observerRef.current) {
      observer.observe(observerRef.current)
    }

    return () => {
      if (observerRef.current) {
        observer.unobserve(observerRef.current)
      }
    }
  }, [isLoading, hasMore, loadMore, isAuthError])

  // Первоначальная загрузка
  useEffect(() => {
    currentPageRef.current = 1
    setTimeout(() => {
      setIsFirstPageLoading(true)
      setAllAnnouncements([])
      setHasMore(true)
      setIsAuthError(false)
    }, 0);
    getAnnouncements(1)
  }, [])

  // Сброс флага загрузки первой страницы после завершения
  useEffect(() => {
    if (!isLoading && isFirstPageLoading) {
      setTimeout(() => {
        setIsFirstPageLoading(false)
      }, 0);
    }
  }, [isLoading, isFirstPageLoading])

  // Обработка ошибки авторизации
  useEffect(() => {
    if (statusCode === 401 && error) {
      setTimeout(() => {
        setIsAuthError(true)
        setHasMore(false)
      }, 0);
    }
  }, [statusCode, error])

  // Обновляем список при получении новых данных
  useEffect(() => {
    if (announcementsResp?.announcements) {
      if (currentPageRef.current === 1) {
        // Первая страница - заменяем
        setAllAnnouncements(announcementsResp.announcements)
      } else {
        // Последующие страницы - добавляем
        setAllAnnouncements(prev => [...prev, ...announcementsResp.announcements])
      }

      if (emptyResponseCount.current >= 3) {
        setTimeout(() => {
          setHasMore(false)
        }, 0);
      }

      // Если сервер вернул меньше 10 объявлений, значит это последняя страница
      if (announcementsResp.announcements.length === 0) {
        emptyResponseCount.current++
      }
    }
  }, [announcementsResp])

  return (
    <div className="md:border-l relative overflow-auto scrollbar-track-gray-500 scrollbar-thumb-gray-300/60 scrollbar-thin border-gray-500 col-span-2 px-2.5 h-full">
      <div className="flex py-2.5 justify-between items-center">
        <h1 className="text-xl font-bold sm:text-2xl xl:text-3xl">
          Лучшее на бирже
        </h1>
        <p className="font-medium">
          {(isFirstPageLoading && isLoading) || !announcementsResp?.responses ?
            <Skeleton width={98} height={24} baseColor='#202937ff' highlightColor='#6b7281ff' /> :
            'Откликов:' + ' ' + announcementsResp?.responses
          }
        </p>
      </div>

      {isFirstPageLoading && isLoading ? (
        <div className='w-full h-full flex justify-center items-center'>
          <span className='animate-spin block h-10 aspect-square border-4 border-gray-200 border-b-gray-500 border-r-gray-500 rounded-full'></span>
        </div>
      ) : (
        <>
          <ul className="space-y-4">
            {allAnnouncements.map((announcement) => (
              <li key={announcement.id}>
                <AnnouncementComponent
                  cost={announcement.cost}
                  title={announcement.title}
                  text={announcement.text}
                  disableRefresh={announcementsResp?.disableRefresh ?? false}
                  response={announcement?.response}
                  onTextAriaChange={(e: React.ChangeEvent<HTMLTextAreaElement>) => {
                    console.log('Text aria changed', e.target.value);
                  }}
                  id={announcement.id}
                  onRemove={handleRemoveAnnouncement}
                />
              </li>
            ))}
          </ul>

          {/* Индикатор загрузки следующих страниц */}
          {isLoading && !isFirstPageLoading && (
            <div className='flex justify-center items-center py-4'>
              <span className='animate-spin block h-10 aspect-square border-4 border-gray-200 border-b-gray-500 border-r-gray-500 rounded-full'></span>
            </div>
          )}

          {/* Элемент-триггер для подгрузки следующей страницы */}
          {hasMore && !isLoading && !isAuthError && (
            <div ref={observerRef} className='h-10' />
          )}

          {/* Сообщение о конце списка */}
          {!hasMore && allAnnouncements.length > 0 && !isAuthError && (
            <div className='text-center py-4 text-gray-400 text-sm'>
              <p>
                Вы просмотрели все объявления доступные сейчас.
              </p>
              <div className='flex gap-2.5'>
                <Link to='/settings' className='p-2.5 block border border-gray-500 rounded-2xl text-center'>Изменить фильтры в настройках</Link>
              </div>
            </div>
          )}
        </>
      )}

      {error && ((statusCode === 401) ? (
        <div className='bg-gray-700 p-2.5 rounded-2xl absolute top-1/2 left-1/2 -translate-1/2 space-y-2.5 z-10'>
          <p className='text-red-500 text-center'>{`${error}`} {statusCode}</p>
          <button className='p-2.5 block rounded-2xl border border-gray-500 cursor-pointer mx-auto' onClick={handleLogin}>Залогиниться</button>
        </div>
      ) : (
        <div className='bg-gray-700 p-2.5 rounded-2xl absolute top-1/2 left-1/2 -translate-1/2 space-y-2.5 z-10'>
          <p className='text-red-500 text-center'>Ошибка</p>
          <button className='p-2.5 block rounded-2xl border border-gray-500 cursor-pointer mx-auto' onClick={() => {
            window.location.reload()
          }}>Обновить страницу</button>
        </div>
      ))}
    </div>
  );
};