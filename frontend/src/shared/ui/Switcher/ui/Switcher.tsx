import cn from '@/shared/lib'
import React, { useState } from 'react'

interface SwitcherProps {
  isSwitched?: boolean
  onClick?: () => void
  className?: string
}

export const Switcher = ({
  isSwitched: isSwitch,
  onClick,
  className,
}: SwitcherProps) => {
  const [isSwitched, setIsSwitched] = useState(isSwitch)

  const handelClick = () => {
    if (onClick) {
      onClick()
      return
    }

    setIsSwitched(prev => !prev)
  }

  return (
    <span className={cn('rounded-full cursor-pointer p-1.25 bg-gray-500 block w-16.25 h-9.5', className)} onClick={handelClick}>
      <span className='w-full h-full block bg-white/30 rounded-full'>
        <span className={cn(
          'block w-6.75 aspect-square transition-all duration-300 bg-white rounded-full',
          (isSwitched || isSwitch) && 'transform translate-x-full'
        )}></span>
      </span>
    </span>
  )
}
