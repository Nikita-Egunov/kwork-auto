import cn from '@/shared/lib'
import React from 'react'

interface InputProps extends React.ComponentPropsWithoutRef<'input'> {
  className?: string
}

export const Input = ({ className, ...props }: InputProps) => {
  return (
    <input
      className={cn(
        className,
        'text-gray-200 border border-gray-500 bg-gray-500/15 rounded-[20px] w-fit p-2.5',
        'placeholder:text-[16px] placeholder:text-white/45',
        'focus-within:outline-gray-200 focus-within:outline'
      )}
      {...props}
    />
  )
}
