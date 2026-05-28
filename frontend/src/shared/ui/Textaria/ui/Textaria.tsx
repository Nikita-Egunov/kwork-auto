import cn from '@/shared/lib'
import React from 'react'

interface TextareaProps extends React.ComponentPropsWithoutRef<'textarea'> {
  className?: string
}

export const Textarea = ({
  className,
  ...props
}: TextareaProps) => {
  return (
    <textarea
      className={cn(
        className,
        'text-gray-200 border border-gray-500 bg-gray-500/15 rounded-[20px] w-full min-h-37.5 p-2.5',
        'placeholder:text-[16px] placeholder:text-white/45',
        'focus-within:outline-gray-200 focus-within:outline'
      )}
      {...props}
    />
  )
}
