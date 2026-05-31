import cn from '@/shared/lib'
import React from 'react'
import { Link, useLocation } from 'react-router-dom'

export const NavigationSidebar = () => {
  const location = useLocation();

  return (
    <nav>
      <ul className='flex gap-2.5 md:block'>
        <li>
          <Link
            to={'/'}
            className={cn(
              'p-2.5 border-b border-gray-500 w-full block',
              location.pathname === '/' && 'font-bold border-white pointer-events-none cursor-auto',
            )}
          >Основное</Link>
        </li>
        <li>

          <Link
            to={'/settings'}
            className={cn(
              'p-2.5 border-b border-gray-500 w-full block',
              location.pathname === '/settings' && 'font-bold border-white pointer-events-none cursor-auto',
            )}
          >Настройки</Link>
        </li>
      </ul>
    </nav>
  )
}
